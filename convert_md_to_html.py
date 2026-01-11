#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
将Markdown日记文件转换为HTML格式，便于浏览器查看
支持按月份组织内容，每条动态独立显示
"""

import os
import re
from datetime import datetime
from pathlib import Path
import markdown

# 导入自定义图片网格扩展
try:
    from image_grid_extension import ImageGridExtension
except ImportError:
    # 如果无法导入自定义扩展，定义一个简单的替代类
    class ImageGridExtension:
        pass


def parse_markdown_entries(markdown_content):
    """
    解析markdown内容，提取日期标题和对应的内容
    """
    # 正则表达式匹配日期标题格式 "# YYYY年MM月DD日 HH:MM:SS"
    date_pattern = r'^# (\d{4}年\d{2}月\d{2}日 \d{2}:\d{2}:\d{2})'
    
    entries = []
    current_entry = None
    
    lines = markdown_content.split('\n')
    
    for line in lines:
        match = re.match(date_pattern, line.strip())
        if match:
            # 如果已有当前条目，保存它
            if current_entry is not None:
                entries.append(current_entry)
            
            # 创建新条目
            current_entry = {
                'date': match.group(1),
                'content': ''
            }
        else:
            # 添加内容到当前条目
            if current_entry is not None:
                if current_entry['content']:
                    current_entry['content'] += '\n' + line
                else:
                    current_entry['content'] = line
    
    # 添加最后一个条目
    if current_entry is not None:
        entries.append(current_entry)
    
    return entries


def extract_month_year(entry_date):
    """
    从日期字符串中提取年月信息
    """
    # 例如：2023年01月03日 19:40:50 -> 2023年01月
    match = re.search(r'(\d{4}年\d{2}月)', entry_date)
    if match:
        return match.group(1)
    return 'Unknown'


def group_entries_by_month(entries):
    """
    按月份对条目进行分组
    """
    monthly_entries = {}
    
    for entry in entries:
        month_key = extract_month_year(entry['date'])
        if month_key not in monthly_entries:
            monthly_entries[month_key] = []
        monthly_entries[month_key].append(entry)
    
    # 按月份排序
    sorted_months = sorted(monthly_entries.keys(), 
                          key=lambda x: datetime.strptime(x, '%Y年%m月'), 
                          reverse=True)
    
    sorted_monthly_entries = {}
    for month in sorted_months:
        # 对每个月内的条目按日期排序
        sorted_entries = sorted(monthly_entries[month], 
                               key=lambda x: datetime.strptime(x['date'], '%Y年%m月%d日 %H:%M:%S'), 
                               reverse=True)
        sorted_monthly_entries[month] = sorted_entries
    
    return sorted_monthly_entries


def convert_image_links(content, base_path):
    """
    转换相对图片链接为绝对路径或处理为本地资源
    """
    # 处理图片链接
    img_pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
    
    def replace_img_link(match):
        alt_text = match.group(1)
        img_path = match.group(2)
        
        # 尝试获取实际的图片路径
        abs_img_path = os.path.abspath(os.path.join(base_path, img_path))
        
        # 如果图片存在，则保留相对路径，否则可能需要特殊处理
        return f'![{alt_text}]({img_path})'
    
    content = re.sub(img_pattern, replace_img_link, content)
    
    # 处理视频链接
    video_pattern = r'<video controls src="([^"]+)"></video>'
    
    def replace_video_link(match):
        video_path = match.group(1)
        return f'<video controls src="{video_path}"></video>'
    
    content = re.sub(video_pattern, replace_video_link, content)
    
    return content


def generate_html_page(entries_by_month, output_dir):
    """
    生成完整的HTML页面
    """
    # 创建输出目录
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # 生成索引页
    index_content = generate_index_page(entries_by_month)
    with open(os.path.join(output_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(index_content)
    
    # 为每个月份生成单独的页面
    for month, entries in entries_by_month.items():
        month_html = generate_month_page(month, entries)
        month_filename = month.replace('年', '_').replace('月', '') + '.html'
        with open(os.path.join(output_dir, month_filename), 'w', encoding='utf-8') as f:
            f.write(month_html)
    
    # 为每个单独的条目生成页面
    for month, entries in entries_by_month.items():
        for i, entry in enumerate(entries):
            entry_html = generate_entry_page(entry, month, i, len(entries))
            # 使用日期作为文件名
            date_for_filename = entry['date'].replace(' ', '_').replace(':', '-').replace('年', '_').replace('月', '_').replace('日', '')
            entry_filename = f"entry_{date_for_filename}.html"
            with open(os.path.join(output_dir, entry_filename), 'w', encoding='utf-8') as f:
                f.write(entry_html)


def generate_index_page(entries_by_month):
    """
    生成主页，显示所有月份的列表
    """
    html_template = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>动态日志 - 首页</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
        }}
        .header {{
            text-align: center;
            margin-bottom: 40px;
            border-bottom: 1px solid #dee2e6;
            padding-bottom: 20px;
        }}
        h1 {{
            color: #495057;
        }}
        .month-list {{
            list-style-type: none;
            padding: 0;
        }}
        .month-item {{
            background: white;
            margin: 10px 0;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }}
        .month-item:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        }}
        .month-link {{
            text-decoration: none;
            color: #0d6efd;
            font-size: 1.2em;
            font-weight: bold;
            display: block;
        }}
        .entry-count {{
            color: #6c757d;
            font-size: 0.9em;
        }}
        .footer {{
            margin-top: 40px;
            text-align: center;
            color: #6c757d;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>动态日志</h1>
        <p>记录生活的点点滴滴</p>
    </div>
    
    <h2>按月份浏览</h2>
    <ul class="month-list">
{month_items}
    </ul>
    
    <div class="footer">
        <p>共 {total_entries} 条动态 | {total_months} 个月份</p>
    </div>
</body>
</html>'''
    
    month_items = ""
    total_entries = 0
    
    for month, entries in entries_by_month.items():
        entry_count = len(entries)
        total_entries += entry_count
        month_items += f'''        <li class="month-item">
            <a href="{month.replace('年', '_').replace('月', '')}.html" class="month-link">{month}</a>
            <span class="entry-count">{entry_count} 条动态</span>
        </li>\n'''
    
    return html_template.format(
        month_items=month_items,
        total_entries=total_entries,
        total_months=len(entries_by_month)
    )


def generate_month_page(month, entries):
    """
    生成特定月份的页面
    """
    html_template = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{month} 动态</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            border-bottom: 1px solid #dee2e6;
            padding-bottom: 20px;
        }}
        h1 {{
            color: #495057;
        }}
        .nav-links {{
            text-align: center;
            margin-bottom: 20px;
        }}
        .nav-link {{
            display: inline-block;
            margin: 0 10px;
            padding: 8px 16px;
            background-color: #e9ecef;
            text-decoration: none;
            color: #0d6efd;
            border-radius: 4px;
        }}
        .entry {{
            background: white;
            margin: 20px 0;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .entry-header {{
            border-bottom: 1px solid #eee;
            padding-bottom: 10px;
            margin-bottom: 15px;
        }}
        .entry-date {{
            font-size: 1.1em;
            font-weight: bold;
            color: #495057;
        }}
        .entry-content {{
            font-size: 1em;
        }}
        .entry-content img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
        }}
                
        /* 图片网格布局 */
        .image-grid {{
            display: grid;
            gap: 4px;
            margin: 10px 0;
        }}
                
        .image-grid-2 {{
            grid-template-columns: 1fr 1fr;
        }}
                
        .image-grid-3 {{
            display: flex;
            flex-direction: column;
        }}
                
        .image-grid-4 {{
            grid-template-columns: 1fr 1fr;
            grid-template-rows: 1fr 1fr;
        }}
                
        .image-grid-5,
        .image-grid-6 {{
            grid-template-columns: repeat(3, 1fr);
            grid-auto-rows: 1fr;
        }}
                
        .image-grid-7,
        .image-grid-8,
        .image-grid-9 {{
            grid-template-columns: repeat(3, 1fr);
            grid-auto-rows: 1fr;
        }}
                
        .image-grid-n {{
            grid-template-columns: repeat(3, 1fr);
            grid-auto-rows: 1fr;
        }}
                
        .image-item {{
            overflow: hidden;
            border-radius: 4px;
            aspect-ratio: 1 / 1;
            position: relative;
        }}
                
        .image-item img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}
                
        .image-single {{
            margin: 10px 0;
        }}
                
        .image-single img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
        }}
        .entry-content video {{
            max-width: 100%;
            border-radius: 4px;
        }}
        .back-to-top {{
            text-align: right;
            margin-top: 20px;
        }}
        .back-to-top a {{
            color: #6c757d;
            text-decoration: none;
            font-size: 0.9em;
        }}
        .footer {{
            margin-top: 40px;
            text-align: center;
            color: #6c757d;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>{month} 动态</h1>
        <div class="nav-links">
            <a href="index.html" class="nav-link">首页</a>
        </div>
    </div>
    
    <div class="entries">
{entries_html}
    </div>
    
    <div class="footer">
        <p>返回 <a href="index.html">首页</a></p>
    </div>
</body>
</html>'''
    
    entries_html = ""
    # 使用自定义图片网格扩展
    try:
        md = markdown.Markdown(extensions=['extra', 'codehilite', ImageGridExtension()])
    except:
        # 如果自定义扩展不可用，回退到默认扩展
        md = markdown.Markdown(extensions=['extra', 'codehilite'])
    
    for entry in entries:
        # 转换Markdown为HTML
        html_content = md.convert(entry['content'])
        md.reset()  # 重置markdown实例
        
        entries_html += f'''    <div class="entry">
        <div class="entry-header">
            <div class="entry-date">{entry['date']}</div>
        </div>
        <div class="entry-content">
            {html_content}
        </div>
        <div class="back-to-top">
            <a href="#">回到顶部</a>
        </div>
    </div>\n'''
    
    return html_template.format(
        month=month,
        entries_html=entries_html
    )


def generate_entry_page(entry, month, index, total):
    """
    生成单个条目的页面
    """
    html_template = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{date} - 动态详情</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            border-bottom: 1px solid #dee2e6;
            padding-bottom: 20px;
        }}
        h1 {{
            color: #495057;
            font-size: 1.5em;
        }}
        .nav-links {{
            text-align: center;
            margin-bottom: 20px;
        }}
        .nav-link {{
            display: inline-block;
            margin: 0 10px;
            padding: 8px 16px;
            background-color: #e9ecef;
            text-decoration: none;
            color: #0d6efd;
            border-radius: 4px;
            font-size: 0.9em;
        }}
        .entry {{
            background: white;
            padding: 25px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .entry-header {{
            border-bottom: 1px solid #eee;
            padding-bottom: 15px;
            margin-bottom: 20px;
        }}
        .entry-date {{
            font-size: 1.2em;
            font-weight: bold;
            color: #495057;
        }}
        .entry-content {{
            font-size: 1em;
        }}
        .entry-content img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
            margin: 10px 0;
        }}
                
        /* 图片网格布局 */
        .image-grid {{
            display: grid;
            gap: 4px;
            margin: 10px 0;
        }}
                
        .image-grid-2 {{
            grid-template-columns: 1fr 1fr;
        }}
                
        .image-grid-3 {{
            display: flex;
            flex-direction: column;
        }}
                
        .image-grid-4 {{
            grid-template-columns: 1fr 1fr;
            grid-template-rows: 1fr 1fr;
        }}
                
        .image-grid-5,
        .image-grid-6 {{
            grid-template-columns: repeat(3, 1fr);
            grid-auto-rows: 1fr;
        }}
                
        .image-grid-7,
        .image-grid-8,
        .image-grid-9 {{
            grid-template-columns: repeat(3, 1fr);
            grid-auto-rows: 1fr;
        }}
                
        .image-grid-n {{
            grid-template-columns: repeat(3, 1fr);
            grid-auto-rows: 1fr;
        }}
                
        .image-item {{
            overflow: hidden;
            border-radius: 4px;
            aspect-ratio: 1 / 1;
            position: relative;
        }}
                
        .image-item img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}
                
        .image-single {{
            margin: 10px 0;
        }}
                
        .image-single img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
        }}
        .entry-content video {{
            max-width: 100%;
            border-radius: 4px;
            margin: 10px 0;
        }}
        .pagination {{
            margin-top: 30px;
            text-align: center;
        }}
        .pagination a {{
            display: inline-block;
            padding: 8px 16px;
            margin: 0 5px;
            background-color: #e9ecef;
            text-decoration: none;
            color: #0d6efd;
            border-radius: 4px;
        }}
        .pagination .disabled {{
            color: #adb5bd;
            pointer-events: none;
            cursor: default;
        }}
        .footer {{
            margin-top: 40px;
            text-align: center;
            color: #6c757d;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>动态详情</h1>
        <div class="nav-links">
            <a href="index.html" class="nav-link">首页</a>
            <a href="{month_filename}" class="nav-link">{month}</a>
        </div>
    </div>
    
    <div class="entry">
        <div class="entry-header">
            <div class="entry-date">{date}</div>
        </div>
        <div class="entry-content">
            {content}
        </div>
    </div>
    
    <div class="pagination">
        {prev_link}
        {next_link}
    </div>
    
    <div class="footer">
        <p>返回 <a href="index.html">首页</a> 或 <a href="{month_filename}">{month}</a></p>
    </div>
</body>
</html>'''
    
    # 转换Markdown为HTML
    try:
        md = markdown.Markdown(extensions=['extra', 'codehilite', ImageGridExtension()])
    except:
        # 如果自定义扩展不可用，回退到默认扩展
        md = markdown.Markdown(extensions=['extra', 'codehilite'])
    html_content = md.convert(entry['content'])
    
    # 获取全局的按月分组条目数据
    global _global_entries_by_month
    monthly_entries = _global_entries_by_month
    
    # 生成上一个/下一个链接
    prev_link = ""
    next_link = ""
    
    if index > 0:  # 有下一篇
        next_entry = monthly_entries[month][index - 1]
        next_date = next_entry['date'].replace(' ', '_').replace(':', '-').replace('年', '_').replace('月', '_').replace('日', '')
        next_link = f'<a href="entry_{next_date}.html">下一篇</a>'
    else:
        next_link = '<span class="disabled">下一篇</span>'
    
    if index < total - 1:  # 有上一篇
        prev_entry = monthly_entries[month][index + 1]
        prev_date = prev_entry['date'].replace(' ', '_').replace(':', '-').replace('年', '_').replace('月', '_').replace('日', '')
        prev_link = f'<a href="entry_{prev_date}.html">上一篇</a>'
    else:
        prev_link = '<span class="disabled">上一篇</span>'
    
    return html_template.format(
        date=entry['date'],
        content=html_content,
        month=month,
        month_filename=f"{month.replace('年', '_').replace('月', '')}.html",
        prev_link=prev_link,
        next_link=next_link
    )


def convert_md_to_html(input_file, output_dir=None):
    """
    主函数：将Markdown文件转换为HTML
    """
    # 确定输出目录
    if output_dir is None:
        output_dir = os.path.splitext(input_file)[0] + "_html"
    
    # 读取Markdown文件
    with open(input_file, 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # 解析条目
    entries = parse_markdown_entries(markdown_content)
    
    # 按月份分组
    entries_by_month = group_entries_by_month(entries)
    
    # 生成HTML页面
    generate_html_page(entries_by_month, output_dir)
    
    print(f"转换完成！HTML文件已生成到: {output_dir}")
    print(f"总共处理了 {len(entries)} 条动态，分布在 {len(entries_by_month)} 个月份中")


def entries_by_month(): 
    """
    这个函数是为了在generate_entry_page中能够访问全局的entries_by_month
    实际使用时会在主函数中设置
    """
    pass


# 全局变量，用于在不同函数间共享数据
_global_entries_by_month = {}


def convert_md_to_html_with_global_access(input_file, output_dir=None):
    """
    修改版主函数，使用全局变量共享数据
    """
    global _global_entries_by_month
    
    # 确定输出目录
    if output_dir is None:
        output_dir = os.path.splitext(input_file)[0] + "_html"
    
    # 读取Markdown文件
    with open(input_file, 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # 解析条目
    entries = parse_markdown_entries(markdown_content)
    
    # 按月份分组
    _global_entries_by_month = group_entries_by_month(entries)
    
    # 生成HTML页面
    generate_html_page(_global_entries_by_month, output_dir)
    
    print(f"转换完成！HTML文件已生成到: {output_dir}")
    print(f"总共处理了 {len(entries)} 条动态，分布在 {len(_global_entries_by_month)} 个月份中")


def get_global_entries_by_month():
    """辅助函数，让generate_entry_page可以访问全局变量"""
    global _global_entries_by_month
    return _global_entries_by_month


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python convert_md_to_html.py <input_md_file> [output_dir]")
        print("示例: python convert_md_to_html.py 2023年/output.md output_html")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    convert_md_to_html_with_global_access(input_file, output_dir)