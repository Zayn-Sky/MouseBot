import re
import csv
import os

def extract_polymer_info(input_path, output_path):
    # 检查输入文件是否存在
    if not os.path.exists(input_path):
        print(f"错误: 找不到文件 {input_path}")
        return

    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"读取文件出错: {e}")
        return

    # 定义需要的字段及其在Markdown表格中的键名映射
    # 左边是Markdown表格中的 Key (包含冒号), 右边是 CSV 表头名称
    field_mapping = {
        "Polymer ID(PID):": "Polymer ID(PID)",
        "IUPAC structure based name:": "IUPAC structure based name",
        "IUPAC source based name:": "IUPAC source based name",
        "Other name:": "Other name",
        "Abbreviation:": "Abbreviation",
        "Polymer Class:": "Polymer Class",
        "CU formula:": "CU formula",
        "Formula weight(FW):": "Formula weight(FW)",
        "Smiles:": "Smiles"
    }

    # 定义CSV的列顺序
    headers = [
        "Polymer ID(PID)", 
        "IUPAC structure based name", 
        "IUPAC source based name", 
        "Other name", 
        "Abbreviation", 
        "Polymer Class", 
        "CU formula", 
        "Formula weight(FW)", 
        "Smiles", 
        "img"
    ]

    # 用于存储所有提取出的数据字典
    extracted_data = []

    # 1. 按 "Polymer Information" 分割文本块，每个块代表一个聚合物
    # split后第一个元素通常为空或非相关信息，过滤掉
    chunks = content.split('Polymer Information')

    # 正则表达式：匹配图片 data URI
    # 匹配 ![img](data:image/png;base64,......)
    img_pattern = re.compile(r'!\[.*?\]\((data:image/[a-zA-Z]+;base64,[^\)]+)\)')

    # 正则表达式：匹配表格行 | Key | Value |
    table_row_pattern = re.compile(r'\|\s*(.*?)\s*\|\s*(.*?)\s*\|')

    for chunk in chunks:
        if not chunk.strip():
            continue

        # 初始化当前条目的字典
        entry_data = {header: "" for header in headers}
        
        # 2. 提取图片
        img_match = img_pattern.search(chunk)
        if img_match:
            entry_data["img"] = img_match.group(1)

        # 3. 逐行解析提取表格数据
        lines = chunk.split('\n')
        for line in lines:
            # 匹配表格行
            row_match = table_row_pattern.search(line)
            if row_match:
                key_raw = row_match.group(1).strip()
                value_raw = row_match.group(2).strip()

                # 检查这个 key 是否是我们需要的字段
                if key_raw in field_mapping:
                    target_column = field_mapping[key_raw]
                    entry_data[target_column] = value_raw

        # 只有当提取到了 PID 时才认为这是一个有效数据条目并保存
        if entry_data["Polymer ID(PID)"]:
            extracted_data.append(entry_data)

    # 4. 写入 CSV 文件
    if extracted_data:
        try:
            with open(output_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=headers)
                writer.writeheader()
                writer.writerows(extracted_data)
            print(f"成功提取 {len(extracted_data)} 条数据并保存至 {output_path}")
        except IOError as e:
            print(f"写入CSV文件失败: {e}")
    else:
        print("未提取到任何有效数据。")

if __name__ == "__main__":
    # 文件路径配置
    input_md_file = 'data/raw/Dielectric ConstantAC3.md'
    output_csv_file = 'data/processed/Dielectric ConstantAC3.csv'
    
    extract_polymer_info(input_md_file, output_csv_file)