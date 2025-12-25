import pyautogui
import numpy as np
import random
import time
import math
import sys

class HumanMouse:
    """
    模拟人类鼠标操作的工具类
    实现自然的鼠标移动、点击、滚动和等待行为
    """
    
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
    
    def bezier_move_to(self, x, y, duration=None):
        """
        贝塞尔曲线鼠标移动，模拟人类自然的非线性移动轨迹
        
        Args:
            x: 目标x坐标
            y: 目标y坐标
            duration: 移动持续时间（秒），默认根据距离自动计算
        """
        # 获取当前鼠标位置
        current_x, current_y = pyautogui.position()
        
        # 如果已经在目标位置，直接返回
        if current_x == x and current_y == y:
            return
        
        # 计算距离
        distance = math.hypot(x - current_x, y - current_y)
        
        # 根据距离自动计算持续时间（0.3-2.0秒）
        if duration is None:
            duration = max(0.3, min(2.0, distance / 1000 * 2))
        
        # 生成贝塞尔曲线的控制点
        # 控制点1：在当前点和目标点之间的随机位置
        cp1_x = random.randint(min(current_x, x), max(current_x, x))
        cp1_y = random.randint(min(current_y, y), max(current_y, y))
        # 控制点2：在当前点和目标点之间的随机位置
        cp2_x = random.randint(min(current_x, x), max(current_x, x))
        cp2_y = random.randint(min(current_y, y), max(current_y, y))
        
        # 生成移动路径上的点
        steps = int(duration * 60)  # 每秒60个点
        for t in range(steps + 1):
            # 贝塞尔曲线参数t (0到1)
            t_param = t / steps
            
            # 贝塞尔曲线公式：B(t) = (1-t)^3*P0 + 3*(1-t)^2*t*P1 + 3*(1-t)*t^2*P2 + t^3*P3
            move_x = int((1-t_param)**3 * current_x + 
                        3*(1-t_param)**2 * t_param * cp1_x + 
                        3*(1-t_param) * t_param**2 * cp2_x + 
                        t_param**3 * x)
            
            move_y = int((1-t_param)**3 * current_y + 
                        3*(1-t_param)**2 * t_param * cp1_y + 
                        3*(1-t_param) * t_param**2 * cp2_y + 
                        t_param**3 * y)
            
            # 添加微小的随机偏移，模拟人类移动的不精确性
            move_x += random.randint(-2, 2)
            move_y += random.randint(-2, 2)
            
            # 确保坐标在屏幕范围内
            move_x = max(0, min(move_x, self.screen_width))
            move_y = max(0, min(move_y, self.screen_height))
            
            # 移动到当前点
            pyautogui.moveTo(move_x, move_y)
            
            # 随机休眠，模拟人类移动的不规律性
            time.sleep(random.uniform(0.01, 0.03))
    
    def human_click(self, x=None, y=None, button='left', clicks=1, interval=0.2):
        """
        自然的点击行为，模拟人类点击的不精确性和随机性
        
        Args:
            x: 目标x坐标，默认当前位置
            y: 目标y坐标，默认当前位置
            button: 点击按钮（left, right, middle）
            clicks: 点击次数
            interval: 多次点击间隔
        """
        # 如果指定了坐标，先移动到目标位置
        if x is not None and y is not None:
            self.bezier_move_to(x, y)
        
        # 获取当前鼠标位置
        current_x, current_y = pyautogui.position()
        
        for i in range(clicks):
            # 点击位置的随机偏移（±3像素）
            click_x = current_x + random.randint(-3, 3)
            click_y = current_y + random.randint(-3, 3)
            
            # 确保坐标在屏幕范围内
            click_x = max(0, min(click_x, self.screen_width))
            click_y = max(0, min(click_y, self.screen_height))
            
            # 点击前的悬停效果（0.1-0.5秒）
            time.sleep(random.uniform(0.1, 0.5))
            
            # 鼠标按下
            pyautogui.mouseDown(button=button, x=click_x, y=click_y)
            
            # 点击时长的随机性（0.1-0.3秒）
            time.sleep(random.uniform(0.1, 0.3))
            
            # 鼠标松开
            pyautogui.mouseUp(button=button, x=click_x, y=click_y)
            
            # 多次点击间隔
            if i < clicks - 1:
                time.sleep(interval)
    
    def human_scroll(self, direction='down', steps=1):
        """
        自然的滚动行为，模拟人类滚动的随机性
        
        Args:
            direction: 滚动方向（up, down）
            steps: 滚动步数
        """
        for _ in range(steps):
            # 随机步长（1-5行/次）
            scroll_amount = random.randint(1, 5)
            
            # 滚动方向的随机性（90%概率按指定方向，10%概率反向）
            if random.random() < 0.1:
                direction = 'up' if direction == 'down' else 'down'
            
            # 执行滚动
            pyautogui.scroll(scroll_amount if direction == 'up' else -scroll_amount)
            
            # 滚动间隔的随机性（0.1-0.5秒）
            time.sleep(random.uniform(0.1, 0.5))
    
    def human_wait(self, min_time=0.5, max_time=2.0):
        """
        更符合人类行为的等待时间，使用指数分布
        
        Args:
            min_time: 最小等待时间（秒）
            max_time: 最大等待时间（秒）
        """
        # 使用指数分布生成等待时间，更符合人类行为
        # 指数分布参数lambda=2，均值为0.5秒
        wait_time = random.expovariate(2)
        
        # 调整等待时间到指定范围
        wait_time = max(min_time, min(max_time, wait_time))
        
        time.sleep(wait_time)
    
    def human_think(self, min_time=1.0, max_time=3.0):
        """
        模拟人类的思考时间，等待时随机移动鼠标
        
        Args:
            min_time: 最小思考时间（秒）
            max_time: 最大思考时间（秒）
        """
        # 思考时间
        think_time = random.uniform(min_time, max_time)
        
        # 记录开始时间
        start_time = time.time()
        
        # 思考过程中随机移动鼠标
        while time.time() - start_time < think_time:
            # 随机移动鼠标到附近位置（±50像素）
            current_x, current_y = pyautogui.position()
            random_x = current_x + random.randint(-50, 50)
            random_y = current_y + random.randint(-50, 50)
            
            # 确保在屏幕范围内
            random_x = max(0, min(random_x, self.screen_width))
            random_y = max(0, min(random_y, self.screen_height))
            
            # 缓慢移动到随机位置
            self.bezier_move_to(random_x, random_y, duration=0.5)
            
            # 短暂等待
            time.sleep(random.uniform(0.3, 0.8))
    
    def random_browse(self, duration=5):
        """
        随机浏览行为，模拟人类在页面上的自然浏览
        
        Args:
            duration: 浏览持续时间（秒）
        """
        print("[HumanMouse] 执行随机浏览行为...")
        
        # 记录开始时间
        start_time = time.time()
        
        while time.time() - start_time < duration:
            # 随机选择浏览行为
            action = random.choices(
                ['scroll', 'hover', 'small_move', 'click'],
                weights=[0.4, 0.3, 0.2, 0.1],
                k=1
            )[0]
            
            if action == 'scroll':
                # 随机滚动
                direction = random.choice(['up', 'down'])
                self.human_scroll(direction, steps=random.randint(1, 3))
            
            elif action == 'hover':
                # 随机悬停
                current_x, current_y = pyautogui.position()
                hover_x = current_x + random.randint(-100, 100)
                hover_y = current_y + random.randint(-100, 100)
                self.bezier_move_to(hover_x, hover_y)
                time.sleep(random.uniform(0.5, 1.5))
            
            elif action == 'small_move':
                # 小范围随机移动
                current_x, current_y = pyautogui.position()
                small_x = current_x + random.randint(-20, 20)
                small_y = current_y + random.randint(-20, 20)
                self.bezier_move_to(small_x, small_y, duration=0.3)
            
            elif action == 'click':
                # 随机点击
                current_x, current_y = pyautogui.position()
                click_x = current_x + random.randint(-50, 50)
                click_y = current_y + random.randint(-50, 50)
                self.human_click(click_x, click_y)
            
            # 随机等待
            self.human_wait(0.3, 1.0)
    
    def wait_for_page_load(self, min_time=2.0, max_time=5.0):
        """
        模拟等待页面加载的行为
        
        Args:
            min_time: 最小等待时间（秒）
            max_time: 最大等待时间（秒）
        """
        print("[HumanMouse] 等待页面加载...")
        
        # 先等待固定时间
        time.sleep(random.uniform(min_time, max_time))
        
        # 然后随机移动鼠标，模拟查看页面内容
        self.random_browse(duration=random.uniform(1, 3))
    
    def smart_scroll_to_element(self, target_x, target_y, max_scrolls=10):
        """
        智能滚动到目标元素，避免过度滚动
        
        Args:
            target_x: 目标元素x坐标
            target_y: 目标元素y坐标
            max_scrolls: 最大滚动次数
        """
        print("[HumanMouse] 智能滚动到目标元素...")
        
        # 获取当前鼠标位置
        current_x, current_y = pyautogui.position()
        
        # 计算目标元素与当前位置的距离
        distance_y = target_y - current_y
        
        # 如果距离不大，直接移动
        if abs(distance_y) < 100:
            self.bezier_move_to(target_x, target_y)
            return
        
        # 否则，滚动到目标位置附近
        scrolls = 0
        while scrolls < max_scrolls:
            # 计算滚动方向和步长
            direction = 'down' if distance_y > 0 else 'up'
            scroll_steps = min(3, abs(distance_y) // 50)
            
            # 执行滚动
            self.human_scroll(direction, steps=scroll_steps)
            
            # 更新距离
            current_x, current_y = pyautogui.position()
            distance_y = target_y - current_y
            
            # 如果距离足够近，跳出循环
            if abs(distance_y) < 100:
                break
            
            scrolls += 1
        
        # 最后移动到精确位置
        self.bezier_move_to(target_x, target_y)
    
    def get_random_screen_position(self, margin=100):
        """
        获取屏幕上的随机位置，避开边缘
        
        Args:
            margin: 边缘边距（像素）
        
        Returns:
            tuple: (x, y) 随机坐标
        """
        x = random.randint(margin, self.screen_width - margin)
        y = random.randint(margin, self.screen_height - margin)
        return x, y
    
    def simulate_distraction(self, duration=3):
        """
        模拟人类分心行为，执行无关操作
        
        Args:
            duration: 分心持续时间（秒）
        """
        print("[HumanMouse] 模拟分心行为...")
        
        # 记录开始时间
        start_time = time.time()
        
        while time.time() - start_time < duration:
            # 移动到屏幕随机位置
            random_x, random_y = self.get_random_screen_position()
            self.bezier_move_to(random_x, random_y)
            
            # 随机等待
            self.human_wait(0.5, 1.5)
        
        # 回到原来的工作区域
        print("[HumanMouse] 恢复工作...")

# 创建全局实例，方便使用
human_mouse = HumanMouse()
