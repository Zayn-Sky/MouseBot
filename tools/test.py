import pyautogui
import time

while True:
    x, y = pyautogui.position()  # 获取当前鼠标坐标
    print(f"鼠标当前位置: ({x}, {y})")
    time.sleep(1)  # 每秒更新一次坐标
