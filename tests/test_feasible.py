# Feasibility study code snippets

import base64, csv
import subprocess, time
from io import BytesIO
import numpy as np
from PIL import Image

# To handle the extraction and separate storage of multiple Base64 images within a single item
# "//" dual img transformer confirm
def decode_b64_images(csv_path, row_idx=1292, col_idx=7, delimiter=' // '):
    # decode_b64_images('data/processed/1.csv')

    with open(csv_path) as f:
        b64_str = list(csv.reader(f))[row_idx-1][col_idx-1]
    [open(f'output_{i}.png','wb').write(base64.b64decode(p.strip())) for i,p in enumerate(b64_str.split(delimiter),1)]

# Automate pasting Base64 strings into Typora in Windows
def mdcopy(typora_path):
    '''
    mdcopy(r"D:/Program Files/Dev/Typora/Typora.exe")
    '''

    import pyautogui

    subprocess.Popen(typora_path)
    time.sleep(2)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.5)
    pyautogui.press('enter', presses=2, interval=0.1)

# Convert Base64 encoded images to SMILES strings
def img2smiles(b64_str, delimiter=' // '):
    """
    img2smiles('data/processed/1.csv')
    """
    from DECIMER import predict_SMILES

    if not b64_str or not b64_str.strip():
        return ''

    smiles_list = [
        predict_SMILES(
            np.array(
                Image.open(
                    BytesIO(
                        base64.b64decode(b64_img.strip())
                    )
                )
            )
        )
        for b64_img in b64_str.split(delimiter)
        if b64_img.strip()
    ]

    return smiles_list[0] if len(smiles_list) == 1 else smiles_list


def batch_process(input_dir='data/red/processed', img_col=7):
    """
    批量处理目录下的所有CSV文件

    参数:
        input_dir: 输入目录路径
        img_col: 图片列索引（从1开始）
    """
    from pathlib import Path
    import csv

    for csv_file in Path(input_dir).glob("*.csv"):
        print(f"处理: {csv_file.name}")

        # 读取所有行
        with open(csv_file, 'r', encoding='utf-8') as f:
            rows = list(csv.reader(f))

        # 在表头末尾添加'smiles'列
        rows[0].append('smiles')

        # 处理数据行
        processed = 0
        for row in rows[1:]:
            # 确保行有足够的列
            while len(row) < img_col:
                row.append('')

            b64_str = row[img_col - 1]
            smiles = img2smiles(b64_str) if b64_str else ''
            row.append(str(smiles) if smiles else '')

            if smiles:
                processed += 1

        # 写回文件
        with open(csv_file, 'w', encoding='utf-8', newline='') as f:
            csv.writer(f).writerows(rows)

        print(f"  完成: {len(rows)-1}行, 转换{processed}行")


if __name__ == '__main__':
    batch_process('tests/tmp')