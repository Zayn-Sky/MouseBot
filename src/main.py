import pyautogui 
import numpy as np
from PIL import Image
import threading
import time
import random

# 导入优化后的人类模拟鼠标操作模块
from human_mouse import human_mouse

# ---------- 1. 模板与配置 (Template and Configuration) ----------

# ------------------ 1.1 坐标配置 (Coordinate Configuration) ------------------
# 这些坐标需要根据您的屏幕分辨率和浏览器布局进行调整
# 使用 tools/test.py 可以查看当前鼠标坐标

# 应用程序相关坐标
COORDS = {
    'close_anaconda': (1764, 10),          # 关闭 Anaconda 窗口
    'browser_icon': (850, 1055),             # 点击浏览器图标
    'browser_first_page': (788, 981),        # 进入浏览器第一页页面
    'polyinfo_page': (111, 24),               # 进入 polyinfo 数据库页面
    'material_link': (744, 113),             # 材料链接位置
    'scrollbar_top': (1908, 89),             # 滚动条顶部位置
    'scrollbar_bottom': (1910, 1019),        # 滚动条底部位置
    'down_scroll_button': (1908, 1017),      # 向下滚动按钮
    'back_button': (17, 50),                 # 返回按钮
    'close_tab_button': (508, 14),           # 标签页关闭按钮
    'list_tab': (81, 10),                    # 列表页标签
    'copy_start': (192, 202),               # 复制起始位置
    'copy_end': (1595, 1030),                # 复制结束位置
    'markdown_window': (514, 1055),          # 打开 Markdown 窗口
    'markdown_content': (1146, 999),         # 编辑器内容区域
    'minimize_markdown': (1803, 11),         # 最小化 Markdown 窗口
    'next_page_button': (1680, 772),          # 点击 "下一页" 按钮
    'scroll_to_top_start': (1908, 978),      # 滚动到页面最上面的起始位置
    'scroll_to_top_end': (1908, 117),        # 滚动到页面最上面的结束位置
}

# 验证码模板的屏幕坐标区域 (左上角 x0, y0, 右下角 x1, y1)
# 假设验证码出现在这个区域
x0, y0, x1, y1 = 535, 340, 760, 380

# 加载并裁剪验证码模板图片
# 请确保 captcha.png 存在于正确目录下
try:
    # TPL: Template for CAPTCHA (验证码模板)
    # 用于像素级比对，判断验证码是否出现
    TPL = np.array(Image.open('src/resources/captcha.png'))[y0:y1, x0:x1]
except FileNotFoundError:
    print("错误: 找不到 captcha.png，请确保文件在正确目录。")
    # 找不到文件时，创建一个零矩阵防止程序崩溃
    TPL = np.zeros((10, 10))

# 加载并裁剪 "下一页" 按钮的模板
# tpl_next: Template for 'Next Page' button (下一页按钮模板)
tpl_next = np.array(Image.open('src/resources/next_page.png'))[85:85+134, 20:20+119]

# 加载并裁剪 "点击后有变化" 的原始图像区域
# ori_img: Original image (点击前的目标区域图像模板)
# 区域: (189,195) 到 (441,229)
ori_img = np.array(Image.open('src/resources/click.png'))[195:229,189:441]

# 加载并裁剪 "属性/Property" 区域的图像模板
# property_img: Template for 'Property' area (属性区域图像模板)
# 区域: (191,194) 到 (326,219)
property_img = np.array(Image.open('src/resources/property.png'))[194:219,191:326]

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
    增强的错误处理，提高检测的健壮性。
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
                try:
                    img = np.array(pyautogui.screenshot(region=(x0, y0, region_width, region_height)))
                    
                    # 像素级比对截图和模板是否一致
                    if img.shape == TPL.shape and np.array_equal(img, TPL):
                        # 发现验证码，设置标志位，主线程将因此暂停
                        CAPTCHA_FOUND.set()
                        print("[监测线程] 发现验证码，设置暂停标志...")
                except Exception as screenshot_error:
                    # 截图失败，可能是区域设置错误或系统资源不足
                    print(f"[监测线程] 截图出错: {screenshot_error}")
                    # 动态调整截图区域，提高鲁棒性
                    if region_width > 0 and region_height > 0:
                        # 缩小截图区域，避免超出屏幕范围
                        region_width = max(10, region_width - 10)
                        region_height = max(10, region_height - 10)
            
            # 稍微休眠，减少CPU占用，使用原始 sleep 避免被 Hook 影响
            _original_sleep(0.5) 
        except Exception as e:
            print(f"[监测线程] 出错: {e}")
            _original_sleep(1)

