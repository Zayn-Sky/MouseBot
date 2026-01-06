#!/usr/bin/env python3
import sys, os, base64, csv

project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_dir)

# 1. 读取CSV文件G列（第7列）的base64值
csv_path = 'data/processed/Tensile_modulus.csv'
row_idx = 13  # 第2行
col_idx = 7  # G列（第7列）
delimiter = ' // '

with open(csv_path) as f:
    b64_str = list(csv.reader(f))[row_idx-1][col_idx-1]

# 2. 创建缓存目录
cache_dir = os.path.join(os.path.dirname(__file__), 'cache')
os.makedirs(cache_dir, exist_ok=True)

# 3. 将base64转换为PNG并保存
from DECIMER import predict_SMILES

smiles_list = []
for i, b64_img in enumerate(b64_str.split(delimiter), 1):
    img_data = base64.b64decode(b64_img.strip())

    # 保存PNG到缓存目录
    png_path = os.path.join(cache_dir, f'row{row_idx}_col{col_idx}_img{i}.png')
    with open(png_path, 'wb') as f:
        f.write(img_data)
    print(f'✓ 图片已保存: {png_path}')

    # 使用DECIMER转换为SMILES
    smiles = predict_SMILES(png_path)
    smiles_list.append(smiles)
    print(f'🎉 转换SMILES: {smiles}')

# 4. 输出结果
result = smiles_list if len(smiles_list) > 1 else smiles_list[0]
print('=' * 40)
print('最终转换结果:', result)