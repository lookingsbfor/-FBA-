import pandas as pd
from datetime import datetime
import os


class DataHandler:
    """处理数据和Excel文件的类"""
    
    def __init__(self, excel_path):
        self.excel_path = excel_path
    
    def save_to_excel(self, data):
        """创建或更新Excel文件"""
        try:
            # 如果用户没有指定文件名，使用默认文件名
            if not self.excel_path.endswith('.xlsx'):
                self.excel_path = os.path.join(self.excel_path, "智能物流.xlsx")
            
            # 尝试打开现有的Excel文件
            if os.path.exists(self.excel_path):
                df = pd.read_excel(self.excel_path)
                # 将新数据追加到现有数据
                new_df = pd.DataFrame(data)
                df = pd.concat([df, new_df], ignore_index=True)
            else:
                # 创建新的DataFrame
                df = pd.DataFrame(data)
            
            # 保存到Excel文件
            df.to_excel(self.excel_path, index=False)
            return f"数据已成功保存到 {self.excel_path}"
            
        except Exception as e:
            # 如果无法打开或保存到指定路径，则创建带有日期的新文件
            try:
                today = datetime.now().strftime("%Y%m%d")
                directory = os.path.dirname(self.excel_path)
                excel_path = os.path.join(directory, f"智能物流{today}.xlsx")
                df = pd.DataFrame(data)
                df.to_excel(excel_path, index=False)
                return f"数据已成功保存到 {excel_path}"
            except Exception as e2:
                return f"保存Excel文件时出错: {str(e2)}"