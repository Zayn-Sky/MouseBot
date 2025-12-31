#!/usr/bin/env python3
"""
工具函数集合，包含：
1. get_pos: 获取鼠标位置
2. a2roll: 将分页的markdown转换为连续的条目
3. extract_data: 从markdown文件中提取结构化数据到CSV
"""

import re
import csv
import sys
import os
from pathlib import Path
from typing import List, Dict, Tuple


def get_pos():
    """获取鼠标当前位置"""
    import pyautogui
    import time
    while True:
        x, y = pyautogui.position()  # 获取当前鼠标坐标
        print(f"鼠标当前位置: ({x}, {y})")
        time.sleep(1)  # 每秒更新一次坐标


def _get_property_name() -> str:
    """从环境变量读取property名称"""
    property_name = os.environ.get('property')
    if not property_name:
        print("错误: 环境变量 'property' 未设置")
        sys.exit(1)
    return property_name


def a2roll(input_file):
    """将分页的markdown转换为连续的条目

    参数:
        input_file: 输入的markdown文件路径
    """
    property_name = _get_property_name()
    output_file = f"data/raw/{property_name}.md"

    ENTRY_PREFIX = re.compile(r'^\s*##### \d+\. ')
    BACK_LINK = re.compile(r'\[BACK\]\(javascript:void\(0\)\)')
    TABLE_SECOND_LINE = re.compile(r'^\| ---- \| ------ \| ---- \| -------- \| --------- \| ---- \|$')
    TABLE_THIRD_LINE = re.compile(r'^\|\s*\|\s*\|\s*\|\s*\|\s*\|\s*\|$')

    all_entries = []
    current_entry = []
    in_entry = False
    table_second_line_collected = False

    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\r\n')

            if ENTRY_PREFIX.match(line):
                if in_entry and current_entry:
                    all_entries.append('\n'.join(current_entry))
                current_entry = [line]
                in_entry = True
                table_second_line_collected = False
            elif in_entry:
                if BACK_LINK.search(line):
                    if current_entry:
                        all_entries.append('\n'.join(current_entry))
                    current_entry = []
                    in_entry = False
                    table_second_line_collected = False
                    continue

                current_entry.append(line)

                if line.strip().startswith('|'):
                    if TABLE_SECOND_LINE.search(line):
                        table_second_line_collected = True
                    elif table_second_line_collected and TABLE_THIRD_LINE.search(line):
                        all_entries.append('\n'.join(current_entry))
                        current_entry = []
                        in_entry = False
                        table_second_line_collected = False

    if in_entry and current_entry:
        all_entries.append('\n'.join(current_entry))

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(all_entries))


