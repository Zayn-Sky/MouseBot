"""爬取页面"""
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
# 导入显式等待所需的模块
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException, StaleElementReferenceException, TimeoutException
import os
import re

# --- 1. 配置 ---
LOGIN_URL = "https://polymer.nims.go.jp/PoLyInfo/search" 
SAVE_FOLDER = "polyinfo_pages" # 用于保存详情页的文件夹

# !! 关键配置 !!
NEXT_PAGE_SELECTOR = "a.page-link.toNext" 
# 详情页链接的选择器
POLYMER_LINK_SELECTOR = "a.polymer_name_link"
# 验证码拦截的选择器。
CAPTCHA_INTERCEPT_SELECTOR = "input#answer" 
# 显式等待的超时时间（秒）。用于等待页面元素出现，提高容错性。
WAIT_TIMEOUT = 20 

if not os.path.exists(SAVE_FOLDER):
    os.makedirs(SAVE_FOLDER)
    print(f"已创建保存文件夹: {SAVE_FOLDER}")


# --- 2. 启动浏览器并等待手动操作 ---
print("启动 Firefox 浏览器...")
driver = None
try:
    driver = webdriver.Firefox()
    driver.get(LOGIN_URL)

    print("="*60)
    print("请您在浏览器中手动完成以下操作：")
    print("1. 登录您的账号")
    print("2. 执行您的属性搜索")
    print("3. 导航到您希望开始爬取的【起始页】")
    print("\n完成后，请回到这个窗口，按【回车键】开始自动保存...")
    print("="*60)
    input() # 暂停脚本，等待用户按回车
    print("...操作确认，开始自动翻页和保存...")

    start_page = 8
    page_number = start_page

    # --- 3. 自动循环翻页和保存 (外层循环: 列表页) ---
    while True:
        print(f"\n======== 开始处理列表页: {page_number} ========")
        
        try:
            # ** 关键等待 1: 确保列表内容已加载 (解决返回列表页后长度为 0 的问题) **
            WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, POLYMER_LINK_SELECTOR))
            )
            print(f"列表页 {page_number} 内容加载完成。")
        except TimeoutException:
            print(f"等待列表页 {page_number} 的聚合物链接超时 ({WAIT_TIMEOUT}秒)。可能是最后一页或页面加载失败。")
            break
        
        # 核心步骤 1：获取当前页面所有聚合物的链接
        try:
            polymer_links = driver.find_elements(By.CSS_SELECTOR, POLYMER_LINK_SELECTOR)
        except Exception as e:
            print(f"获取聚合物链接时发生错误: {e}。退出循环。")
            break

        num_records = len(polymer_links)
        if num_records == 0:
            print("当前页面未找到任何聚合物链接，推测已到末页或页面异常。")
            break
            
        print(f"列表页 {page_number} 找到 {num_records} 个聚合物记录。")
        
        # --- 内层循环: 遍历列表页中的每个材料 ---
        # (使用 'i' 作为索引迭代器)
        i = 0
        while i < num_records:
            
            try:
                # 重新定位元素列表，防止元素失效 (Stale Element Reference)
                all_links = driver.find_elements(By.CSS_SELECTOR, POLYMER_LINK_SELECTOR)
                
                if i >= len(all_links):
                    # 这种情况通常发生在页面返回后没有正确加载（例如，被验证码卡住）
                    print(f"警告：索引 {i+1} 超出重新定位的链接列表长度 {len(all_links)}。")
                    # 尝试检查是否是验证码导致了列表加载失败
                    try:
                        captcha_input = driver.find_element(By.CSS_SELECTOR, CAPTCHA_INTERCEPT_SELECTOR)
                        if captcha_input.is_displayed():
                            print("="*60)
                            print("!! 检测到验证码（在列表重新加载时） !!")
                            print("脚本已暂停。请您在浏览器中**手动完成验证码**。")
                            print("完成后，请回到这个窗口，按【回车键】继续...")
                            print("="*60)
                            input()
                            print("...用户确认，等待缓冲后将重试当前记录...")
                            time.sleep(5)
                            # 保持 i 不变，重新开始 while 循环
                            continue 
                    except NoSuchElementException:
                        # 如果不是验证码，说明页面确实加载失败
                        print("跳过此页的后续记录。")
                        break # 退出内层循环
                    
                link_to_click = all_links[i]
                
                record_index = i + 1
                try:
                    uuid = link_to_click.get_attribute("data-uuid")
                    polymer_name = link_to_click.text.strip()
                except StaleElementReferenceException:
                    print(f"  -> 记录 {page_number}-{record_index} 元素获取失败（Stale），跳过。")
                    i += 1
                    continue
                
                print(f"  -> {page_number}-{record_index}/{num_records}: 正在处理 {polymer_name} (UUID: {uuid[:8]}...)")
                
                # A. 点击链接进入详情页
                link_to_click.click()
                
                time.sleep(5) # 固定等待时间，确保详情页开始加载
                
                # B. 保存详情页 HTML
                details_html = driver.page_source
                
                file_name = f"page_{page_number}_record_{record_index}_{uuid}.html"
                file_path = os.path.join(SAVE_FOLDER, file_name)
                
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(details_html)
                print(f"  -> 详情页已保存为 {file_name}")

                # C. 返回列表页
                driver.back()
                
                time.sleep(5) # 固定等待时间，让浏览器恢复列表页状态

                # ** 关键等待 2: 确保返回列表页后内容已重新加载 **
                WebDriverWait(driver, WAIT_TIMEOUT).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, POLYMER_LINK_SELECTOR))
                )
                
            except ElementClickInterceptedException:
                # 这个异常是专门为“点击”被遮挡而设计的
                print("\n!! 尝试点击聚合物链接时被拦截！正在检查是否为验证码... !!")
                try:
                    captcha_input = driver.find_element(By.CSS_SELECTOR, CAPTCHA_INTERCEPT_SELECTOR)
                    if captcha_input.is_displayed():
                        print("="*60)
                        print("!! 检测到验证码输入框 !!")
                        print("脚本已暂停。请您在浏览器中**手动完成验证码**。")
                        print("完成后，请回到这个窗口，按【回车键】继续...")
                        print("="*60)
                        input() # 暂停，等待用户手动处理并按回车
                        print("...用户确认，等待缓冲后将重试当前记录...")
                        time.sleep(5) 
                        # 保持 i 不变，重试当前的记录
                        continue 
                    else:
                        print(f"点击被未知元素遮挡（非 {CAPTCHA_INTERCEPT_SELECTOR}）。跳过当前记录。")
                except NoSuchElementException:
                    print(f"点击被拦截，但未找到验证码元素 {CAPTCHA_INTERCEPT_SELECTOR}。跳过当前记录。")
            
            except Exception as e:
                # 捕获其他未知错误，例如您日志中的 "Message: ."
                print(f"  -> 处理记录 {page_number}-{record_index} 时发生意外错误: {e}.")
                
                # 增加验证码检查（因为日志显示验证码可能触发此异常）
                try:
                    captcha_input = driver.find_element(By.CSS_SELECTOR, CAPTCHA_INTERCEPT_SELECTOR)
                    if captcha_input.is_displayed():
                        print("="*60)
                        print("!! 检测到验证码（在发生错误后） !!")
                        print("脚本已暂停。请您在浏览器中**手动完成验证码**。")
                        print("完成后，请回到这个窗口，按【回车键】继续...")
                        print("="*60)
                        input()
                        print("...用户确认，等待缓冲后将重试当前记录...")
                        time.sleep(5)
                        # 保持 i 不变，重试
                        continue 
                except NoSuchElementException:
                    pass # 不是验证码，是其他错误
                
                print(f"  -> 尝试返回并继续下一记录。")
                try:
                    # 尝试返回列表页以恢复状态
                    driver.back() 
                    time.sleep(3)
                    WebDriverWait(driver, WAIT_TIMEOUT).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, POLYMER_LINK_SELECTOR))
                    )
                except:
                    pass # 如果返回失败，也继续到下一条

            # 只有在 try 块成功完成后才增加 i
            i += 1

        # --- 4. 列表页记录处理完毕，准备翻页 ---
        try:
            print(f"完成列表页 {page_number} 的所有记录处理。准备点击“下一页”。")
            
            # 重新找到 "下一页" 按钮
            next_button = driver.find_element(By.CSS_SELECTOR, NEXT_PAGE_SELECTOR) 
            
            pre_click_html = driver.page_source
            
            print("点击“下一页”...")
            next_button.click()
            
            time.sleep(5) # 翻页后短暂等待

            # ** 关键等待 3: 确保新列表页内容已加载 **
            WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, POLYMER_LINK_SELECTOR))
            )
            
            page_number += 1
            
            # 检查是否到达最后一页
            post_click_html = driver.page_source
            if post_click_html == pre_click_html:
                print("页面内容在点击“下一页”后未发生变化，已到达最后一页。")
                break 

        except NoSuchElementException:
            # 未找到“下一页”按钮，到达末页
            print(f"未找到选择器为 '{NEXT_PAGE_SELECTOR}' 的“下一页”按钮，推测已到达最后一页。")
            break 
        
        except ElementClickInterceptedException:
            # 应对点击下一页按钮时出现验证码
            print("\n!! 点击下一页时被拦截！正在检查是否为验证码... !!")
            try:
                captcha_input = driver.find_element(By.CSS_SELECTOR, CAPTCHA_INTERCEPT_SELECTOR)
                if captcha_input.is_displayed():
                    print("="*60)
                    print("!! 检测到验证码输入框 !!")
                    print("脚本已暂停。请您在浏览器中**手动完成验证码**。")
                    print("完成后，请回到这个窗口，按【回车键】继续...")
                    print("="*60)
                    input() # 暂停，等待用户手动处理并按回车
                    print("...用户确认，等待缓冲后将重试点击“下一页”...")
                    time.sleep(3) 
                    continue # 验证码处理完毕，重试点击下一页（外层循环重新开始）
                else:
                    print(f"点击被拦截，但未检测到验证码。脚本停止。")
                    break
            except NoSuchElementException:
                print(f"点击被拦截，但未找到验证码元素 {CAPTCHA_INTERCEPT_SELECTOR}。脚本停止。")
                break
        
        except TimeoutException:
            print("警告：翻页后等待新页面链接超时，可能已到达最后一页。")
            break
                
        except Exception as e:
            print(f"翻页过程中发生意外错误: {e}")
            break 

finally:
    # --- 5. 结束 ---
    if driver:
        print("\n"+"="*60)
        print("所有页面保存完毕。")
        driver.quit()