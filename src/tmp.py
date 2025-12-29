import base64, csv
import subprocess, time
import pyautogui

# "//" dual img transformer confirm
def decode_b64_images(csv_path, row_idx=1292, col_idx=7, delimiter=' // '):
    # decode_b64_images('data/processed/1.csv')

    with open(csv_path) as f:
        b64_str = list(csv.reader(f))[row_idx-1][col_idx-1]
    [open(f'output_{i}.png','wb').write(base64.b64decode(p.strip())) for i,p in enumerate(b64_str.split(delimiter),1)]


def mdcopy(typora_path):
    #typora_path = r"D:/Program Files/Dev/Typora/Typora.exe"
    # mdcopy(typora_path)

    subprocess.Popen(typora_path)
    time.sleep(2)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.5)
    pyautogui.press('enter', presses=2, interval=0.1)


if __name__ == '__main__':
    mdcopy(r"D:/Program Files/Dev/Typora/Typora.exe")