#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自定义Markdown扩展，用于处理图片的九宫格布局
模仿微博/朋友圈的图片网格显示效果
"""

import re
from markdown.extensions import Extension
from markdown.postprocessors import Postprocessor


class ImageGridPostprocessor(Postprocessor):
    """
    后处理器：查找连续的图片并将其包装在网格容器中
    """
    def run(self, text):
        # 查找连续的图片标签并将其包装在网格容器中
        # 匹配连续的 <img> 标签，它们可能被空白字符分隔
        
        # 首先，我们需要识别连续出现的图片标签
        # 图片标签模式
        img_tag_pattern = r'<img\s+[^>]*?src=["\']([^"\']*)["\'](?:\s+alt=["\']([^"\']*)["\'])?[^>]*/?>'
        
        # 匹配连续图片的模式（可能有空白字符如换行符、空格等分隔）
        # 这里我们寻找连续的图片标签，中间可能有空白字符
        continuous_imgs_pattern = r'(' + img_tag_pattern + r'\s*){2,9}'  # 2到9张图片组成网格
        
        def replace_continuous_images(match):
            matched_text = match.group(0)
            # 提取所有图片标签
            img_tags = re.findall(img_tag_pattern, matched_text)
            
            if len(img_tags) >= 2:  # 至少2张图片才构成网格
                img_count = len(img_tags)
                grid_class = f'image-grid image-grid-{min(img_count, 9)}'
                html = f'<div class="{grid_class}">\n'
                
                for src, alt in img_tags:
                    if not alt:
                        alt = ''
                    html += f'  <div class="image-item"><img src="{src}" alt="{alt}" /></div>\n'
                
                html += '</div>'
                return html
            
            return matched_text  # 如果不满足条件，返回原文本
        
        # 先处理2-9张连续图片的情况
        # 使用更宽松的模式来匹配图片标签及其中间的空白字符
        patterns_and_replacements = [
            # 9张图片
            (r'(<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*/?>\s*){9}', 9),
            # 8张图片
            (r'(<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*/?>\s*){8}', 8),
            # 7张图片
            (r'(<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*/?>\s*){7}', 7),
            # 6张图片
            (r'(<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*/?>\s*){6}', 6),
            # 5张图片
            (r'(<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*/?>\s*){5}', 5),
            # 4张图片
            (r'(<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*/?>\s*){4}', 4),
            # 3张图片
            (r'(<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*/?>\s*){3}', 3),
            # 2张图片
            (r'(<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*/?>\s*){2}', 2),
        ]
        
        # 从最大数量开始替换，避免冲突
        for pattern, count in patterns_and_replacements:
            def make_replacement(match):
                matched_text = match.group(0)
                # 提取所有图片标签
                img_pattern = r'<img\s+[^>]*?src=["\']([^"\']*)["\'](?:\s+alt=["\']([^"\']*)["\'])?[^>]*/?>'
                img_tags = re.findall(img_pattern, matched_text)
                
                if len(img_tags) == count:
                    grid_class = f'image-grid image-grid-{count}'
                    html = f'<div class="{grid_class}">\n'
                    
                    for src, alt in img_tags:
                        if not alt:
                            alt = ''
                        html += f'  <div class="image-item"><img src="{src}" alt="{alt}" /></div>\n'
                    
                    html += '</div>'
                    return html
                
                return match.group(0)
            
            text = re.sub(pattern, make_replacement, text, flags=re.IGNORECASE)
        
        return text


class ImageGridExtension(Extension):
    """
    图片网格扩展主类
    """
    def extendMarkdown(self, md):
        # 添加后处理器，优先级要低，确保在图片被转换为HTML标签后再处理
        md.postprocessors.register(ImageGridPostprocessor(md), 'image_grid_post', 5)


def makeExtension(**kwargs):
    return ImageGridExtension(**kwargs)