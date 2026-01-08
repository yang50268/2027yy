import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

# 从Excel导入数据
excel_file = 'relation_data.xlsx'  # 请将此处替换为实际的Excel文件路径
df = pd.read_excel(excel_file)

# 提取每列的特征
entities1 = df.iloc[:, 0].astype(str).tolist()
relations = df.iloc[:, 1].astype(str).tolist()
entities2 = df.iloc[:, 2].astype(str).tolist()

print(entities2)

# 创建编码器
encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')

# 合并所有特征
all_features = np.array(entities1 + relations + entities2).reshape(-1, 1)

# 进行编码
encoder.fit(all_features)
encoded_entities1 = encoder.transform(np.array(entities1).reshape(-1, 1))
encoded_relations = encoder.transform(np.array(relations).reshape(-1, 1))
encoded_entities2 = encoder.transform(np.array(entities2).reshape(-1, 1))

# 合并编码后的特征
features = np.hstack([encoded_entities1, encoded_relations, encoded_entities2])

# 降维：选择 PCA 或 t-SNE
use_pca = True  # 将 True 改为 False 使用 t-SNE

if use_pca:
    # 使用 PCA 降维
    pca = PCA(n_components=2)
    X_reduced = pca.fit_transform(features)
else:
    # 使用 t-SNE 降维
    tsne = TSNE(n_components=2, random_state=0)
    X_reduced = tsne.fit_transform(features)

# 聚类
num_clusters = 3  # 设置聚类簇数
kmeans = KMeans(n_clusters=num_clusters, random_state=0)
kmeans.fit(X_reduced)
labels = kmeans.labels_
centers = kmeans.cluster_centers_


# 找出每个簇的原型三元组
def find_prototype_triplets(X_reduced, centers, labels):
    prototype_triplets = []
    for i in range(len(centers)):
        cluster_points = X_reduced[labels == i]
        distances = np.linalg.norm(cluster_points - centers[i], axis=1)
        min_index = np.argmin(distances)
        prototype_triplets.append(min_index)
    return prototype_triplets


# 输出每个三元组的聚类标签
print("Triplets and their cluster labels:")
for i, label in enumerate(labels):
    print(f"Triplet {entities1[i]} - {relations[i]} - {entities2[i]} -> Cluster: {label}")

# 打印每个簇的簇中心
print("\nCluster centers:")
for i, center in enumerate(centers):
    print(f"Cluster {i} center: {center}")

# 找到每个簇的原型三元组
prototype_indices = find_prototype_triplets(X_reduced, centers, labels)

# 打印每个簇的原型三元组
print("\nPrototype triplets for each cluster:")
for i, index in enumerate(prototype_indices):
    print(f"Cluster {i} prototype: {df.iloc[index].values}")

# 可视化降维后的数据
plt.figure(figsize=(10, 8))
scatter = plt.scatter(X_reduced[:, 0], X_reduced[:, 1], c=labels, cmap='viridis', label='Data points')
plt.scatter(centers[:, 0], centers[:, 1], c='red', marker='X', s=100, label='Cluster centers')
plt.colorbar(scatter)
plt.title("Clustering of Triplets")
plt.xlabel("Dimension 1")
plt.ylabel("Dimension 2")
plt.legend()
plt.show()
