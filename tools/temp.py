# import pandas as pd

# # 读取原始CSV文件
# df = pd.read_csv('output/polymer_density_data.csv')

# # 选择需要保留的列
# columns_to_keep = ['Polymer Name', 'PID', 'CU formula', 'molecular_formula_image']

# # 提取指定的列
# df_filtered = df[columns_to_keep]

# # 保存到新的CSV文件
# df_filtered.to_csv('picture.csv', index=False)

# print("新CSV文件已保存为 'filtered_file.csv'")


import pyautogui as pg

pg.click(159, 14)                     # 先点
pg.click(159, 14)
img = pg.screenshot()                # 再截全屏
img.save('screenshot.png')       # 保存到任意路径