import re


class Settings:
    """应用配置类"""
    
    def __init__(self):
        # 内置的正则表达式
        self.tracking_pattern = r'^FBA[A-Z0-9]{12,16}$'  # 转单号
        self.pattern1 = r'FBA STA \(\d{2}/\d{2}/\d{4} \d{2}:\d{2}\)-[A-Z]{3}\d'  # FBA STA
        self.pattern2 = r'共[^0-9]*(\d+)'  # 纸箱数量
        self.pattern3 = r'发货地[：:]\s*([^\s\n]+)'  # 发货地
        
        # 初始化国家列表
        self.countries = ["美国", "法国", "德国", "澳大利亚", "英国", "加拿大", "England"]
        # 基于国家列表生成正则表达式
        self.update_country_pattern()
    
    def update_country_pattern(self):
        """根据当前国家列表更新国家匹配的正则表达式"""
        # 转义特殊字符并创建正则表达式
        escaped_countries = [re.escape(country) for country in self.countries]
        self.pattern4 = f'({"|".join(escaped_countries)})'
    
    def add_country(self, country_name):
        """添加国家到列表"""
        if country_name not in self.countries:
            self.countries.append(country_name)
            self.update_country_pattern()
            return True
        return False
    
    def remove_country(self, country_name):
        """从列表中删除国家"""
        if country_name in self.countries and len(self.countries) > 1:
            self.countries.remove(country_name)
            self.update_country_pattern()
            return True
        return False