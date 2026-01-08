import pandas as pd

# 读取Excel文件中的数据
file_path = r"D:\桌面\大创\各数据来源三元组\relation_data(中国储能网).xlsx"  # 替换为你的Excel文件路径
df = pd.read_excel(file_path)


# 假设第一列为第一列数据
first_column = df.iloc[:, 0]  # 选择第一列

# 计算每个文本出现的次数
top_three = first_column.value_counts().head(3)

# 输出结果
print("第一列中出现次数最多的三个文本及其出现次数：")
print(top_three)
