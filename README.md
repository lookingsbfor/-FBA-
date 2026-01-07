# 亚马逊 FBA 货件标签数据提取处理工具

一个用于处理亚马逊 FBA 货件标签 PDF 文件并自动提取物流信息的工具，能够将 PDF 中的物流数据提取并保存到 Excel 文件中。

## 功能特性

- **自动提取物流信息** - 从 FBA 货件标签 PDF 中自动提取转单号、仓库代码、件数、发货地、目的地国家等信息
- **批量处理** - 支持批量处理多个 PDF 文件，提高工作效率
- **国家筛选** - 可自定义需要匹配的目的国家列表
- **数据导出** - 自动将提取的数据保存到 Excel 文件中
- **图形界面** - 提供友好的图形用户界面，操作简单

## 提取的数据字段

- 序号
- 日期
- 柜号/客单
- 转单号
- 服务类型
- 发往国家
- 仓库代码
- 件数
- 收费重(KG)
- 发货地

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

1. 运行 `python main.py`
2. 点击"选择PDF文件"按钮选择需要处理的 PDF 文件
3. 在国家管理区域添加或删除需要匹配的目的国家
4. 点击"开始处理"按钮进行处理
5. 数据将自动保存到指定的 Excel 文件中

## 项目结构

```
amazon-fba-pdf-extractor/
├── config/                 # 配置相关
│   ├── __init__.py
│   └── settings.py         # 项目设置
├── core/                   # 核心处理逻辑
│   ├── __init__.py
│   ├── pdf_processor.py    # PDF 处理逻辑
│   └── data_handler.py     # 数据处理和 Excel 操作
├── ui/                     # 图形界面相关代码
│   ├── __init__.py
│   └── main_window.py      # 主界面
├── README.md
├── requirements.txt        # 项目依赖
├── .gitignore             # Git 忽略配置
└── main.py                # 主程序入口
```

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个工具。