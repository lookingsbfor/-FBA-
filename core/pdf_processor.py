import fitz  # PyMuPDF - 用于处理PDF文件
import re
from datetime import datetime
from config.settings import Settings


class PDFProcessor:
    """处理PDF文件的类"""
    
    def __init__(self):
        self.settings = Settings()
        # 内置的正则表达式
        self.tracking_pattern = self.settings.tracking_pattern
        self.pattern1 = self.settings.pattern1
        self.pattern2 = self.settings.pattern2
        self.pattern3 = self.settings.pattern3
        self.pattern4 = self.settings.pattern4

    def process_pdf(self, pdf_path, result_callback=None):
        """
        处理单个PDF文件
        :param pdf_path: PDF文件路径
        :param result_callback: 回调函数，用于输出处理结果
        :return: 提取的数据字典
        """
        if result_callback:
            result_callback(f"\n\n===== 处理文件: {pdf_path} =====\n\n")
        
        # 初始化当前PDF的数据
        current_pdf_data = {
            "序号": "",
            "日期": datetime.now().strftime("%Y-%m-%d"),
            "柜号/客单": "",
            "转单号": "",
            "服务类型": "",
            "发往国家": "",
            "仓库代码": "",
            "件数": "",
            "收费重(KG)": "",
            "发货地": ""
        }
        
        try:
            # 打开PDF文件
            pdf_document = fitz.open(pdf_path)
            
            # 使用正则表达式查找转单号并处理
            if result_callback:
                result_callback("匹配的转单号:\n")
            found_tracking_numbers = False
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                text = page.get_text()
                # 使用用户定义的正则表达式查找转单号
                # 修正正则表达式，去掉开头和结尾的锚点符号，因为它们不会在文本中间匹配
                clean_pattern = self.tracking_pattern.strip('^$')
                tracking_matches = re.findall(clean_pattern, text, re.MULTILINE)
                
                if tracking_matches:
                    found_tracking_numbers = True
                    if result_callback:
                        result_callback(f"  第 {page_num + 1} 页:\n")
                    for tracking in tracking_matches:
                        # 去除尾部包含U00/V00及之后的所有字符
                        processed_tracking = re.sub(r'[UV]\d{2}\w*$', '', tracking)
                        if result_callback:
                            result_callback(f"    原始: {tracking}, 处理后: {processed_tracking}\n")
                        if not current_pdf_data["转单号"]:
                            current_pdf_data["转单号"] = processed_tracking
            
            if not found_tracking_numbers:
                if result_callback:
                    result_callback("  未找到匹配的转单号\n")
            
            # 查找匹配的文本
            if result_callback:
                result_callback("\n匹配的文本 (FBA STA):\n")
            found_matches1 = False
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                text = page.get_text()
                matches1 = re.findall(self.pattern1, text)
                
                if matches1:
                    found_matches1 = True
                    if result_callback:
                        result_callback(f"  第 {page_num + 1} 页:\n")
                    for match in matches1:
                        # 只输出最后四位字符
                        last_four_chars = match[-4:]
                        if result_callback:
                            result_callback(f"    {last_four_chars}\n")
                        current_pdf_data["仓库代码"] = last_four_chars
            
            if not found_matches1:
                if result_callback:
                    result_callback("  未找到匹配的文本\n")
            
            # 查找匹配的纸箱数量
            if result_callback:
                result_callback("\n匹配的文本 (纸箱数量):\n")
            found_matches2 = False
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                text = page.get_text()
                matches2 = re.findall(self.pattern2, text)
                
                if matches2:
                    found_matches2 = True
                    if result_callback:
                        result_callback(f"  第 {page_num + 1} 页:\n")
                    for match in matches2:
                        if result_callback:
                            result_callback(f"    {match}\n")
                        current_pdf_data["件数"] = match
            
            if not found_matches2:
                # 如果没有找到匹配的纸箱数量，则使用PDF的页数作为纸箱数量
                pdf_page_count = len(pdf_document)
                current_pdf_data["件数"] = str(pdf_page_count)
                if result_callback:
                    result_callback(f"  未找到匹配的纸箱数量，使用PDF页数: {pdf_page_count}\n")
            else:
                if result_callback:
                    result_callback(f"  已设置件数为: {current_pdf_data['件数']}\n")
            
            # 查找发货地
            if result_callback:
                result_callback("\n匹配的文本 (发货地):\n")
            found_matches3 = False
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                text = page.get_text()
                matches3 = re.search(self.pattern3, text)
                
                if matches3:
                    found_matches3 = True
                    if result_callback:
                        result_callback(f"  第 {page_num + 1} 页:\n")
                    if result_callback:
                        result_callback(f"    {matches3.group(1)}\n")
                    current_pdf_data["发货地"] = matches3.group(1)
            
            if not found_matches3:
                if result_callback:
                    result_callback("  未找到匹配的文本\n")
            
            # 查找国家名称
            if result_callback:
                result_callback("\n匹配的文本 (国家名称):\n")
            found_matches4 = False
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                text = page.get_text()
                matches4 = re.findall(self.pattern4, text)
                
                if matches4:
                    found_matches4 = True
                    if result_callback:
                        result_callback(f"  第 {page_num + 1} 页:\n")
                    # 去重，避免重复显示相同的国家名称
                    unique_countries = list(set(matches4))
                    for country in unique_countries:
                        if result_callback:
                            result_callback(f"    {country}\n")
                        current_pdf_data["发往国家"] = country
            
            if not found_matches4:
                if result_callback:
                    result_callback("  未找到匹配的国家名称\n")
            
            pdf_document.close()
            
        except Exception as e:
            if result_callback:
                result_callback(f"处理文件时出错: {str(e)}\n")
        
        return current_pdf_data