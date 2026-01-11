#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将文本格式的日志转换为markdown格式
支持不同年份的日志处理
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Tuple


class LogConverter:
    def __init__(self, base_path: str = "."):
        """
        初始化转换器
        
        Args:
            base_path: 基础路径，默认为当前目录
        """
        self.base_path = Path(base_path)
        
        # 日期时间正则表达式，用于匹配 "2023年01月03日 19:40:50" 格式
        self.date_time_pattern = re.compile(
            r'(\d{4})年(\d{2})月(\d{2})日\s+(\d{2}):(\d{2}):(\d{2})'
        )
        
        # 图片引用正则表达式，用于匹配 "[图片：20230103-194050-1.jpeg]" 格式
        self.image_pattern = re.compile(r'\[图片：([^\]]+)\]')
        
        # 视频引用正则表达式，用于匹配 "[视频：20230103-194050-1.mp4]" 格式
        self.video_pattern = re.compile(r'\[视频：([^\]]+)\]')

    def parse_log_file(self, txt_file_path: str) -> List[Dict]:
        """
        解析文本日志文件
        
        Args:
            txt_file_path: 输入的文本文件路径
            
        Returns:
            解析后的日志列表，每个元素包含日期、文案和图片信息
        """
        with open(txt_file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        logs = []
        current_log = {}
        current_date = None
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # 检查是否是日期时间行
            date_match = self.date_time_pattern.match(line)
            if date_match:
                # 如果已有当前日志，则保存
                if current_log:
                    logs.append(current_log)
                
                # 提取日期时间信息
                year, month, day, hour, minute, second = date_match.groups()
                current_date = {
                    'year': int(year),
                    'month': int(month),
                    'day': int(day),
                    'hour': int(hour),
                    'minute': int(minute),
                    'second': int(second),
                    'full_date': f"{year}年{month.zfill(2)}月{day.zfill(2)}日 {hour}:{minute}:{second}"
                }
                
                # 初始化新的日志项
                current_log = {
                    'date': current_date,
                    'text': [],
                    'images': [],
                    'videos': []
                }
            else:
                # 如果当前没有日志项，跳过
                if not current_log:
                    i += 1
                    continue
                
                # 检查是否是图片或视频引用
                image_matches = self.image_pattern.findall(line)
                video_matches = self.video_pattern.findall(line)
                
                if image_matches:
                    # 添加图片到当前日志
                    for img_name in image_matches:
                        current_log['images'].append(img_name)
                elif video_matches:
                    # 添加视频到当前日志
                    for vid_name in video_matches:
                        current_log['videos'].append(vid_name)
                else:
                    # 添加文案到当前日志
                    if line:  # 只添加非空行
                        current_log['text'].append(line)
            
            i += 1
        
        # 添加最后一个日志
        if current_log:
            logs.append(current_log)
        
        return logs
    
    def find_image_path(self, year: int, month: int, image_name: str) -> str:
        """
        根据年份、月份和图片名称查找图片路径
        
        Args:
            year: 年份
            month: 月份
            image_name: 图片文件名
            
        Returns:
            相对图片路径
        """
        # 构建图片目录路径
        images_dir = self.base_path / f"{year}年" / "图片&视频" / f"{month}月"
        
        # 检查图片是否存在
        image_path = images_dir / image_name
        if image_path.exists():
            return f"../{year}年/图片&视频/{month}月/{image_name}"
        else:
            # 如果图片不存在，返回原始名称作为占位符
            return f"[图片未找到: {image_name}]"
    
    def extract_month_from_filename(self, filename: str) -> int:
        """
        从文件名中提取月份信息
        文件名格式如: 20230103-194050-1.jpeg
        
        Args:
            filename: 文件名
            
        Returns:
            月份数字
        """
        try:
            # 提取年月日部分 (前8个字符)
            date_part = filename[:8]
            year = int(date_part[:4])
            month = int(date_part[4:6])
            day = int(date_part[6:8])
            return month
        except (ValueError, IndexError):
            # 如果无法从文件名中提取月份，则返回None
            return None

    def find_image_path_by_filename(self, filename: str) -> str:
        """
        通过文件名中的日期信息来查找图片路径
        
        Args:
            filename: 图片文件名
            
        Returns:
            相对图片路径
        """
        # 尝试从文件名中提取月份
        month_num = self.extract_month_from_filename(filename)
        if month_num is not None:
            # 根据年份和月份构建路径
            # 这里假设图片在当前工作目录的年份文件夹中
            year = int(filename[:4])
            images_dir = self.base_path / f"{year}年" / "图片&视频" / f"{month_num}月"
            
            image_path = images_dir / filename
            if image_path.exists():
                return f"../{year}年/图片&视频/{month_num}月/{filename}"
        
        # 如果无法从文件名推断路径，则返回未找到信息
        return f"[图片未找到: {filename}]"
    
    def convert_to_markdown(self, logs: List[Dict], output_path: str):
        """
        将解析的日志转换为markdown格式并保存
        
        Args:
            logs: 解析后的日志列表
            output_path: 输出文件路径
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            for log in logs:
                # 写入日期标题
                date_str = log['date']['full_date']
                f.write(f"# {date_str}\n\n")
                
                # 写入文案
                for text_line in log['text']:
                    f.write(f"{text_line}\n")
                
                # 添加换行
                if log['text']:
                    f.write("\n")
                
                # 写入图片引用
                for img_name in log['images']:
                    # 优先通过文件名中的日期信息查找图片
                    img_path = self.find_image_path_by_filename(img_name)
                    if img_path.startswith("../"):  # 如果找到了图片
                        f.write(f"![{img_name}]({img_path})\n")
                    else:  # 如果图片未找到
                        f.write(f"{img_path}\n")
                
                # 写入视频引用（如果需要支持视频的话）
                for vid_name in log['videos']:
                    vid_path = self.find_image_path_by_filename(vid_name)  # 使用相同方法查找视频
                    if vid_path.startswith("../"):  # 如果找到了视频
                        # 对于视频，我们可以使用HTML标签
                        f.write(f'<video controls src="{vid_path}"></video>\n')
                    else:  # 如果视频未找到
                        f.write(f"{vid_path}\n")
                
                # 在日志之间添加分隔线
                f.write("\n---\n\n")

    def convert(self, input_txt: str, output_md: str):
        """
        执行完整的转换过程
        
        Args:
            input_txt: 输入的文本文件路径
            output_md: 输出的markdown文件路径
        """
        print(f"正在解析文件: {input_txt}")
        logs = self.parse_log_file(input_txt)
        print(f"解析完成，共找到 {len(logs)} 条动态")
        
        print(f"正在生成markdown文件: {output_md}")
        self.convert_to_markdown(logs, output_md)
        print("转换完成!")


def main():
    """主函数，提供命令行接口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='将文本日志转换为markdown格式')
    parser.add_argument('input', help='输入的文本文件路径')
    parser.add_argument('-o', '--output', help='输出的markdown文件路径')
    parser.add_argument('--base-path', default='.', help='基础路径，默认为当前目录')
    
    args = parser.parse_args()
    
    # 如果没有指定输出路径，则根据输入路径生成
    if not args.output:
        input_path = Path(args.input)
        args.output = input_path.with_suffix('.md')
    
    converter = LogConverter(base_path=args.base_path)
    converter.convert(args.input, args.output)


if __name__ == "__main__":
    main()