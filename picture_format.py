#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片格式转换工具
支持将文件夹中的图片批量转换为JPEG和WebP格式
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
WHY?
一般而言用AI处理过后的素材格式为 png 这种格式不利于网站加载
一般来说 除了 logo 等使用 svg 外 都使用 webP > jpeg 
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Written by Alex Cou 
On 25-11-28
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
from pathlib import Path
import threading


class ImageConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片格式转换工具")
        self.root.geometry("600x400")
        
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
        
        # 格式选择
        frame_format = tk.Frame(self.root, padx=10, pady=10)
        frame_format.pack(fill=tk.X)
        
        tk.Label(frame_format, text="转换格式:").pack(side=tk.LEFT)
        self.jpeg_var = tk.BooleanVar(value=True)
        self.webp_var = tk.BooleanVar(value=True)
        tk.Checkbutton(frame_format, text="JPEG", variable=self.jpeg_var).pack(side=tk.LEFT, padx=10)
        tk.Checkbutton(frame_format, text="WebP", variable=self.webp_var).pack(side=tk.LEFT)
        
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
                                       bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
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
        
        if not self.jpeg_var.get() and not self.webp_var.get():
            messagebox.showerror("错误", "请至少选择一种转换格式")
            return
        
        # 在新线程中执行转换
        self.convert_button.config(state=tk.DISABLED)
        thread = threading.Thread(target=self.convert_images)
        thread.start()
    
    # 压缩大小 
    def save_with_size_limit(self, img, output_path, format_type, max_size_mb=1):
        """保存图片并确保文件大小不超过指定限制"""
        max_size_bytes = max_size_mb * 1024 * 1024
        quality = 95
        min_quality = 20
        
        while quality >= min_quality:
            img.save(output_path, format_type, quality=quality)
            file_size = os.path.getsize(output_path)
            
            if file_size <= max_size_bytes:
                if quality < 95:
                    size_mb = file_size / (1024 * 1024)
                    self.log(f"  → 压缩至 {size_mb:.2f}MB (质量: {quality})")
                return True
            
            quality -= 5
        
        # 如果质量降到最低仍然超过限制，尝试缩小尺寸
        self.log(f"  → 质量已降至最低，尝试缩小尺寸...")
        scale = 0.9
        while scale >= 0.3:
            new_size = (int(img.width * scale), int(img.height * scale))
            resized_img = img.resize(new_size, Image.Resampling.LANCZOS)
            resized_img.save(output_path, format_type, quality=min_quality)
            file_size = os.path.getsize(output_path)
            
            if file_size <= max_size_bytes:
                size_mb = file_size / (1024 * 1024)
                self.log(f"  → 缩小至 {new_size[0]}x{new_size[1]}, {size_mb:.2f}MB")
                return True
            
            scale -= 0.1
        
        return False
    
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
        self.log(f"找到 {total_files} 个图片文件")
        self.progress['maximum'] = total_files
        
        # 创建输出文件夹
        jpeg_folder = os.path.join(self.output_folder, "jpeg")
        webp_folder = os.path.join(self.output_folder, "webp")
        
        if self.jpeg_var.get():
            os.makedirs(jpeg_folder, exist_ok=True)
        if self.webp_var.get():
            os.makedirs(webp_folder, exist_ok=True)
        
        success_count = 0
        error_count = 0
        
        for idx, image_path in enumerate(image_files, 1):
            try:
                filename = Path(image_path).stem
                self.status_label.config(text=f"正在转换: {Path(image_path).name} ({idx}/{total_files})")
                
                with Image.open(image_path) as img:
                    # 转换为RGB模式（某些格式如PNG可能有透明通道）
                    if img.mode in ('RGBA', 'LA', 'P'):
                        rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                        img = rgb_img
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    # 保存为JPEG（带大小限制）
                    if self.jpeg_var.get():
                        jpeg_path = os.path.join(jpeg_folder, f"{filename}.jpg")
                        self.save_with_size_limit(img, jpeg_path, 'JPEG')
                    
                    # 保存为WebP（带大小限制）
                    if self.webp_var.get():
                        webp_path = os.path.join(webp_folder, f"{filename}.webp")
                        self.save_with_size_limit(img, webp_path, 'WEBP')
                
                success_count += 1
                self.log(f"✓ 成功转换: {Path(image_path).name}")
                
            except Exception as e:
                error_count += 1
                self.log(f"✗ 转换失败: {Path(image_path).name} - {str(e)}")
            
            self.progress['value'] = idx
            self.root.update_idletasks()
        
        self.status_label.config(text="转换完成")
        self.log(f"\n转换完成！成功: {success_count}, 失败: {error_count}")
        messagebox.showinfo("完成", f"转换完成！\n成功: {success_count}\n失败: {error_count}")
        self.convert_button.config(state=tk.NORMAL)


def main():
    root = tk.Tk()
    app = ImageConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