# 启动守护线程 (Daemon Thread)
# 守护线程会在主程序退出时自动终止
threading.Thread(target=monitor_captcha, daemon=True).start()


# ---------------- 5. 主流程 (Main Automation Logic) ----------------
def do_pages():
    """
    主自动化逻辑。
    内部所有的 pyautogui.click/moveTo/sleep 等调用现在都会自动检查验证码状态。
    使用优化后的人类模拟操作，实现更自然的鼠标移动、点击和浏览行为。
    增强的错误处理和重试机制，提高程序的健壮性。
    """
    # 在主流程开始前进行一次状态检查
    check_pause_status()
    
    # 模拟人类随机分心行为（10%概率）
    if random.random() < 0.1:
        human_mouse.simulate_distraction(duration=random.uniform(2, 4))
    
    try:
        # 关闭 Anaconda 窗口
        human_mouse.bezier_move_to(*COORDS['close_anaconda'])
        human_mouse.human_wait(0.5, 1.5)
        human_mouse.human_click()

        # 点击浏览器图标
        human_mouse.bezier_move_to(*COORDS['browser_icon'])
        human_mouse.human_wait(0.5, 1.5)
        human_mouse.human_click()

        # 进入浏览器第一页页面
        human_mouse.bezier_move_to(*COORDS['browser_first_page'])
        human_mouse.human_wait(0.5, 1.5)
        human_mouse.human_click()

        # 进入 polyinfo 数据库页面
        human_mouse.bezier_move_to(*COORDS['polyinfo_page'])
        human_mouse.human_wait(0.5, 1.5)
        human_mouse.human_click()

        # 开始循环处理页面，共 607 个页面
        for page_num in range(607):
            print(f"--- 开始处理第 {page_num + 1} 页 ---")
            x, y = COORDS['material_link']
            end_flag=False # 用于标记是否到达最后一页且已点击 '下一页'

            # 添加页面间的随机浏览行为
            human_mouse.random_browse(duration=random.uniform(2, 4))

            # 一个页面分为 5 次批次处理 (每个批次处理 10 或 11 个材料)
            for p in range(5):
                i=0
                # 每次批次开始时，重置鼠标点击位置的 y 坐标 (x 坐标不变)
                x, y = COORDS['material_link']

                try:
                    # 重置页面滚动条到最上方
                    human_mouse.bezier_move_to(*COORDS['scrollbar_top'])
                    pyautogui.mouseDown(button='left')
                    human_mouse.human_wait(1.5, 3.0)
                    pyautogui.mouseUp(button='left')
                    
                    # 滚动到当前批次的起始位置 (通过向下拖动滚动条实现)
                    human_mouse.bezier_move_to(COORDS['scrollbar_top'][0], 140) # 移动到滚动条起点
                    pyautogui.mouseDown(button='left')
                    # 目标位置根据批次 p 调整
                    human_mouse.bezier_move_to(COORDS['scrollbar_top'][0], 140+170*p)
                    human_mouse.human_wait(0.8, 1.5)
                    pyautogui.mouseUp(button='left')
                    
                    
                    # 确定当前批次要处理的材料数量
                    num=11 if p==4 else 10 # 最后一个批次多处理一个，容错
                    
                    # 循环处理当前批次的材料
                    for _ in range(num):
                        try:
                            # 每次处理一个材料前，重新定位到该材料所在位置
                            
                            # 1. 滚动条归位到最上部 (防止定位偏差)
                            human_mouse.bezier_move_to(1908, 82)
                            pyautogui.mouseDown(button='left')
                            human_mouse.human_wait(1.5, 3.0)
                            pyautogui.mouseUp(button='left')
                            
                            # 2. 滚动到批次起始位置
                            human_mouse.bezier_move_to(1908, 140)
                            pyautogui.mouseDown(button='left')
                            human_mouse.bezier_move_to(1908, 140+170*p)
                            human_mouse.human_wait(0.8, 1.5)
                            pyautogui.mouseUp(button='left')
                        
                            # 3. 通过点击向下滚动按钮，将当前材料滚动到可见区域
                            human_mouse.bezier_move_to(1908, 1017)
                            for _ in range(8): # 第一次点击 8 次
                                human_mouse.human_click()
                                human_mouse.human_wait(0.2, 0.5)
                            
                            # 4. 如果不是第一个材料 (i > 0)，需要额外向下滚动定位
                            if i>0:
                                for _ in range(8*i):
                                    human_mouse.human_click()
                                    human_mouse.human_wait(0.2, 0.5)

                            # 5. 鼠标移动到当前材料链接位置
                            human_mouse.bezier_move_to(x, y)
                            
                            # 添加随机浏览行为
                            human_mouse.random_browse(duration=random.uniform(1, 2))
                            
                            
                            # 6. 尝试点击并验证是否成功进入材料详情页
                            click_attempts = 0
                            max_click_attempts = 5
                            while click_attempts < max_click_attempts:
                                try:
                                    human_mouse.human_click()
                                    human_mouse.human_wait(0.3, 0.8)
                                    # 截图目标区域 (判断点击是否成功)
                                    img_new = np.array(pyautogui .screenshot(region=(189, 195, 441-189, 229-195)))
                                    # 截图 Property 区域 (容错机制：判断是否是因页面加载慢而未点击成功)
                                    property_new = np.array(pyautogui .screenshot(region=(191, 194, 326-191, 219-194)))
                                    
                                    if np.array_equal(property_new, property_img):
                                        # 如果点击后页面仍显示 'Property' 区域模板，说明没有跳转，可能是点击失败或页面加载问题
                                        
                                        # 返回上一层页面
                                        human_mouse.bezier_move_to(17,50)
                                        human_mouse.human_click()

                                        # 重新等待页面加载时间，并重新定位到当前材料位置 (重复之前的定位操作)
                                        human_mouse.wait_for_page_load(6.0, 8.0)
                                        human_mouse.bezier_move_to(1908, 82)
                                        pyautogui.mouseDown(button='left')
                                        human_mouse.human_wait(1.5, 3.0)
                                        pyautogui.mouseUp(button='left')
                                        human_mouse.bezier_move_to(1908, 140)
                                        pyautogui.mouseDown(button='left')
                                        human_mouse.bezier_move_to(1908, 140+170*p)
                                        human_mouse.human_wait(0.8, 1.5)
                                        pyautogui.mouseUp(button='left')
                                    
                                        human_mouse.bezier_move_to(1908, 1017)
                                        for _ in range(8):
                                            human_mouse.human_click()
                                            human_mouse.human_wait(0.2, 0.5)

                                        if i>0:
                                            for _ in range(8*i):
                                                human_mouse.human_click()
                                                human_mouse.human_wait(0.2, 0.5)

                                        human_mouse.bezier_move_to(x, y, duration=0.8)
                                    
                                    # 检查是否到达本页的最后一个链接，并判断是否检测到 "下一页" 按钮
                                    if p==4 and i>=9: # 最后一个批次的倒数第二个材料开始检查
                                        human_mouse.human_wait(1.5, 2.5)
                                        # 截取下一页按钮区域
                                        roi_next = np.array(pyautogui .screenshot(region=(20, 85, 119, 134)))
                                        if np.array_equal(roi_next, tpl_next):
                                            end_flag=True # 设置结束标志
                                            print('[Info] 已检测到“下一页”图标，继续后续逻辑...') 
                                            break  
                                    

                                    # 如果点击后截图区域没有发生变化，则向下移动 y 坐标继续尝试点击 (可能第一个链接有问题)
                                    if not np.array_equal(img_new, ori_img):
                                        y += 10
                                        human_mouse.bezier_move_to(x, y, duration=0.3)
                                        click_attempts += 1
                                    else:
                                        # 区域发生变化，说明成功点击并进入了详情页
                                        break
                                except Exception as click_error:
                                    print(f"[警告] 点击尝试出错: {click_error}")
                                    click_attempts += 1
                                    human_mouse.human_wait(1.0, 2.0) # 等待后重试
                            
                            # 检查结束标志，跳出内层循环
                            if end_flag:
                                # 关闭当前页面的标签 (x掉当前页)
                                human_mouse.bezier_move_to(508, 14)
                                human_mouse.human_click()

                                # 返回到列表页的标签
                                human_mouse.bezier_move_to(81, 10)
                                human_mouse.human_click()
                                human_mouse.human_wait(0.5, 1.5)

                                print("当前页面数据已处理完，准备进入下一页")
                                break
                            
                            # 等待详情页加载，添加随机浏览行为
                            human_mouse.wait_for_page_load(1.5, 3.5)
                            
                            # --- 复制内容 ---
                            start = (192, 202)
                            end   = (1595, 1030)
                            
                            try:
                                # 1. 移动到起始位置
                                human_mouse.bezier_move_to(start[0], start[1])
                                # 2. 按下左键（开始选中）
                                pyautogui.mouseDown(button='left')
                                # 3. 拖动到结束位置
                                human_mouse.bezier_move_to(end[0], end[1], duration=1.0)
                                # 4. 保持按住 2-3 秒
                                human_mouse.human_wait(1.5, 2.5)
                                # 5. 松开左键（选中完成）
                                pyautogui.mouseUp(button='left')
                                # 6. 复制文本
                                pyautogui.hotkey('ctrl', 'c')

                                # 添加复制后的随机思考时间
                                human_mouse.human_think(1.0, 2.0)

                                
                                markdown=True
                                if markdown:
                                    # --- 粘贴到 Markdown 编辑器 ---
                                    
                                    # 1. 打开 Markdown 窗口 (假设在任务栏)
                                    human_mouse.bezier_move_to(514, 1055)
                                    human_mouse.human_click()
                                    
                                    # 2. 定位到编辑器内容区域 (假设是底部)
                                    human_mouse.bezier_move_to(1146, 999)
                                    human_mouse.human_click()
                                    
                                    # 3. 粘贴内容
                                    pyautogui.hotkey('ctrl', 'v')

                                    human_mouse.human_wait(1.0, 1.5) # 等待粘贴
                                    human_mouse.human_wait(0.1, 0.3)
                                    
                                    # 4. 粘贴后插入分隔符 (按 Enter 四次)
                                    pyautogui.press('enter', presses=4, interval=random.uniform(0.1, 0.3))
                                
                                    # 5. 最小化 Markdown 窗口
                                    human_mouse.bezier_move_to(1803, 11)
                                    human_mouse.human_click()
                                
                                # --- 返回列表页 ---
                                human_mouse.bezier_move_to(17,50)
                                human_mouse.human_click()
                                # 等待页面加载，添加随机浏览行为
                                human_mouse.wait_for_page_load(6.0, 8.0)

                                # 执行随机鼠标移动，模拟人类浏览行为
                                human_mouse.random_browse(duration=random.uniform(1, 3))

                                i+=1 # 统计当前批次已处理材料数量
                                
                                # 模拟人类思考时间
                                human_mouse.human_think(1.0, 2.0)
                            except Exception as copy_error:
                                print(f"[警告] 复制粘贴出错: {copy_error}")
                                # 返回列表页，继续处理下一个材料
                                human_mouse.bezier_move_to(17,50)
                                human_mouse.human_click()
                                human_mouse.wait_for_page_load(3.0, 5.0)
                                continue
                        except Exception as material_error:
                            print(f"[警告] 处理材料出错: {material_error}")
                            # 继续处理下一个材料
                            continue
                except Exception as batch_error:
                    print(f"[警告] 处理批次出错: {batch_error}")
                    # 继续处理下一个批次
                    continue

                if end_flag:
                    # 内部循环结束，跳转到下一页逻辑
                    break

            try:
                # --- 翻页逻辑 ---
                
                # 1. 滚动到页面底部
                human_mouse.bezier_move_to(1910, 1019)
                pyautogui.mouseDown(button='left')
                human_mouse.human_wait(1.5, 3.0)
                pyautogui.mouseUp(button='left')

                human_mouse.human_wait(0.3, 0.8)
                
                # 2. 点击 "下一页" 按钮
                human_mouse.bezier_move_to(1680,772)
                human_mouse.human_click()
                # 等待页面加载，添加随机浏览行为
                human_mouse.wait_for_page_load(4.5, 7.0)

                # 3. 再次滚动到页面底部 (确保加载完整)
                human_mouse.bezier_move_to(1910, 1019)
                pyautogui.mouseDown(button='left')
                human_mouse.human_wait(1.5, 3.0)
                pyautogui.mouseUp(button='left')

                # 4. 滚动到页面最上面 (为下一个页面周期做准备)
                human_mouse.bezier_move_to(1908, 978)
                pyautogui.mouseDown(button='left')
                human_mouse.bezier_move_to(1908, 117)
                pyautogui.mouseUp(button='left')
                
                # 每5个页面模拟一次分心行为
                if page_num % 5 == 0:
                    human_mouse.simulate_distraction(duration=random.uniform(2, 5))
                
                # 页面间的随机浏览行为
                human_mouse.random_browse(duration=random.uniform(2, 4))
            except Exception as page_error:
                print(f"[警告] 翻页出错: {page_error}")
                # 等待后重试翻页
                human_mouse.human_wait(3.0, 5.0)
                continue
    except Exception as main_error:
        print(f"[错误] 主流程出错: {main_error}")
        print("程序将在5秒后退出...")
        time.sleep(5)
        return


# ---------- 6. 程序入口 (Main Execution Block) ----------
if __name__ == "__main__":
    # 留出时间给用户切换到目标窗口
    print("程序将在3秒后启动...")
    _original_sleep(3)
    
    # 每次大流程开始前进行状态检查
    check_pause_status()
    # 执行主流程
    do_pages()