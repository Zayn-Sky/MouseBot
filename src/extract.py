#!/usr/bin/env python3
"""
从 data/raw/1.md 文件中提取结构化数据到 data/processed/*.csv
需要提取的属性列为：
1. PID
2. IUPAC NAME (例如第一个就是polyethene)
3. CU formula
4. img (base64编码的图片数据)
5. Dielectric constant AC Median
6. Dielectric constant AC Mode
7. Dielectric constant AC Variance
"""

import re
import csv
from pathlib import Path
from typing import List, Dict, Tuple


class MarkdownParser:
    """Markdown文件解析器"""

    ENTRY_PATTERN = r'(?:^|\n)-?\s*##### \d+\. \[[^\]]+\].*?(?=(?:\n-?\s*##### \d+\. \[|$))'
    NAME_PATTERN = r'##### \d+\. \[([^\]]+)\]'
    ID_PATTERN = r'(PID|COID|BDID|CUID):\s*([A-Z0-9]+)\s+CU formula:\s*([^\s\[]+)'
    IMG_PATTERN = r'!\[image\]\(data:image/png;base64,(.*?)\)'
    TABLE_PATTERN = r'Dielectric constant AC.*?\|\s*([^\|]+)\s*\|\s*([^\|]+)\s*\|\s*([^\|]+)\s*\|'

    def __init__(self, md_file_path: str):
        self.md_file_path = Path(md_file_path)
        self.content = self._read_file()

    def _read_file(self) -> str:
        """读取文件内容"""
        return self.md_file_path.read_text(encoding='utf-8')

    def parse_entries(self) -> List[Dict[str, str]]:
        """解析所有条目"""
        entries = re.findall(self.ENTRY_PATTERN, self.content, re.DOTALL)
        return [self._parse_single_entry(i, entry) for i, entry in enumerate(entries, 1)]

    def _parse_single_entry(self, index: int, entry: str) -> Dict[str, str]:
        """解析单个条目"""
        name = self._extract_name(entry)
        id_type, id_value, cu_formula = self._extract_id_and_formula(entry)
        img_base64 = self._extract_image(entry)
        median, mode, variance = self._extract_table_data(entry)

        # 初始化所有ID列为空
        result = {
            'PID': '',
            'COID': '',
            'BDID': '',
            'CUID': '',
            'IUPAC_NAME': name,
            'CU_formula': cu_formula,
            'img': img_base64,
            'Dielectric_constant_AC_Median': self._clean_value(median),
            'Dielectric_constant_AC_Mode': self._clean_value(mode),
            'Dielectric_constant_AC_Variance': self._clean_value(variance)
        }

        # 根据ID类型设置对应的列
        if id_type in result:
            result[id_type] = id_value

        return result

    def _extract_name(self, entry: str) -> str:
        """提取IUPAC名称"""
        match = re.search(self.NAME_PATTERN, entry)
        return match.group(1).strip() if match else ""

    def _extract_id_and_formula(self, entry: str) -> Tuple[str, str, str]:
        """提取ID类型、ID值和CU formula"""
        match = re.search(self.ID_PATTERN, entry)
        return (match.group(1).strip(), match.group(2).strip(), match.group(3).strip()) if match else ("", "", "")

    def _extract_image(self, entry: str) -> str:
        """提取图片base64数据，支持多个图片用 // 分隔"""
        matches = re.findall(self.IMG_PATTERN, entry, re.DOTALL)
        if matches:
            # 用 // 分隔多个图片
            return " // ".join(match.strip() for match in matches)
        return ""

    def _extract_table_data(self, entry: str) -> Tuple[str, str, str]:
        """提取表格数据"""
        lines = entry.split('\n')
        for line in lines:
            # 只处理包含数值的行，跳过表头行和分隔行
            line = line.strip()
            if 'Dielectric constant AC' in line and '|' in line and not line.startswith('| ---'):
                parts = [p.strip() for p in line.split('|')]
                # markdown表格以|开头，所以parts[0]是空字符串
                # 我们需要提取第2、3、4列（索引2、3、4）
                if len(parts) >= 5:  # 至少需要5个部分：空、链接、median、mode、variance
                    median = parts[2] if len(parts) > 2 else ""
                    mode = parts[3] if len(parts) > 3 else ""
                    variance = parts[4] if len(parts) > 4 else ""
                    return median, mode, variance

        # 如果标准格式没找到，尝试正则匹配
        match = re.search(self.TABLE_PATTERN, entry, re.DOTALL)
        return (match.group(1).strip(), match.group(2).strip(), match.group(3).strip()) if match else ("", "", "")

    def _clean_value(self, value: str) -> str:
        """清理数据值"""
        value = value.strip()
        return "" if value in ['-', 'none', 'None'] else value


class DataExporter:
    """数据导出器"""

    FIELDNAMES = [
        'PID',
        'COID',
        'BDID',
        'CUID',
        'IUPAC_NAME',
        'CU_formula',
        'img',
        'Dielectric_constant_AC_Median',
        'Dielectric_constant_AC_Mode',
        'Dielectric_constant_AC_Variance'
    ]

    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_csv(self, data_list: List[Dict[str, str]], base_filename: str) -> str:
        """导出为CSV文件"""
        # 从base_filename中提取数字部分，如从"1.md"提取"1"
        if base_filename.endswith('.md'):
            csv_name = base_filename[:-3] + '.csv'
        else:
            csv_name = base_filename + '.csv'

        csv_file = self.output_dir / csv_name

        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(data_list)

        return str(csv_file)


if __name__ == '__main__':
    project_root = Path(__file__).parent.parent
    raw_dir = project_root / 'tests' / 'tmp'
    output_dir = project_root / 'data' / 'processed'

    # 获取所有.md文件
    md_files = list(raw_dir.glob('*.md'))

    if not md_files:
        print(f"错误: 在 {raw_dir} 目录中未找到.md文件")
        exit(1)

    exporter = DataExporter(str(output_dir))
    total_records = 0
    all_data = []

    for md_file in md_files:
        parser = MarkdownParser(str(md_file))
        data_list = parser.parse_entries()
        all_data.extend(data_list)
        print(f"处理 {md_file.name}: 提取 {len(data_list)} 条记录")
        total_records += len(data_list)

    csv_file = exporter.export_csv(all_data, "1.md")
    print(f"处理完成! 共处理 {len(md_files)} 个文件，提取 {total_records} 条记录")
    print(f"数据已保存到: {csv_file}")