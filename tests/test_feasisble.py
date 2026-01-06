# Feasibility study code snippets

import base64, csv
import subprocess, time

# To handle the extraction and separate storage of multiple Base64 images within a single item
# "//" dual img transformer confirm
def decode_b64_images(csv_path, row_idx=1292, col_idx=7, delimiter=' // '):
    # decode_b64_images('data/processed/1.csv')

    with open(csv_path) as f:
        b64_str = list(csv.reader(f))[row_idx-1][col_idx-1]
    [open(f'output_{i}.png','wb').write(base64.b64decode(p.strip())) for i,p in enumerate(b64_str.split(delimiter),1)]


def mdcopy(typora_path):
    #typora_path = r"D:/Program Files/Dev/Typora/Typora.exe"
    # mdcopy(typora_path)

    import pyautogui

    subprocess.Popen(typora_path)
    time.sleep(2)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.5)
    pyautogui.press('enter', presses=2, interval=0.1)


def img2smiles(csv_path, row_idx=1292, col_idx=7, delimiter=' // '):
    # img2smiles('data/processed/1.csv')
    # 从CSV读取Base64图片并转换为SMILES

    with open(csv_path) as f:
        b64_str = list(csv.reader(f))[row_idx-1][col_idx-1]

    from DECIMER import predict_SMILES
    import tempfile, os

    smiles_list = []
    for b64_img in b64_str.split(delimiter):
        img_data = base64.b64decode(b64_img.strip())

        # 使用临时文件
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(img_data)
            tmp_path = f.name

        smiles = predict_SMILES(tmp_path)
        smiles_list.append(smiles)
        os.unlink(tmp_path)

    return smiles_list if len(smiles_list) > 1 else smiles_list[0]


if __name__ == '__main__':
    mdcopy(r"D:/Program Files/Dev/Typora/Typora.exe")