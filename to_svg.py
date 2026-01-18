#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片转 SVG 工具
支持将位图转换为 SVG 格式（矢量化追踪或嵌入）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
WHY?
SVG 格式适合 logo、图标等图形，体积小且可无限缩放
提供两种转换方式：
1. 矢量化追踪 - 适合简单图形、logo、图标
2. 嵌入位图 - 将图片嵌入 SVG 容器
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Written by Alex Cou
On 25-12-08
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
from pathlib import Path
import threading
import base64
from io import BytesIO


class ImageToSVGApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片转 SVG 工具")
        self.root.geometry("650x500")
        
        self.source_folder = ""
        self.output_folder = ""
        
        self.setup_ui()
    
    def setup_ui(self):
        # 源文件夹选择
        frame_source = tk.Frame(self.root, padx=10, pady=10)
        frame_source.pack(fill=tk.X)
        
        tk.Label(frame_source, text="源文件夹:").pack(side=tk.LEFT)
        self.source_label = tk.Label(frame_source, text="未选择", fg="gray", anchor="w")
        self.source_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        tk.Button(frame_source, text="选择文件夹", command=self.select_source_folder).pack(side=tk.RIGHT)
        
        # 输出文件夹选择
        frame_output = tk.Frame(self.root, padx=10, pady=10)
        frame_output.pack(fill=tk.X)
        
        tk.Label(frame_output, text="输出文件夹:").pack(side=tk.LEFT)
        self.output_label = tk.Label(frame_output, text="未选择", fg="gray", anchor="w")
        self.output_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        tk.Button(frame_output, text="选择文件夹", command=self.select_output_folder).pack(side=tk.RIGHT)
        
        # 转换模式选择
        frame_mode = tk.Frame(self.root, padx=10, pady=10)
        frame_mode.pack(fill=tk.X)
        
        tk.Label(frame_mode, text="转换模式:").pack(side=tk.LEFT)
        self.mode_var = tk.StringVar(value="embed")
        
        mode_frame = tk.Frame(frame_mode)
        mode_frame.pack(side=tk.LEFT, padx=10)
        
        tk.Radiobutton(mode_frame, text="嵌入位图 (推荐)", variable=self.mode_var, 
                      value="embed").pack(anchor="w")
        tk.Radiobutton(mode_frame, text="矢量化追踪 (需要 potrace)", variable=self.mode_var, 
                      value="trace").pack(anchor="w")
        
        # 说明文字
        info_frame = tk.Frame(self.root, padx=10, pady=5)
        info_frame.pack(fill=tk.X)
        
        info_text = ("💡 提示：\n"
                    "• 嵌入位图：将图片编码后嵌入 SVG，适合所有图片\n"
                    "• 矢量化追踪：将位图转为矢量路径，适合 logo/图标（需安装 potrace）")
        tk.Label(info_frame, text=info_text, justify=tk.LEFT, fg="gray", 
                font=("Arial", 9)).pack(anchor="w")
        
        # 进度条
        frame_progress = tk.Frame(self.root, padx=10, pady=10)
        frame_progress.pack(fill=tk.X)
        
        self.progress = ttk.Progressbar(frame_progress, mode='determinate')
        self.progress.pack(fill=tk.X, pady=5)
        
        self.status_label = tk.Label(frame_progress, text="准备就绪", anchor="w")
        self.status_label.pack(fill=tk.X)
        
        # 日志区域
        frame_log = tk.Frame(self.root, padx=10, pady=10)
        frame_log.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame_log, text="转换日志:").pack(anchor="w")
        
        scrollbar = tk.Scrollbar(frame_log)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(frame_log, height=10, yscrollcommand=scrollbar.set)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)
        
        # 转换按钮
        frame_button = tk.Frame(self.root, padx=10, pady=10)
        frame_button.pack(fill=tk.X)
        
        self.convert_button = tk.Button(frame_button, text="开始转换", command=self.start_conversion, 
                                       bg="#FF9800", fg="white", font=("Arial", 12, "bold"))
        self.convert_button.pack(fill=tk.X)
    
    def select_source_folder(self):
        folder = filedialog.askdirectory(title="选择源文件夹")
        if folder:
            self.source_folder = folder
            self.source_label.config(text=folder, fg="black")
            self.log(f"已选择源文件夹: {folder}")
    
    def select_output_folder(self):
        folder = filedialog.askdirectory(title="选择输出文件夹")
        if folder:
            self.output_folder = folder
            self.output_label.config(text=folder, fg="black")
            self.log(f"已选择输出文件夹: {folder}")
    
    def log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def start_conversion(self):
        if not self.source_folder:
            messagebox.showerror("错误", "请选择源文件夹")
            return
        
        if not self.output_folder:
            messagebox.showerror("错误", "请选择输出文件夹")
            return
        
        # 在新线程中执行转换
        self.convert_button.config(state=tk.DISABLED)
        thread = threading.Thread(target=self.convert_images)
        thread.start()
    
    def image_to_svg_embed(self, image_path, output_path):
        """将图片嵌入到 SVG 中（Base64 编码）"""
        try:
            with Image.open(image_path) as img:
                # 转换为 RGB 模式
                if img.mode in ('RGBA', 'LA'):
                    # 保留透明度
                    pass
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                width, height = img.size
                
                # 将图片转换为 Base64
                buffered = BytesIO()
                img_format = 'PNG' if img.mode in ('RGBA', 'LA', 'P') else 'JPEG'
                img.save(buffered, format=img_format)
                img_base64 = base64.b64encode(buffered.getvalue()).decode()
                
                # 创建 SVG
                mime_type = 'image/png' if img_format == 'PNG' else 'image/jpeg'
                svg_content = f'''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg width="{width}" height="{height}" 
     viewBox="0 0 {width} {height}"
     xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink">
  <image width="{width}" height="{height}" 
         xlink:href="data:{mime_type};base64,{img_base64}"/>
</svg>'''
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(svg_content)
                
                return True, f"{width}x{height}"
                
        except Exception as e:
            return False, str(e)
    
    def image_to_svg_trace(self, image_path, output_path):
        """使用 potrace 进行矢量化追踪"""
        import subprocess
        import tempfile
        
        try:
            # 检查 potrace 是否安装
            try:
                subprocess.run(['potrace', '--version'], 
                             capture_output=True, check=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                return False, "未安装 potrace，请运行: brew install potrace (macOS)"
            
            with Image.open(image_path) as img:
                # 转换为灰度图
                if img.mode != 'L':
                    img = img.convert('L')
                
                # 创建临时 BMP 文件
                with tempfile.NamedTemporaryFile(suffix='.bmp', delete=False) as tmp:
                    tmp_bmp = tmp.name
                    img.save(tmp_bmp, 'BMP')
                
                try:
                    # 使用 potrace 转换
                    result = subprocess.run(
                        ['potrace', '-s', '-o', output_path, tmp_bmp],
                        capture_output=True,
                        text=True,
                        check=True
                    )
                    
                    width, height = img.size
                    return True, f"{width}x{height} (矢量化)"
                    
                finally:
                    # 删除临时文件
                    if os.path.exists(tmp_bmp):
                        os.remove(tmp_bmp)
                        
        except subprocess.CalledProcessError as e:
            return False, f"potrace 错误: {e.stderr}"
        except Exception as e:
            return False, str(e)
    
    def convert_images(self):
        supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
        
        # 获取所有图片文件
        image_files = []
        for root, dirs, files in os.walk(self.source_folder):
            for file in files:
                if Path(file).suffix.lower() in supported_formats:
                    image_files.append(os.path.join(root, file))
        
        if not image_files:
            self.log("未找到支持的图片文件")
            messagebox.showinfo("提示", "未找到支持的图片文件")
            self.convert_button.config(state=tk.NORMAL)
            return
        
        total_files = len(image_files)
        mode = self.mode_var.get()
        mode_name = "嵌入位图" if mode == "embed" else "矢量化追踪"
        
        self.log(f"找到 {total_files} 个图片文件")
        self.log(f"转换模式: {mode_name}\n")
        self.progress['maximum'] = total_files
        
        # 创建输出文件夹
        os.makedirs(self.output_folder, exist_ok=True)
        
        success_count = 0
        error_count = 0
        
        for idx, image_path in enumerate(image_files, 1):
            filename = Path(image_path).stem
            output_path = os.path.join(self.output_folder, f"{filename}.svg")
            
            self.status_label.config(text=f"正在转换: {Path(image_path).name} ({idx}/{total_files})")
            self.log(f"处理: {Path(image_path).name}")
            
            # 根据模式选择转换方法
            if mode == "embed":
                success, info = self.image_to_svg_embed(image_path, output_path)
            else:
                success, info = self.image_to_svg_trace(image_path, output_path)
            
            if success:
                success_count += 1
                self.log(f"  ✓ 转换成功: {info}")
            else:
                error_count += 1
                self.log(f"  ✗ 转换失败: {info}")
            
            self.log("")  # 空行分隔
            self.progress['value'] = idx
            self.root.update_idletasks()
        
        self.status_label.config(text="转换完成")
        summary = f"\n{'='*50}\n转换完成！\n成功: {success_count}\n失败: {error_count}\n{'='*50}"
        self.log(summary)
        messagebox.showinfo("完成", f"转换完成！\n\n成功: {success_count}\n失败: {error_count}")
        self.convert_button.config(state=tk.NORMAL)


def main():
    root = tk.Tk()
    app = ImageToSVGApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
