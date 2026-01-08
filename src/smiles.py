import pyautogui
import numpy as np
import threading
import time
import random
import keyboard  # 用于ESC键检测
import sys
import csv

# ---------- 1. 模板与配置 (Template and Configuration) ----------
BROWSER_ICON = (1060, 1060)             # 浏览器图标
PRE_PAGE = (15, 60)                     # 上一页按钮位置
PAGE_CLICK = (1800, 700)                # 页面点击位置
TYPORA_TITLE = (1120, 1050)             # Typora标题栏

# 状态监测的屏幕坐标区域 (左上角 x0, y0, 右下角 x1, y1)
# 监测(20,200,30,210)区域的像素变化来判断网页状态
x0, y0, x1, y1 = (20, 200, 30, 210)

# 下一页按钮模板图片路径
NEXT_BUTTON_IMAGE = "src/resources/next_button.png"

# 像素验证码检测器
class PixelCaptchaDetector:
    def __init__(self, region=(140, 400, 150, 410)):
        self.x1, self.y1, self.x2, self.y2 = region
        # 硬编码像素值 (BGR): 正常(255,255,255), 加载(221,221,221), 验证码(98,98,98)
        self.ref_colors = [np.array([255.,255.,255.]), np.array([221.,221.,221.]), np.array([98.,98.,98.])]

    def detect(self, img):
        avg_color = np.mean(img, axis=(0, 1))
        
        if np.allclose(avg_color, self.ref_colors[1], atol=10): return 1
        if np.allclose(avg_color, self.ref_colors[2], atol=10): return 2
        return 0

# 初始化检测器
CAPTCHA_DETECTOR = PixelCaptchaDetector()

# ---------- 2. 事件控制 (Event Control) ----------

# CAPTCHA_FOUND: 用于线程间通信的 Event 标志
# 监测线程发现验证码时会 set()，主线程继续前会 clear()
CAPTCHA_FOUND = threading.Event()

# ESC_PRESSED: 用于ESC键退出检测
ESC_PRESSED = threading.Event()

# ---------- 3. 核心修复：Hook 机制 (Monkey Patch) ----------
# 通过替换库的内置函数，在所有 PyAutoGUI 和 time.sleep 调用前，插入验证码检查逻辑。

# 保存原始函数引用，用于 Hooked 函数内部调用
_original_click = pyautogui.click
_original_moveTo = pyautogui.moveTo
_original_sleep = time.sleep
_original_mousedown = pyautogui.mouseDown
_original_mouseup = pyautogui.mouseUp

def check_pause_status():
    """检查暂停标志，如果设置则等待"""
    while CAPTCHA_FOUND.is_set():
        _original_sleep(0.1)

# 定义新的"带检查功能"的 Hooked 函数
def hooked_click(*args, **kwargs):
    check_pause_status() # 检查并暂停
    return _original_click(*args, **kwargs)

def hooked_moveTo(*args, **kwargs):
    check_pause_status() # 检查并暂停
    return _original_moveTo(*args, **kwargs)

def hooked_sleep(*args, **kwargs):
    check_pause_status() # 检查验证码暂停
    # 检查ESC键是否被按下
    if ESC_PRESSED.is_set():
        print("\n[睡眠中断] ESC键被按下，立即终止程序")
        raise SystemExit(0)
    return _original_sleep(*args, **kwargs)

def hooked_mouseDown(*args, **kwargs):
    check_pause_status() # 检查并暂停
    return _original_mousedown(*args, **kwargs)

def hooked_mouseUp(*args, **kwargs):
    check_pause_status() # 检查并暂停
    return _original_mouseup(*args, **kwargs)

# --- 关键步骤：替换掉库原本的函数 (Monkey Patching) ---
# 将原始的库函数替换为我们自定义的 hooked 函数
pyautogui.click = hooked_click
pyautogui.moveTo = hooked_moveTo
time.sleep = hooked_sleep
pyautogui.mouseDown = hooked_mouseDown
pyautogui.mouseUp = hooked_mouseUp