class MarkdownParser:
    """Markdown文件解析器"""

    ENTRY_PATTERN = r'(?:^|\n)-?\s*##### \d+\. \[[^\]]+\].*?(?=(?:\n-?\s*##### \d+\. \[|$))'
    NAME_PATTERN = r'##### \d+\. \[([^\]]+)\]'
    ID_PATTERN = r'(PID|COID|BDID|CUID):\s*([A-Z0-9]+)\s+CU formula:\s*([^\s\[]+)'
    IMG_PATTERN = r'!\[image\]\(data:image/png;base64,(.*?)\)'

    def __init__(self, md_file_path: str, property_name: str):
        self.md_file_path = Path(md_file_path)
        self.property_name = property_name
        self.content = self._read_file()
        self.TABLE_PATTERN = rf'{property_name}.*?\|\s*([^\|]+)\s*\|\s*([^\|]+)\s*\|\s*([^\|]+)\s*\|'

    def _read_file(self) -> str:
        """读取文件内容"""
        return self.md_file_path.read_text(encoding='utf-8')

    def parse_entries(self) -> List[Dict[str, str]]:
        """解析所有条目"""
        entries = re.findall(self.ENTRY_PATTERN, self.content, re.DOTALL)
        return [self._parse_single_entry(entry) for entry in entries]

    def _parse_single_entry(self, entry: str) -> Dict[str, str]:
        """解析单个条目"""
        name = self._extract_name(entry)
        id_type, id_value, cu_formula = self._extract_id_and_formula(entry)
        img_base64 = self._extract_image(entry)
        median, mode, variance = self._extract_table_data(entry)

        result = {
            'PID': '',
            'COID': '',
            'BDID': '',
            'CUID': '',
            'IUPAC_NAME': name,
            'CU_formula': cu_formula,
            'img': img_base64,
            f'{self.property_name}_Median': self._clean_value(median),
            f'{self.property_name}_Mode': self._clean_value(mode),
            f'{self.property_name}_Variance': self._clean_value(variance)
        }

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
            return " // ".join(match.strip() for match in matches)
        return ""

    def _extract_table_data(self, entry: str) -> Tuple[str, str, str]:
        """提取表格数据"""
        lines = entry.split('\n')
        property_name_with_spaces = self.property_name.replace('_', ' ')

        for line in lines:
            line = line.strip()
            if ('|' in line and not line.startswith('| ---') and
                (self.property_name in line or property_name_with_spaces in line)):
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 5:
                    median = parts[2] if len(parts) > 2 else ""
                    mode = parts[3] if len(parts) > 3 else ""
                    variance = parts[4] if len(parts) > 4 else ""
                    if median or mode or variance:
                        return median, mode, variance

        match = re.search(self.TABLE_PATTERN, entry, re.DOTALL)
        if not match:
            table_pattern_with_spaces = rf'{property_name_with_spaces}.*?\|\s*([^\|]+)\s*\|\s*([^\|]+)\s*\|\s*([^\|]+)\s*\|'
            match = re.search(table_pattern_with_spaces, entry, re.DOTALL)

        if match:
            median = match.group(1).strip()
            mode = match.group(2).strip()
            variance = match.group(3).strip()
            if median or mode or variance:
                return median, mode, variance

        return "", "", ""

    def _clean_value(self, value: str) -> str:
        """清理数据值"""
        value = value.strip()
        return "" if value.lower() in ['-', 'none'] else value


class DataExporter:
    """数据导出器"""

    def __init__(self, output_dir: str, property_name: str):
        self.output_dir = Path(output_dir)
        self.property_name = property_name
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.FIELDNAMES = [
            'PID',
            'COID',
            'BDID',
            'CUID',
            'IUPAC_NAME',
            'CU_formula',
            'img',
            f'{property_name}_Median',
            f'{property_name}_Mode',
            f'{property_name}_Variance'
        ]

    def export_csv(self, data_list: List[Dict[str, str]], base_filename: str) -> str:
        """导出为CSV文件"""
        csv_file = self.output_dir / f"{base_filename}.csv"

        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(data_list)

        return str(csv_file)


def extract_data() -> None:
    """
    从markdown文件中提取结构化数据并导出到CSV
    """
    property_name = _get_property_name()
    input_file = f"data/raw/{property_name}.md"
    output_dir = "data/processed/"

    try:
        parser = MarkdownParser(input_file, property_name)
        data_list = parser.parse_entries()

        exporter = DataExporter(output_dir, property_name)
        csv_file = exporter.export_csv(data_list, property_name)

        print(f"处理完成! 从 {input_file} 中提取了 {len(data_list)} 条记录")
        print(f"数据已保存到: {csv_file}")

    except FileNotFoundError:
        print(f"错误: 文件 {input_file} 不存在")
        sys.exit(1)


if __name__ == '__main__':
    if sys.argv[1] == 'get_pos':
        get_pos()
    elif sys.argv[1] == 'a2roll' and len(sys.argv) == 3:
        a2roll(sys.argv[2])
    elif sys.argv[1] == 'extract' and len(sys.argv) == 2:
        extract_data()
    else:
        print("错误: 无效的命令或参数")
        print("用法:")
        print("  python src/utils.py get_pos")
        print("  python src/utils.py a2roll <input_file>")
        print("  python src/utils.py extract")
        print("注意: a2roll 和 extract 命令需要设置环境变量 'property'")
        sys.exit(1)