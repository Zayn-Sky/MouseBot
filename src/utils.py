import pyautogui
import time

def get_pos():
    while True:
        x, y = pyautogui.position()  # 获取当前鼠标坐标
        print(f"鼠标当前位置: ({x}, {y})")
        time.sleep(1)  # 每秒更新一次坐标


def a2roll(input_file, output_file):

    import re
    
    # 常量定义（提高可维护性）
    PAGE_SEPARATOR = '[«Previous](javascript:void(0))[‹Previous](javascript:void(0))[1](javascript:void(0))[2](javascript:void(0))[3](javascript:void(0))[›Next](javascript:void(0))[»Next](javascript:void(0))'
    ENTRY_PREFIX = re.compile(r'^\s*##### \d+\. ')
    BACK_LINK = re.compile(r'\[BACK\]\(javascript:void\(0\)\)')
    
    def generate_entries(page_content):
        """生成器：从单页内容中提取条目"""
        current_entry = []
        
        for line in page_content.splitlines():
            # 过滤BACK链接行
            if BACK_LINK.search(line):
                continue
            
            # 匹配条目起始
            if ENTRY_PREFIX.match(line):
                if current_entry:
                    yield '\n'.join(current_entry)
                current_entry = [line]
            elif current_entry:
                current_entry.append(line)
        
        # 产出最后一个条目
        if current_entry:
            yield '\n'.join(current_entry)
    
    # 读取并分割页面
    with open(input_file, 'r', encoding='utf-8') as f:
        pages = f.read().split(PAGE_SEPARATOR)
    
    # 使用列表推导式收集所有条目
    all_entries = [
        entry 
        for page in pages 
        for entry in generate_entries(page)
    ]
    
    # 写入结果
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(all_entries))


if __name__ == '__main__':
    
    import sys
    
    if len(sys.argv) < 2: 
        print("用法: python utils.py get_pos | a2roll <input.md> <output.md>")
    elif sys.argv[1] == 'get_pos': 
        get_pos()
    elif sys.argv[1] == 'a2roll' and len(sys.argv) == 4: 
        a2roll(sys.argv[2], sys.argv[3])