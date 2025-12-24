import pyautogui 
import numpy as np
from PIL import Image
import threading
import time
import random
import sys

# ---------- 1. 模板与配置 (Template and Configuration) ----------

# 验证码模板的屏幕坐标区域 (左上角 x0, y0, 右下角 x1, y1)
# 假设验证码出现在这个区域
x0, y0, x1, y1 = 535, 340, 760, 380

# 加载并裁剪验证码模板图片
# 请确保 captcha.png 存在于同一目录下
try:
    # TPL: Template for CAPTCHA (验证码模板)
    # 用于像素级比对，判断验证码是否出现
    TPL = np.array(Image.open('captcha.png'))[y0:y1, x0:x1]
except FileNotFoundError:
    print("错误: 找不到 captcha.png，请确保文件在当前目录。")
    # 找不到文件时，创建一个零矩阵防止程序崩溃
    TPL = np.zeros((10, 10)) 

# 加载并裁剪 "下一页" 按钮的模板
# tpl_next: Template for 'Next Page' button (下一页按钮模板)
tpl_next = np.array(Image.open('next_page.png'))[85:85+134, 20:20+119]

# 加载并裁剪 "点击后有变化" 的原始图像区域
# ori_img: Original image (点击前的目标区域图像模板)
# 区域: (189,195) 到 (441,229)
ori_img = np.array(Image.open('click.png'))[195:229,189:441]

# 加载并裁剪 "属性/Property" 区域的图像模板
# property_img: Template for 'Property' area (属性区域图像模板)
# 区域: (191,194) 到 (326,219)
property_img = np.array(Image.open('property.png'))[194:219,191:326]

# ---------- 2. 事件控制 (Event Control) ----------

# CAPTCHA_FOUND: 用于线程间通信的 Event 标志
# 监测线程发现验证码时会 set()，主线程继续前会 clear()
CAPTCHA_FOUND = threading.Event()   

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

# 定义新的“带检查功能”的 Hooked 函数
def hooked_click(*args, **kwargs):
    check_pause_status() # 检查并暂停
    return _original_click(*args, **kwargs)

def hooked_moveTo(*args, **kwargs):
    check_pause_status() # 检查并暂停
    return _original_moveTo(*args, **kwargs)

def hooked_sleep(*args, **kwargs):
    check_pause_status() # 检查并暂停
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
    print("[监测线程] 已启动，正在后台监视区域...")
    # 计算截图区域的宽度和高度
    region_width = x1 - x0
    region_height = y1 - y0
    
    while True:
        try:
            # 只有当主线程未暂停时才检测，避免重复触发暂停逻辑
            if not CAPTCHA_FOUND.is_set():
                # 截取预设的验证码区域
                img = np.array(pyautogui.screenshot(region=(x0, y0, region_width, region_height)))
                
                # 像素级比对截图和模板是否一致
                if np.array_equal(img, TPL):
                    # 发现验证码，设置标志位，主线程将因此暂停
                    CAPTCHA_FOUND.set()
            
            # 稍微休眠，减少CPU占用，使用原始 sleep 避免被 Hook 影响
            _original_sleep(0.5) 
        except Exception as e:
            print(f"监测线程出错: {e}")
            _original_sleep(1)

# 启动守护线程 (Daemon Thread)
# 守护线程会在主程序退出时自动终止
threading.Thread(target=monitor_captcha, daemon=True).start()


