#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片分辨率压缩工具
将图片压缩到 25 MP（百万像素）以下
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
WHY?
某些平台对图片分辨率有限制，例如 "Exceeds maximum image resolution of 25 MP"
这个工具可以自动将超过限制的图片进行等比例缩放
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Written by Alex Cou
On 25-12-06
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
from pathlib import Path
import threading
import math


class ImageCompressorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片分辨率压缩工具")
        self.root.geometry("600x450")
        
        self.source_folder = ""
        self.output_folder = ""
        self.max_megapixels = 25.0  # 默认 25 MP
        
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
        
        # 分辨率限制设置
        frame_limit = tk.Frame(self.root, padx=10, pady=10)
        frame_limit.pack(fill=tk.X)
        
        tk.Label(frame_limit, text="最大分辨率 (MP):").pack(side=tk.LEFT)
        self.mp_entry = tk.Entry(frame_limit, width=10)
        self.mp_entry.insert(0, "25")
        self.mp_entry.pack(side=tk.LEFT, padx=10)
        tk.Label(frame_limit, text="百万像素", fg="gray").pack(side=tk.LEFT)
        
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
        
        tk.Label(frame_log, text="处理日志:").pack(anchor="w")
        
        scrollbar = tk.Scrollbar(frame_log)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(frame_log, height=10, yscrollcommand=scrollbar.set)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)
        
        # 压缩按钮
        frame_button = tk.Frame(self.root, padx=10, pady=10)
        frame_button.pack(fill=tk.X)
        
        self.compress_button = tk.Button(frame_button, text="开始压缩", command=self.start_compression, 
                                        bg="#2196F3", fg="white", font=("Arial", 12, "bold"))
        self.compress_button.pack(fill=tk.X)
    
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
    
    def start_compression(self):
        if not self.source_folder:
            messagebox.showerror("错误", "请选择源文件夹")
            return
        
        if not self.output_folder:
            messagebox.showerror("错误", "请选择输出文件夹")
            return
        
        try:
            self.max_megapixels = float(self.mp_entry.get())
            if self.max_megapixels <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("错误", "请输入有效的分辨率限制（正数）")
            return
        
        # 在新线程中执行压缩
        self.compress_button.config(state=tk.DISABLED)
        thread = threading.Thread(target=self.compress_images)
        thread.start()
    
    def calculate_new_dimensions(self, width, height, max_mp):
        """计算新的图片尺寸以满足分辨率限制"""
        current_mp = (width * height) / 1_000_000
        
        if current_mp <= max_mp:
            return width, height, False  # 不需要压缩
        
        # 计算缩放比例
        scale = math.sqrt(max_mp / current_mp)
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        return new_width, new_height, True
    
    def compress_images(self):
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
            self.compress_button.config(state=tk.NORMAL)
            return
        
        total_files = len(image_files)
        self.log(f"找到 {total_files} 个图片文件")
        self.log(f"分辨率限制: {self.max_megapixels} MP\n")
        self.progress['maximum'] = total_files
        
        # 创建输出文件夹
        os.makedirs(self.output_folder, exist_ok=True)
        
        success_count = 0
        skipped_count = 0
        error_count = 0
        
        for idx, image_path in enumerate(image_files, 1):
            try:
                filename = Path(image_path).name
                file_ext = Path(image_path).suffix.lower()
                self.status_label.config(text=f"正在处理: {filename} ({idx}/{total_files})")
                
                with Image.open(image_path) as img:
                    width, height = img.size
                    current_mp = (width * height) / 1_000_000
                    
                    self.log(f"处理: {filename}")
                    self.log(f"  原始尺寸: {width}x{height} ({current_mp:.2f} MP)")
                    
                    # 计算新尺寸
                    new_width, new_height, needs_resize = self.calculate_new_dimensions(
                        width, height, self.max_megapixels
                    )
                    
                    output_path = os.path.join(self.output_folder, filename)
                    
                    if needs_resize:
                        # 需要压缩
                        resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                        new_mp = (new_width * new_height) / 1_000_000
                        self.log(f"  压缩至: {new_width}x{new_height} ({new_mp:.2f} MP)")
                        
                        # 根据原始格式保存
                        if file_ext in ['.jpg', '.jpeg']:
                            resized_img.save(output_path, 'JPEG', quality=95)
                        elif file_ext == '.webp':
                            resized_img.save(output_path, 'WEBP', quality=95)
                        elif file_ext == '.png':
                            resized_img.save(output_path, 'PNG', optimize=True)
                        else:
                            resized_img.save(output_path)
                        
                        success_count += 1
                        self.log(f"  ✓ 压缩成功")
                    else:
                        # 不需要压缩，直接复制
                        img.save(output_path)
                        skipped_count += 1
                        self.log(f"  → 无需压缩，已复制")
                
            except Exception as e:
                error_count += 1
                self.log(f"  ✗ 处理失败: {str(e)}")
            
            self.log("")  # 空行分隔
            self.progress['value'] = idx
            self.root.update_idletasks()
        
        self.status_label.config(text="处理完成")
        summary = f"\n{'='*50}\n处理完成！\n压缩: {success_count}\n跳过: {skipped_count}\n失败: {error_count}\n{'='*50}"
        self.log(summary)
        messagebox.showinfo("完成", f"处理完成！\n\n压缩: {success_count}\n跳过: {skipped_count}\n失败: {error_count}")
        self.compress_button.config(state=tk.NORMAL)


def main():
    root = tk.Tk()
    app = ImageCompressorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
