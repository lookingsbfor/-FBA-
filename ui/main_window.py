import os
import platform
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import sys
from core.pdf_processor import PDFProcessor
from core.data_handler import DataHandler
from config.settings import Settings


class PDFProcessorApp:
    """PDF处理应用程序的主类"""
    def __init__(self, root):
        """初始化应用程序"""
        self.root = root
        self.root.title("亚马逊 FBA 货件标签数据提取处理工具")  # 设置窗口标题
        self.root.geometry("800x600")  # 设置窗口大小
        
        # 初始化各个组件
        self.processor = PDFProcessor()
        self.settings = Settings()
        self.pdf_files = []  # 存储选择的PDF文件列表
        self.excel_path = self.get_default_download_path()  # 获取默认下载路径作为Excel保存路径
        
        # 检查并安装必要的依赖
        self.check_dependencies()
        
        # 创建UI元素
        self.create_widgets()
    
    def get_default_download_path(self):
        """获取系统默认的下载文件夹路径"""
        if platform.system() == "Windows":  # Windows系统
            import winreg
            sub_key = r'SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders'
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub_key) as key:
                return winreg.QueryValueEx(key, '{374DE290-123F-4565-9164-39C4925E467B}')[0]
        elif platform.system() == "Darwin":  # macOS系统
            return os.path.join(os.path.expanduser("~"), "Downloads")
        else:  # Linux及其他系统
            return os.path.join(os.path.expanduser("~"), "Downloads")
    
    def check_dependencies(self):
        """检查并安装必要的依赖库"""
        missing_deps = []  # 存储缺失的依赖
        
        try:
            import openpyxl  # 检查openpyxl是否已安装
        except ImportError:
            missing_deps.append("openpyxl")
        
        if missing_deps:  # 如果有缺失的依赖
            result = messagebox.askyesno(
                "缺少依赖", 
                f"检测到缺少以下依赖库: {', '.join(missing_deps)}\n\n是否现在安装?"
            )
            
            if result:  # 用户选择安装
                try:
                    for dep in missing_deps:
                        subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
                    messagebox.showinfo("安装完成", "所有依赖已成功安装!")
                except Exception as e:
                    messagebox.showerror("安装失败", f"安装依赖时出错: {str(e)}\n请手动安装: pip install {' '.join(missing_deps)}")
                    sys.exit(1)
            else:  # 用户选择不安装
                messagebox.showwarning("缺少依赖", f"请手动安装缺少的依赖: pip install {' '.join(missing_deps)}")
                sys.exit(1)
    
    def create_widgets(self):
        """创建GUI界面元素"""
        # 文件选择框架
        file_frame = tk.Frame(self.root)
        file_frame.pack(pady=10, padx=10, fill=tk.X)
        
        # 选择PDF文件按钮
        self.select_button = tk.Button(file_frame, text="选择PDF文件", command=self.select_files)
        self.select_button.pack(side=tk.LEFT, padx=5)
        
        # 清空列表按钮
        self.clear_button = tk.Button(file_frame, text="清空列表", command=self.clear_files)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        # 开始处理按钮
        self.start_button = tk.Button(file_frame, text="开始处理", command=self.process_files, bg="#4CAF50", fg="white")
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        # 文件列表框架
        list_frame = tk.Frame(self.root)
        list_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        # 文件列表标签
        self.file_list_label = tk.Label(list_frame, text="已选择的PDF文件:")
        self.file_list_label.pack(anchor=tk.W)
        
        # 文件列表框
        self.file_listbox = tk.Listbox(list_frame)
        self.file_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Excel保存路径框架
        path_frame = tk.LabelFrame(self.root, text="Excel保存路径")
        path_frame.pack(pady=10, padx=10, fill=tk.X)
        
        # 路径显示标签
        self.path_label = tk.Label(path_frame, text=self.excel_path, width=50, anchor=tk.W)
        self.path_label.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.X, expand=True)
        
        # 浏览按钮
        self.browse_button = tk.Button(path_frame, text="浏览", command=self.browse_save_path)
        self.browse_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        # 国家名称管理框架
        country_frame = tk.LabelFrame(self.root, text="国家名称管理")
        country_frame.pack(pady=10, padx=10, fill=tk.X)
        
        # 国家列表显示
        country_list_frame = tk.Frame(country_frame)
        country_list_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(country_list_frame, text="当前筛选国家:").pack(anchor=tk.W)
        
        # 国家列表框
        self.country_listbox = tk.Listbox(country_list_frame, height=4)
        self.country_listbox.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # 填充当前国家列表
        for country in self.settings.countries:
            self.country_listbox.insert(tk.END, country)
        
        # 删除选中按钮
        self.delete_country_button = tk.Button(country_list_frame, text="删除选中", command=self.delete_country)
        self.delete_country_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        # 添加国家框架
        add_country_frame = tk.Frame(country_frame)
        add_country_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(add_country_frame, text="添加国家名称:").pack(anchor=tk.W)
        
        # 添加国家输入框
        self.add_country_entry = tk.Entry(add_country_frame, width=30)
        self.add_country_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # 添加按钮
        self.add_country_button = tk.Button(add_country_frame, text="添加", command=self.add_country)
        self.add_country_button.pack(side=tk.RIGHT)
        
        # 绑定回车键添加国家
        self.add_country_entry.bind('<Return>', lambda event: self.add_country())
        
        
        # 结果输出框架
        result_frame = tk.Frame(self.root)
        result_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        # 结果标签
        self.result_label = tk.Label(result_frame, text="处理结果:")
        self.result_label.pack(anchor=tk.W)
        
        # 结果文本框（带滚动条）
        self.result_text = scrolledtext.ScrolledText(result_frame, wrap=tk.WORD)
        self.result_text.pack(fill=tk.BOTH, expand=True)
    
    def browse_save_path(self):
        """浏览并选择Excel保存路径"""
        path = filedialog.asksaveasfilename(
            title="选择Excel保存位置",
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx")],
            initialdir=os.path.dirname(self.excel_path),
            initialfile=os.path.basename(self.excel_path)
        )
        
        if path:  # 如果用户选择了路径
            self.excel_path = path
            self.path_label.config(text=self.excel_path)
    
    def select_files(self):
        """选择PDF文件"""
        files = filedialog.askopenfilenames(
            title="选择PDF文件",
            filetypes=[("PDF文件", "*.pdf")]
        )
        
        if files:  # 如果用户选择了文件
            for file in files:
                if file not in self.pdf_files:  # 避免重复添加
                    self.pdf_files.append(file)
                    self.file_listbox.insert(tk.END, os.path.basename(file))
    
    def clear_files(self):
        """清空文件列表"""
        self.pdf_files = []
        self.file_listbox.delete(0, tk.END)
        self.result_text.delete(1.0, tk.END)
    
    def process_files(self):
        """处理选中的PDF文件"""
        if not self.pdf_files:
            messagebox.showwarning("警告", "请先选择PDF文件!")
            return
        
        self.result_text.delete(1.0, tk.END)  # 清空结果文本框
        
        # 准备Excel数据
        excel_data = []
        
        for pdf_path in self.pdf_files:
            # 提取PDF数据
            pdf_data = self.processor.process_pdf(pdf_path, self.output_result)
            excel_data.append(pdf_data)
        
        # 保存到Excel
        handler = DataHandler(self.excel_path)
        result_msg = handler.save_to_excel(excel_data)
        self.output_result(f"\n{result_msg}")
        
        self.result_text.see(tk.END)  # 滚动到末尾
        messagebox.showinfo("完成", "所有PDF文件处理完成!")
    
    def output_result(self, text):
        """向结果文本框输出信息"""
        self.result_text.insert(tk.END, text)
        self.result_text.see(tk.END)  # 滚动到末尾
    
    def add_country(self):
        """添加国家到列表"""
        country_name = self.add_country_entry.get().strip()
        if country_name:
            if self.settings.add_country(country_name):
                self.country_listbox.insert(tk.END, country_name)
                self.add_country_entry.delete(0, tk.END)
            else:
                messagebox.showinfo("提示", "该国家已存在！")
        else:
            messagebox.showwarning("警告", "请输入国家名称！")
    
    def delete_country(self):
        """从列表中删除选中的国家"""
        selection = self.country_listbox.curselection()
        if selection:
            index = selection[0]
            country_to_remove = self.country_listbox.get(index)
            if len(self.settings.countries) <= 1:
                messagebox.showwarning("警告", "至少需要保留一个国家！")
                return
            if self.settings.remove_country(country_to_remove):
                self.country_listbox.delete(index)
        else:
            messagebox.showwarning("警告", "请先选择要删除的国家！")