import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from collections import Counter
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# 下载nltk stopwords
nltk.download('punkt')
nltk.download('stopwords')

# 加载数据
def load_data(file_path):
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith('.xlsx'):
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format. Please provide a CSV or Excel file.")
    return df

# 预处理文本：去除停用词，词干化等
def preprocess_text(text):
    stop_words = set(stopwords.words('english'))
    tokens = word_tokenize(text.lower())
    filtered_tokens = [word for word in tokens if word.isalnum() and word not in stop_words]
    return ' '.join(filtered_tokens)

# 将三元组合并为一个句子，用于向量化处理
def combine_triples(df):
    df['combined'] = df['entities1'] + ' ' + df['relations'] + ' ' + df['entities2']  # 使用实际列名
    df['combined'] = df['combined'].apply(preprocess_text)
    return df

# 基于TF-IDF进行文本向量化
def vectorize_text(df):
    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(df['combined'])
    return X, vectorizer

# 聚类分析
def cluster_data(X, num_clusters=5):
    kmeans = KMeans(n_clusters=num_clusters, random_state=0)
    kmeans.fit(X)
    return kmeans.labels_

# 提取主体
def extract_themes(df, labels):
    df['cluster'] = labels
    themes = df.groupby('cluster')['entities1'].apply(lambda x: Counter(x).most_common(1)[0][0])
    return pd.DataFrame({'主题': themes})

# 输出结果到Excel或CSV
def output_results(themes, output_path):
    if output_path.endswith('.xlsx'):
        themes.to_excel(output_path, index=False)
    else:
        themes.to_csv(output_path, index=False)  # 默认输出为CSV文件

# 主函数
def main(input_file, output_file, num_clusters=5):
    df = load_data(input_file)
    df = combine_triples(df)
    X, vectorizer = vectorize_text(df)
    labels = cluster_data(X, num_clusters)
    themes = extract_themes(df, labels)
    output_results(themes, output_file)

# 执行
input_file = r'D:\桌面\大创\各数据来源三元组\relation_data(央视网).xlsx'  # 输入文件路径（支持CSV或Excel文件）
output_file = r'D:\桌面\大创\代码部分\聚类提取策略.csv'  # 输出文件路径（请指定扩展名为.csv或.xlsx）
num_clusters = 5  # 聚类数量

main(input_file, output_file, num_clusters)
