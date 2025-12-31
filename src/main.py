import pyautogui
import numpy as np
from PIL import Image
import cv2
import threading
import time
import random
import keyboard  # 用于ESC键检测
import sys

# ---------- 1. 模板与配置 (Template and Configuration) ----------

ANACONDA_CLOSE = (1764, 10)             # 关闭Anaconda窗口
BROWSER_ICON = (1060, 1060)             # 浏览器图标
POLYINFO_ADDRESS = (110, 14)            # polyinfo地址栏
PAGE_CLICK = (1800, 700)                # 页面点击位置
TYPORA_TITLE = (1120, 1050)             # Typora标题栏

# 验证码的屏幕坐标区域 (左上角 x0, y0, 右下角 x1, y1)
x0, y0, x1, y1 = (530, 340, 1390, 768) 
# 加载并裁剪验证码模板图片
TPL_IMAGE = np.array(Image.open('src/resources/captcha.png'))[y0:y1, x0:x1]

# 下一页按钮模板图片路径
NEXT_BUTTON_IMAGE = "src/resources/next_button.png"

# SIFT验证码检测器
class SIFTCaptchaDetector:
    def __init__(self, template_image, min_matches=10, match_ratio=0.75):
        self.min_matches = min_matches
        self.match_ratio = match_ratio
        self.sift = cv2.SIFT_create()
        template_gray = self._to_gray(template_image)
        self.template_kp, self.template_des = self.sift.detectAndCompute(template_gray, None)

    def _to_gray(self, image):
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_RGBA2GRAY if image.shape[2] == 4 else cv2.COLOR_RGB2GRAY)
        return image

    def detect(self, test_image):
        if self.template_kp is None or self.template_des is None:
            return False

        test_gray = self._to_gray(test_image)
        test_kp, test_des = self.sift.detectAndCompute(test_gray, None)
        if test_des is None or self.template_des is None:
            return False

        flann = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=50))
        matches = flann.knnMatch(self.template_des, test_des, k=2)
        good_matches = [m for m, n in matches if m.distance < self.match_ratio * n.distance]
        return len(good_matches) >= self.min_matches

# 初始化SIFT检测器
CAPTCHA_DETECTOR = SIFTCaptchaDetector(TPL_IMAGE, min_matches=10, match_ratio=0.75)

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
    """
    检查 CAPTCHA_FOUND 标志位，如果被设置，则阻塞主线程。
    该函数在所有 PyAutoGUI 动作和 time.sleep 执行前运行。
    """
    if CAPTCHA_FOUND.is_set():
        print('\n' + '!'*40)
        print('[主线程] 监测线程发现了验证码！程序已挂起。')
        print('请去浏览器手动处理验证码。')
        print('处理完毕后，请在控制台按【回车键 (Enter)】继续...')
        print('!'*40 + '\n')

        # input() 会阻塞主线程，直到用户按回车
        input(">>> 等待回车中...")

        print('[主线程] 收到指令，程序继续运行...')
        # 清除标志位，允许监测线程继续监测
        CAPTCHA_FOUND.clear()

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
    print("[验证码监测线程] 已启动，正在后台监视区域...")
    # 计算截图区域的宽度和高度
    region_width = x1 - x0
    region_height = y1 - y0

    while True:
        # 只有当主线程未暂停时才检测，避免重复触发暂停逻辑
        if not CAPTCHA_FOUND.is_set():
            # 截取预设的验证码区域
            img = np.array(pyautogui.screenshot(region=(x0, y0, region_width, region_height)))

            # 使用SIFT特征匹配检测验证码
            if CAPTCHA_DETECTOR.detect(img):
                # 发现验证码，设置标志位，主线程将因此暂停
                CAPTCHA_FOUND.set()

        # 稍微休眠，减少CPU占用，使用原始 sleep 避免被 Hook 影响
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

# ---------------- 7. 主流程 (Main Automation Logic) ----------------
def do_pages(total_pages=29):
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

    # 关闭 Anaconda 窗口
    pyautogui.moveTo(ANACONDA_CLOSE[0], ANACONDA_CLOSE[1], duration=0.5)
    time.sleep(1)
    pyautogui.click()

    # 点击浏览器图标进入浏览器(共5个程序图标)
    pyautogui.moveTo(BROWSER_ICON[0], BROWSER_ICON[1], duration=0.5)
    time.sleep(1)
    pyautogui.click()

    # 进入 polyinfo 数据库页面
    pyautogui.moveTo(POLYINFO_ADDRESS[0], POLYINFO_ADDRESS[1], duration=0.4)
    time.sleep(1)
    pyautogui.click()

    # 开始循环处理页面
    for page_num in range(total_pages):
        # 检查ESC键是否已被按下
        if ESC_PRESSED.is_set():
            print(f"程序被ESC键终止，已处理 {page_num} 页")
            return

        print(f"--- 开始处理第 {page_num + 1} 页 ---")


        # 等待页面完全加载（恢复固定等待时间）
        time.sleep(random.uniform(2, 4))
        print(f"[页面加载] 第 {page_num + 1} 页加载完成")

        # --- 使用 Ctrl+A 全选复制页面内容 ---
        # 1. 点击页面非链接位置，确保焦点在页面内容上
        pyautogui.moveTo(PAGE_CLICK[0], PAGE_CLICK[1], duration=random.uniform(0.5, 1.0))
        time.sleep(random.uniform(0.5, 1))
        pyautogui.click()

        # 2. 全选页面内容
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(random.uniform(0.5, 1))

        # 3. 复制选中的内容
        pyautogui.hotkey('ctrl', 'c')

        # 等待复制完成
        time.sleep(random.uniform(0.5, 1))

        # --- 粘贴到 Typora ---
        # 点击Typora窗口激活
        pyautogui.moveTo(TYPORA_TITLE[0], TYPORA_TITLE[1], duration=0.5)
        pyautogui.click()
        time.sleep(0.5)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(1.2)
        pyautogui.press('enter', presses=2, interval=0.1)
        # 点击浏览器窗口切换回
        pyautogui.moveTo(BROWSER_ICON[0], BROWSER_ICON[1], duration=0.5)
        pyautogui.click()
        time.sleep(0.5)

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

            # 等待新页面加载（恢复固定等待时间）
            time.sleep(random.uniform(16, 20))



            print(f"已跳转到第 {page_num + 2} 页")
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