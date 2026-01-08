import pandas as pd

# 定义文件路径列表
file_paths = [
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（人民网）.xlsx",
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（省政府网站）.xlsx",
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（微博）.xlsx",
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（微博_全）.xlsx",
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（新华网）.xlsx",
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（央视网）.xlsx",
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（中国储能网）.xlsx",
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（国家能源局）.xlsx",
             r"D:\桌面\大创\各数据来源三元组\新三元组\triples_output（经济参考网）.xlsx"

]

# 遍历文件路径列表
for i, file_path in enumerate(file_paths):
    # 读取Excel文件
    df = pd.read_excel(file_path)

    # 假设第一列为第一列数据
    first_column = df.iloc[:, 0]  # 选择第一列

    # 计算每个文本出现的次数
    top_three = first_column.value_counts().head(3)

    # 输出结果
    print(f"文件 {i + 1} ({file_path}) 主体为：")
    print(top_three)
    print("\n" + "=" * 50 + "\n")