# ---------- 4. 纯检测线程 (Monitoring Thread) ----------
def monitor_captcha():
    """
    在后台持续监测屏幕特定区域，判断验证码是否出现。
    如果出现，设置 CAPTCHA_FOUND 标志位。
    """
    print("[状态监测] 已启动")
    # 计算截图区域的宽度和高度
    region_width = x1 - x0
    region_height = y1 - y0

    while True:
        # 持续监测
        img = np.array(pyautogui.screenshot(region=(x0, y0, region_width, region_height)))
        state = CAPTCHA_DETECTOR.detect(img)  # 0=正常, 1=加载, 2=验证码

        if state != 0:  # 非正常状态
            CAPTCHA_FOUND.set()
        else:  # 正常状态
            CAPTCHA_FOUND.clear()

        _original_sleep(0.5)

# ---------- 5. ESC键检测线程 ----------
def monitor_esc_key():
    """
    在后台持续监测ESC键是否被按下。
    如果按下，设置 ESC_PRESSED 标志位。
    """
    print("[ESC监测线程] 已启动，按ESC键可终止程序...")
    while True:
        if keyboard.is_pressed('esc'):
            ESC_PRESSED.set()
            print("\n[ESC监测线程] ESC键被按下，程序将终止...")
            break
        _original_sleep(0.1)

# 启动守护线程 (Daemon Thread)
# 守护线程会在主程序退出时自动终止
threading.Thread(target=monitor_captcha, daemon=True).start()
threading.Thread(target=monitor_esc_key, daemon=True).start()

# ---------------- 6. 下一页按钮识别函数 ----------------
def find_next_button():
    """
    使用图像识别查找下一页按钮
    找不到按钮时直接退出程序
    """
    location = pyautogui.locateCenterOnScreen(
        NEXT_BUTTON_IMAGE,
        confidence=0.8,
        grayscale=True
    )
    return location

# ---------------- 7. Ctrl + F 变色定位辅助函数 ----------------
def find_match(search_region, target_color):
    """
    在截图中查找第一个匹配目标颜色的像素位置。

    参数:
        screenshot: PIL Image对象
        search_region: (left, top, width, height)查找区域
        target_color: (R, G, B)目标颜色

    返回:
        (x, y)匹配像素的屏幕坐标，未找到则返回(None, None)
    """
    # 截取指定区域
    screenshot = pyautogui.screenshot(region=search_region)
    
    img_array = np.array(screenshot)
    target_array = np.array(target_color)

    # 获取第一个匹配的像素坐标
    match_indices = np.where(np.all(img_array == target_array, axis=-1))

    if match_indices[0].size > 0:
        # 第一个匹配的像素（y, x）坐标
        y, x = match_indices[0][0], match_indices[1][0]
        return search_region[0] + x, search_region[1] + y

    return None, None


# ---------------- 8. 查找 Ctrl + F 函数 ----------------
def find(content='polyethene'):
    # 查找并点击"polyethene"
    pyautogui.hotkey('ctrl', 'f')
    time.sleep(random.uniform(0.5, 1))
    pyautogui.write(content)
    time.sleep(random.uniform(0.5, 1))
    pyautogui.press('enter')
    time.sleep(random.uniform(1, 2))

    # 在屏幕指定区域查找颜色rgba(37, 150, 190)的像素
    # 定义查找区域 (左上角x坐标, 左上角y坐标, 区域的宽度, 区域的高度)
    search_region = (250, 300, 1450, 1000)
    target_color = (255, 150, 50)

    # 使用外部函数查找第一个匹配的像素
    found_x, found_y = find_match(search_region, target_color)
    return found_x, found_y

# ---------------- 9. smiles 爬取功能 ----------------
def smiles(compound_name='polyethene'):
    # 点击页面非链接位置，确保焦点在页面内容上
    pyautogui.moveTo(PAGE_CLICK[0], PAGE_CLICK[1], duration=0.5)
    pyautogui.click()
    time.sleep(random.uniform(0.5, 1))

    # 查找并点击指定的化合物名称
    found_x, found_y = find(content=compound_name)
    pyautogui.moveTo(found_x, found_y, duration=random.uniform(0.5, 1.0))
    pyautogui.click()
    time.sleep(random.uniform(0.5, 1))

    # 查找并点击"smiles"
    found_x, found_y = find(content='smiles')
    pyautogui.moveTo(found_x, found_y, duration=random.uniform(0.5, 1.0))
    pyautogui.mouseDown(button='left')
    pyautogui.moveTo(found_x + 1400, found_y, duration=random.uniform(0.5, 1.0))
    pyautogui.mouseUp(button='left')

    pyautogui.hotkey('ctrl', 'c')


