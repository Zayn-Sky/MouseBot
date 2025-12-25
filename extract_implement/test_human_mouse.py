#!/usr/bin/env python3
# 测试human_mouse模块的功能

from human_mouse import human_mouse
import time

print("测试human_mouse模块功能...")

# 测试1: 贝塞尔曲线移动
print("\n1. 测试贝塞尔曲线移动...")
human_mouse.bezier_move_to(100, 100, duration=1.0)
human_mouse.bezier_move_to(200, 200, duration=0.8)
human_mouse.bezier_move_to(300, 100, duration=1.2)

# 测试2: 自然点击
print("\n2. 测试自然点击...")
human_mouse.bezier_move_to(400, 200)
human_mouse.human_click()

# 测试3: 人类等待
print("\n3. 测试人类等待...")
human_mouse.human_wait(1.0, 2.0)

# 测试4: 人类思考
print("\n4. 测试人类思考...")
human_mouse.human_think(1.0, 2.0)

# 测试5: 随机浏览
print("\n5. 测试随机浏览...")
human_mouse.random_browse(duration=2)

# 测试6: 智能滚动
print("\n6. 测试智能滚动...")
human_mouse.human_scroll(direction='down', steps=2)
human_mouse.human_scroll(direction='up', steps=1)

print("\n所有测试完成！")
