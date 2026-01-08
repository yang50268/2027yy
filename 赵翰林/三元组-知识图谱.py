from pyhanlp import HanLP
import re as regex
from neo4j import GraphDatabase
import pandas as pd

# URI examples: "neo4j://localhost", "neo4j+s://xxx.databases.neo4j.io"
URI = "neo4j+s://e67f04cd.databases.neo4j.io"
AUTH = ("neo4j", "H3RoMUnIYe9keSQftmAce5IOtazY5MbJDzzOzqg9dKY")

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.verify_connectivity()


def add_triples(triples):
    with driver.session() as session:
        for (entity1, relation, entity2) in triples:
            # 验证关系类型
            if any(char in relation for char in " <>\"'"):
                raise ValueError(f"Invalid character in relation type: {relation}")

            query = (
                    "MERGE (a:Entity {name: $entity1}) "
                    "MERGE (b:Entity {name: $entity2}) "
                    "MERGE (a)-[r:" + f"`{relation}`" + "]->(b)"
            )
            session.run(query, entity1=entity1, entity2=entity2)


def query_example():
    with driver.session() as session:
        result = session.run("MATCH (a)-[r]->(b) RETURN a.name, r.type, b.name LIMIT 10")
        for record in result:
            print(f"{record['a.name']} --{record['r.type']}--> {record['b.name']}")


def calculate_root_count(sentence_dependency):
    """
    计算句子中 '核心关系' 的数量
    """
    num = 0
    for word in sentence_dependency.iterator():
        if word.DEPREL == "核心关系":
            num += 1
    return num


# 示例文本
# 打开并读取txt文件
with open('output.txt', 'r', encoding='utf-8') as file:
    text = file.read()

# 提取关键词
keywords = HanLP.extractKeyword(text, 10)  # 提取前5个关键词
print(keywords)

# 手动或程序化过滤关键词
# 假设要删除 "删除", "例外" 这两个关键词
keywords_to_remove = ["#", "c", "说", "展开"]
# keywords_to_remove = ["经济", "中国", "-", "中", "工作", "发展"]
filtered_keywords = [keyword for keyword in keywords if keyword not in keywords_to_remove]

print("过滤后的关键词:", filtered_keywords)


# 定义分句函数
def split_sentences(text):
    sentences = regex.split(r'[。！？ ，]', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences


# 分句
sentences = split_sentences(text)


# print("分句结果：", sentences)


# 定义筛选关键句的函数
def filter_key_sentences(sentences, keywords):
    key_sentences = [sentence for sentence in sentences if any(keyword in sentence for keyword in keywords)]
    return key_sentences


# 将句子存储在迭代器内
sentences_iter = iter(sentences)

# 筛选包含关键词的句子
key_sentences = filter_key_sentences(list(sentences_iter), filtered_keywords)
# print("关键句：", key_sentences)

relation_data = []

for sen in key_sentences:
    relation = HanLP.parseDependency(sen)
    # print(relation)
    root_count = calculate_root_count(relation)
    r1 = '0'
    re = '0'
    r2 = '0'
    s = 0
    for word in relation.iterator():
        if s >= root_count:
            break
        if r1 != '0' and re != '0' and r2 != '0':
            relation_data.append((r1, re, r2))
            s += 1
            r1 = '0'
            re = '0'
            r2 = '0'
        if word.DEPREL == "主谓关系":
            r1 = word.LEMMA
        if word.DEPREL == "动宾关系":
            r2 = word.LEMMA
        if word.DEPREL == "核心关系":
            re = word.LEMMA

print(relation_data)


# 检查并清理非法字符
def clean_relation(relation):
    # 移除所有非字母和非汉字字符
    return regex.sub(r'[^a-zA-Z\u4e00-\u9fa5]', '', relation)


cleaned_relation_data = [(clean_relation(e1), clean_relation(re), clean_relation(e2)) for e1, re, e2 in relation_data]
cleaned_relation_data = [(e1, re, e2) for e1, re, e2 in cleaned_relation_data if e1 and re and e2]


# 创建 DataFrame
df = pd.DataFrame(cleaned_relation_data, columns=['entities1', 'relations', 'entities2'])

# 保存为 Excel 文件
df.to_excel('relation_data3.xlsx', index=False)

print("三元组数据已保存为 Excel 文件 'relation_data.xlsx'")

add_triples(cleaned_relation_data)

# 执行查询示例
query_example()

# 关闭驱动
driver.close()