# ---------------- 7. 主流程 (Main Automation Logic) ----------------
def do_pages(total_pages=100):
    """
    主自动化逻辑。
    内部所有的 pyautogui.click/moveTo/sleep 等调用现在都会自动检查验证码状态。

    参数:
        total_pages: 要处理的页面总数，默认为30页
    """
    # 在主流程开始前进行一次状态检查
    check_pause_status()

    # 检查ESC键是否已被按下
    if ESC_PRESSED.is_set():
        print("程序被ESC键终止")
        return

    # 点击浏览器图标进入浏览器(共5个程序图标)
    pyautogui.moveTo(BROWSER_ICON[0], BROWSER_ICON[1], duration=0.5)
    time.sleep(1)
    pyautogui.click()

    # 开始循环处理页面
    for page_num in range(total_pages):
        # 检查ESC键是否已被按下
        if ESC_PRESSED.is_set():
            print(f"程序被ESC键终止，已处理 {page_num} 页")
            return

        print(f"--- 开始处理第 {page_num + 1} 页 ---")

        # 等待页面完全加载
        time.sleep(random.uniform(2, 4))

        # 读取index.csv，处理当前页的50个化合物
        with open('src/resources/index.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            compounds = [row[1] for row in reader if len(row) >= 2]

        start = page_num * 50
        end = min(start + 50, len(compounds))

        for i in range(start, end):
            pyautogui.moveTo(PAGE_CLICK[0], PAGE_CLICK[1], duration=random.uniform(0.5, 1.0))
            time.sleep(random.uniform(0.5, 1))
            pyautogui.click()

            smiles(compounds[i])
            time.sleep(random.uniform(0.5, 1))

            # 复制到Typora
            pyautogui.moveTo(TYPORA_TITLE[0], TYPORA_TITLE[1], duration=0.5)
            pyautogui.click()
            time.sleep(random.uniform(0.5, 1))
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(random.uniform(1, 2))
            pyautogui.press('enter', presses=2, interval=0.5)
            time.sleep(random.uniform(1, 2))

            # 返回浏览器
            pyautogui.moveTo(BROWSER_ICON[0], BROWSER_ICON[1], duration=0.5)
            pyautogui.click()
            time.sleep(random.uniform(0.5, 1))
            pyautogui.moveTo(PRE_PAGE[0], PRE_PAGE[1], duration=0.5)
            pyautogui.click()
            time.sleep(random.uniform(0.5, 1))

        print(f"第 {page_num + 1} 页数据已复制完成")

        # 如果不是最后一页，点击下一页
        if page_num < total_pages - 1:

            # 1. 点击页面非链接位置，避免因为"Ctrl+A"蓝屏而无法识别图片
            pyautogui.moveTo(PAGE_CLICK[0], PAGE_CLICK[1], duration=random.uniform(0.5, 1.0))
            time.sleep(random.uniform(0.5, 1))
            pyautogui.click()
            
            # 使用图像识别查找并点击下一页按钮
            location = find_next_button()
            if location:
                pyautogui.moveTo(location.x, location.y, duration=random.uniform(0.5, 1.0))
                pyautogui.click()
            else:
                print("❌ 找不到下一页按钮，程序退出")
                sys.exit(1)

            print(f"→ 第 {page_num + 2} 页")
        else:
            print("所有页面处理完成！")

    print(f"程序完成，共处理了 {total_pages} 页数据")

# ---------- 9. 程序入口 (Main Execution Block) ----------
if __name__ == "__main__":
    # 留出时间给用户切换到目标窗口
    print("程序将在3秒后启动...")
    print("按ESC键可随时终止程序")
    _original_sleep(3)

    # 每次大流程开始前进行状态检查
    check_pause_status()

    # 检查ESC键是否已被按下
    if ESC_PRESSED.is_set():
        print("程序被ESC键终止")
    else:
        # 执行主流程，可以传入自定义的页面数量
        # 例如：do_pages(50) 处理50页
        do_pages()  # 默认处理30页