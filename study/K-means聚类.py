import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

# 从Excel导入数据
# 定义Excel文件的路径，将'你的文件路径'替换为实际的文件路径
excel_file = 'D:\桌面\大创\爬虫数据\省级行政区政府网站相关文本（34省份）.txt'  # 请将此处替换为实际的Excel文件路径
# 读取Excel文件中的数据并存储在DataFrame中，df是数据表格
df = pd.read_excel(excel_file)

# 提取每列的特征
# 提取第一列数据，并将其转换为字符串类型，最后转为Python列表存储在entities1中
entities1 = df.iloc[:, 0].astype(str).tolist()
# 提取第二列数据，并将其转换为字符串类型，最后转为Python列表存储在relations中
relations = df.iloc[:, 1].astype(str).tolist()
# 提取第三列数据，并将其转换为字符串类型，最后转为Python列表存储在entities2中
entities2 = df.iloc[:, 2].astype(str).tolist()

# 打印第三列数据，主要用于调试和确认
print(entities2)

# 创建编码器
# 创建一个OneHotEncoder对象，用于将分类数据（如文本）编码为数值形式
# sparse_output=False表示生成一个完整的密集矩阵，而非稀疏矩阵
# handle_unknown='ignore'表示遇到未知分类时忽略它们而非报错
encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')

# 合并所有特征
# 将实体1、关系、实体2三个列表合并成一个大列表
all_features = np.array(entities1 + relations + entities2).reshape(-1, 1)
# 将合并后的列表转换为NumPy数组，并将其形状调整为一列（二维数组）

# 进行编码
# 使用合并后的特征来训练编码器，让编码器学习到所有不同的类别值
encoder.fit(all_features)
# 将实体1列表进行编码，结果存储在encoded_entities1中
encoded_entities1 = encoder.transform(np.array(entities1).reshape(-1, 1))
# 将关系列表进行编码，结果存储在encoded_relations中
encoded_relations = encoder.transform(np.array(relations).reshape(-1, 1))
# 将实体2列表进行编码，结果存储在encoded_entities2中
encoded_entities2 = encoder.transform(np.array(entities2).reshape(-1, 1))

# 合并编码后的特征
# 将编码后的实体1、关系、实体2按照列方向水平合并成一个特征矩阵
features = np.hstack([encoded_entities1, encoded_relations, encoded_entities2])

# 降维：选择 PCA 或 t-SNE
# 设置是否使用PCA降维，如果True则使用PCA，否则使用t-SNE
use_pca = True  # 将 True 改为 False 使用 t-SNE

if use_pca:
    # 使用 PCA 降维
    # 创建一个PCA对象，指定降维到2维
    pca = PCA(n_components=2)
    # 使用PCA对特征矩阵进行降维，结果存储在X_reduced中
    X_reduced = pca.fit_transform(features)
else:
    # 使用 t-SNE 降维
    # 创建一个t-SNE对象，指定降维到2维，并设置随机种子以保证结果可重复
    tsne = TSNE(n_components=2, random_state=0)
    # 使用t-SNE对特征矩阵进行降维，结果存储在X_reduced中
    X_reduced = tsne.fit_transform(features)

# 聚类
# 设置聚类的簇数，这里设置为3个簇
num_clusters = 3  # 设置聚类簇数
# 创建一个KMeans对象，指定聚类为3个簇，并设置随机种子以保证结果可重复
kmeans = KMeans(n_clusters=num_clusters, random_state=0)
# 使用降维后的数据进行聚类，模型会学习如何将数据分为不同的簇
kmeans.fit(X_reduced)
# 获取每个数据点的簇标签，表示每个点属于哪个簇
labels = kmeans.labels_
# 获取每个簇的中心点
centers = kmeans.cluster_centers_

# 找出每个簇的原型三元组
# 定义一个函数，用于找到每个簇中离中心点最近的原型三元组
def find_prototype_triplets(X_reduced, centers, labels):
    prototype_triplets = []
    # 遍历每个簇
    for i in range(len(centers)):
        # 获取属于当前簇的所有点
        cluster_points = X_reduced[labels == i]
        # 计算每个点到簇中心的距离
        distances = np.linalg.norm(cluster_points - centers[i], axis=1)
        # 找到距离最小的点的索引，即最接近簇中心的点
        min_index = np.argmin(distances)
        # 将这个点的索引添加到原型三元组列表中
        prototype_triplets.append(min_index)
    return prototype_triplets

# 输出每个三元组的聚类标签
# 打印每个三元组及其对应的簇标签
print("Triplets and their cluster labels:")
for i, label in enumerate(labels):
    print(f"Triplet {entities1[i]} - {relations[i]} - {entities2[i]} -> Cluster: {label}")

# 打印每个簇的簇中心
# 打印每个簇的中心点坐标
print("\nCluster centers:")
for i, center in enumerate(centers):
    print(f"Cluster {i} center: {center}")

# 找到每个簇的原型三元组
# 调用find_prototype_triplets函数，找到每个簇的原型三元组索引
prototype_indices = find_prototype_triplets(X_reduced, centers, labels)

# 打印每个簇的原型三元组
# 打印每个簇的原型三元组
print("\nPrototype triplets for each cluster:")
for i, index in enumerate(prototype_indices):
    print(f"Cluster {i} prototype: {df.iloc[index].values}")

# 可视化降维后的数据
# 创建一个10x8的图表，用于绘制降维后的数据
plt.figure(figsize=(10, 8))
# 绘制降维后的数据点，颜色根据簇标签分配
scatter = plt.scatter(X_reduced[:, 0], X_reduced[:, 1], c=labels, cmap='viridis', label='Data points')
# 绘制簇的中心点，用红色X标记
plt.scatter(centers[:, 0], centers[:, 1], c='red', marker='X', s=100, label='Cluster centers')
# 添加颜色条，用来表示不同的簇
plt.colorbar(scatter)
# 设置图表标题
plt.title("Clustering of Triplets")
# 设置X轴标签
plt.xlabel("Dimension 1")
# 设置Y轴标签
plt.ylabel("Dimension 2")
# 显示图例
plt.legend()
# 显示图表
plt.show()
