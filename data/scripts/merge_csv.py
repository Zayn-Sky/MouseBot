import pandas as pd
import glob
import os

def merge_and_deduplicate_csvs(input_pattern, output_file, key_column):
    """
    Args:
        input_pattern: 匹配文件名的模式，例如 "Dielectric ConstantAC*.csv"
        output_file: 输出文件名
        key_column: 用于去重的主键列名，例如 "Polymer ID(PID)"
    """
    
    # 1. 获取所有匹配的 CSV 文件列表
    # glob 能动态获取当前目录下所有符合模式的文件
    all_files = glob.glob(input_pattern)
    
    if not all_files:
        print("未找到符合条件的 CSV 文件，请检查路径或文件名模式。")
        return

    print(f"发现 {len(all_files)} 个文件: {all_files}")

    # 2. 读取所有文件并存入列表
    df_list = []
    for filename in all_files:
        try:
            # 读取 CSV，使用 utf-8 编码（如果报错可尝试 encoding='gbk'）
            df = pd.read_csv(filename, encoding='utf-8')
            df_list.append(df)
            print(f"已读取: {filename} (行数: {len(df)})")
        except Exception as e:
            print(f"读取文件 {filename} 失败: {e}")

    # 3. 合并所有数据
    if not df_list:
        print("没有数据可合并。")
        return
    
    # concat 函数可以自动处理任意数量的 DataFrame
    merged_df = pd.concat(df_list, ignore_index=True)
    total_rows_before = len(merged_df)
    print(f"------\n合并后总行数: {total_rows_before}")

    # 4. 根据 PID 去重
    # subset 参数指定依据哪一列去重
    # keep='first' 表示保留第一次出现的记录，删除后续重复的
    if key_column in merged_df.columns:
        merged_df.drop_duplicates(subset=[key_column], keep='first', inplace=True)
        total_rows_after = len(merged_df)
        duplicates_removed = total_rows_before - total_rows_after
        print(f"去除重复 PID 数据: {duplicates_removed} 条")
        print(f"最终保留有效数据: {total_rows_after} 条")
    else:
        print(f"警告: 在数据中未找到列名 '{key_column}'，无法进行去重操作！")

    # 5. 保存结果
    try:
        # encoding='utf-8-sig' 可以防止 Excel 打开乱码
        merged_df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"------\n成功保存合并文件至: {output_file}")
    except Exception as e:
        print(f"保存文件失败: {e}")

if __name__ == "__main__":
    # 配置区
    
    # 这里的 * 代表通配符，表示匹配所有以 "Dielectric ConstantAC" 开头的csv文件
    # 如果你想合并文件夹下所有的 csv，可以改为 "*.csv"
    INPUT_FILE_PATTERN = 'data/processed/Dielectric ConstantAC*.csv' 
    
    # 输出文件名
    OUTPUT_FILENAME = 'data/processed/merged/Merged_Dielectric_Data.csv'
    
    # 去重的主键列名 (根据你之前提供的数据，表头应该是这个)
    # 如果实际csv中表头不同，请修改这里
    DEDUPLICATE_KEY = 'Polymer ID(PID)' 

    # 执行合并
    merge_and_deduplicate_csvs(INPUT_FILE_PATTERN, OUTPUT_FILENAME, DEDUPLICATE_KEY)