# ---------------- 5. 主流程 (Main Automation Logic) ----------------
def do_pages():
    """
    主自动化逻辑。
    内部所有的 pyautogui.click/moveTo/sleep 等调用现在都会自动检查验证码状态。
    """
    # 在主流程开始前进行一次状态检查
    check_pause_status()
    

    # 关闭 Anaconda 窗口
    pyautogui.moveTo(1345, 294, duration=0.5)
    time.sleep(1)
    pyautogui.click()

    # 点击浏览器图标
    pyautogui.moveTo(123, 1049, duration=0.5)
    time.sleep(1)
    pyautogui.click()

    # 进入浏览器第一页页面
    pyautogui.moveTo(126, 960, duration=0.2)
    time.sleep(1)
    pyautogui.click()

    # 进入 polyinfo 数据库页面
    pyautogui.moveTo(68, 14, duration=0.4)
    time.sleep(1)
    pyautogui.click()

    # 开始循环处理页面，共 607 个页面
    for page_num in range(607):
        print(f"--- 开始处理第 {page_num + 1} 页 ---")
        x, y = 730, 106
        end_flag=False # 用于标记是否到达最后一页且已点击 '下一页'

        # 一个页面分为 5 次批次处理 (每个批次处理 10 或 11 个材料)
        for p in range(5):
            i=0
            # 每次批次开始时，重置鼠标点击位置的 y 坐标 (x 坐标不变)
            x, y = 730, 106

            # 重置页面滚动条到最上方
            pyautogui.moveTo(1908, 82, duration=random.uniform(0.5,1.5))
            pyautogui.mouseDown(button='left')
            time.sleep(random.uniform(2,3.5))
            pyautogui.mouseUp(button='left')
            
            # 滚动到当前批次的起始位置 (通过向下拖动滚动条实现)
            pyautogui.moveTo(1908, 140, duration=0.8) # 移动到滚动条起点
            pyautogui.mouseDown(button='left')
            # 目标位置根据批次 p 调整
            pyautogui.moveTo(1908, 140+170*p, duration=random.uniform(1,2.5))
            time.sleep(random.uniform(1,1.5))
            pyautogui.mouseUp(button='left')
            
            
            # 确定当前批次要处理的材料数量
            num=11 if p==4 else 10 # 最后一个批次多处理一个，容错
            
            # 循环处理当前批次的材料
            for _ in range(num):
                # 每次处理一个材料前，重新定位到该材料所在位置
                
                # 1. 滚动条归位到最上部 (防止定位偏差)
                pyautogui.moveTo(1908, 82, duration=random.uniform(0.5,1.5))
                pyautogui.mouseDown(button='left')
                time.sleep(random.uniform(2,3.5))
                pyautogui.mouseUp(button='left')
                
                # 2. 滚动到批次起始位置
                pyautogui.moveTo(1908, 140, duration=0.8)
                pyautogui.mouseDown(button='left')
                pyautogui.moveTo(1908, 140+170*p, duration=random.uniform(1,2.5))
                time.sleep(random.uniform(1,1.5))
                pyautogui.mouseUp(button='left')
            
                # 3. 通过点击向下滚动按钮，将当前材料滚动到可见区域
                pyautogui.moveTo(1908, 1017, duration=random.uniform(0.5,1.0))
                for _ in range(8): # 第一次点击 8 次
                    pyautogui.click()
                    time.sleep(random.uniform(0.3,0.6))
                
                # 4. 如果不是第一个材料 (i > 0)，需要额外向下滚动定位
                if i>0:
                    for _ in range(8*i):
                        pyautogui.click()
                        time.sleep(random.uniform(0.3,0.6))

                # 5. 鼠标移动到当前材料链接位置
                pyautogui.moveTo(x, y, duration=0.8)
                
                
                # 6. 尝试点击并验证是否成功进入材料详情页
                while True:
                    pyautogui.click()
                    time.sleep(0.5)
                    # 截图目标区域 (判断点击是否成功)
                    img_new = np.array(pyautogui .screenshot(region=(189, 195, 441-189, 229-195)))
                    # 截图 Property 区域 (容错机制：判断是否是因页面加载慢而未点击成功)
                    property_new = np.array(pyautogui .screenshot(region=(191, 194, 326-191, 219-194)))
                    
                    if np.array_equal(property_new, property_img):
                        # 如果点击后页面仍显示 'Property' 区域模板，说明没有跳转，可能是点击失败或页面加载问题
                        
                        # 返回上一层页面
                        pyautogui.moveTo(17,50, duration=random.uniform(0.5,1.0))
                        pyautogui.click()

                        # 重新等待页面加载时间，并重新定位到当前材料位置 (重复之前的定位操作)
                        time.sleep(random.uniform(7.5,9))
                        pyautogui.moveTo(1908, 82, duration=random.uniform(0.5,1.5))
                        pyautogui.mouseDown(button='left')
                        time.sleep(random.uniform(2,3.5))
                        pyautogui.mouseUp(button='left')
                        pyautogui.moveTo(1908, 140, duration=0.8)
                        pyautogui.mouseDown(button='left')
                        pyautogui.moveTo(1908, 140+170*p, duration=random.uniform(1,2.5))
                        time.sleep(random.uniform(1,1.5))
                        pyautogui.mouseUp(button='left')
                    
                        pyautogui.moveTo(1908, 1017, duration=random.uniform(0.5,1.0))
                        for _ in range(8):
                            pyautogui.click()
                            time.sleep(random.uniform(0.3,0.6))

                        if i>0:
                            for _ in range(8*i):
                                pyautogui.click()
                                time.sleep(random.uniform(0.3,0.6))

                        pyautogui.moveTo(x, y, duration=0.8)
                    
                    # 检查是否到达本页的最后一个链接，并判断是否检测到 "下一页" 按钮
                    if p==4 and i>=9: # 最后一个批次的倒数第二个材料开始检查
                        time.sleep(2)
                        # 截取下一页按钮区域
                        roi_next = np.array(pyautogui .screenshot(region=(20, 85, 119, 134)))
                        if np.array_equal(roi_next, tpl_next):
                            end_flag=True # 设置结束标志
                            print('[Info] 已检测到“下一页”图标，继续后续逻辑...') 
                            break  
                    

                    # 如果点击后截图区域没有发生变化，则向下移动 y 坐标继续尝试点击 (可能第一个链接有问题)
                    if not np.array_equal(img_new, ori_img):
                        y += 10
                        pyautogui.moveTo(x, y, duration=0.3)   
                    else:
                        # 区域发生变化，说明成功点击并进入了详情页
                        break
                        
                # 检查结束标志，跳出内层循环
                if end_flag:
                    # 关闭当前页面的标签 (x掉当前页)
                    pyautogui.moveTo(508, 14, duration=0.5)
                    pyautogui.click()

                    # 返回到列表页的标签
                    pyautogui.moveTo(81, 10, duration=0.4)
                    pyautogui.click()
                    time.sleep(1)

                    print("当前页面数据已处理完，准备进入下一页")
                    break
                
                time.sleep(random.uniform(2,4))  # 等待详情页加载
                
                # --- 复制内容 ---
                start = (192, 202)
                end   = (1595, 1030)
                
                # 1. 移动到起始位置
                pyautogui.moveTo(start, duration=random.uniform(0.5,1.0))
                # 2. 按下左键（开始选中）
                pyautogui.mouseDown(button='left')
                # 3. 拖动到结束位置
                pyautogui.moveTo(end, duration=1.0)
                # 4. 保持按住 2-3 秒
                time.sleep(random.uniform(2,3))
                # 5. 松开左键（选中完成）
                pyautogui.mouseUp(button='left')
                # 6. 复制文本
                pyautogui.hotkey('ctrl', 'c')

                
                markdown=True
                if markdown:
                    # --- 粘贴到 Markdown 编辑器 ---
                    
                    # 1. 打开 Markdown 窗口 (假设在任务栏)
                    pyautogui.moveTo(514, 1055, duration=0.5)
                    pyautogui.click()
                    
                    # 2. 定位到编辑器内容区域 (假设是底部)
                    pyautogui.moveTo(1146,999, duration=0.5)
                    pyautogui.click()
                    
                    # 3. 粘贴内容
                    pyautogui.hotkey('ctrl', 'v')

                    time.sleep(1.2) # 等待粘贴
                    time.sleep(0.2)
                    
                    # 4. 粘贴后插入分隔符 (按 Enter 四次)
                    pyautogui.press('enter', presses=4, interval=0.2)
                
                    # 5. 最小化 Markdown 窗口
                    pyautogui.moveTo(1803, 11, duration=0.5)
                    pyautogui.click()
                
                # --- 返回列表页 ---
                pyautogui.moveTo(17,50, duration=random.uniform(0.5,1.0))
                pyautogui.click()
                time.sleep(random.uniform(7.5,9))  # 等待页面加载

                i+=1 # 统计当前批次已处理材料数量
                
            if end_flag:
                # 内部循环结束，跳转到下一页逻辑
                break

        # --- 翻页逻辑 ---
        
        # 1. 滚动到页面底部
        pyautogui.moveTo(1910, 1019, duration=0.8)
        pyautogui.mouseDown(button='left')
        time.sleep(random.uniform(2,3.5))
        pyautogui.mouseUp(button='left')

        time.sleep(random.uniform(0.5,1))
        
        # 2. 点击 "下一页" 按钮
        pyautogui.moveTo(1680,772, duration=random.uniform(0.5,1.0))
        pyautogui.click()
        time.sleep(random.uniform(5.5,8))  # 等待页面加载

        # 3. 再次滚动到页面底部 (确保加载完整)
        pyautogui.moveTo(1910, 1019, duration=0.8)
        pyautogui.mouseDown(button='left')
        time.sleep(random.uniform(2,3.5))
        pyautogui.mouseUp(button='left')

        # 4. 滚动到页面最上面 (为下一个页面周期做准备)
        pyautogui.moveTo(1908, 978, duration=random.uniform(0.5,1.0))
        pyautogui.mouseDown(button='left')
        pyautogui.moveTo(1908, 117, duration=random.uniform(0.5,1.0))
        pyautogui.mouseUp(button='left')


# ---------- 6. 程序入口 (Main Execution Block) ----------
if __name__ == "__main__":
    # 留出时间给用户切换到目标窗口
    print("程序将在3秒后启动...")
    _original_sleep(3)
    
    # 每次大流程开始前进行状态检查
    check_pause_status()
    # 执行主流程
    do_pages()