from pyhanlp import HanLP  # 导入HanLP库，用于进行中文自然语言处理，如关键词提取和依存句法分析
import re as regex  # 导入正则表达式模块，用于文本的分句和清理操作
from neo4j import GraphDatabase  # 导入Neo4j的GraphDatabase模块，用于连接和操作Neo4j图数据库
import pandas as pd  # 导入Pandas库，用于数据处理和数据框操作

# 设置Neo4j数据库的连接URI和认证信息
# URI可以是本地地址（如"neo4j://localhost"）或远程地址（如"neo4j+s://xxx.databases.neo4j.io"）
URI = "neo4j+s://e67f04cd.databases.neo4j.io"
AUTH = ("neo4j", "H3RoMUnIYe9keSQftmAce5IOtazY5MbJDzzOzqg9dKY")  # 连接Neo4j数据库所需的用户名和密码

# 使用上下文管理器创建Neo4j驱动，并验证连接是否正常
with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.verify_connectivity()  # 验证连接的有效性，确保能够成功连接到Neo4j数据库

# 定义一个函数，用于向Neo4j数据库中添加三元组（实体1-关系-实体2）
def add_triples(triples):
    with driver.session() as session:  # 创建一个会话，用于与Neo4j数据库进行交互
        for (entity1, relation, entity2) in triples:  # 遍历输入的每一个三元组
            # 检查关系名称中是否包含非法字符，如空格、<、>、"等
            if any(char in relation for char in " <>\"'"):
                raise ValueError(f"Invalid character in relation type: {relation}")  # 如果存在非法字符，抛出异常

            # 构建Cypher查询语句，用于在Neo4j中创建节点和关系
            query = (
                    "MERGE (a:Entity {name: $entity1}) "  # 如果节点a不存在则创建，并设置name属性
                    "MERGE (b:Entity {name: $entity2}) "  # 如果节点b不存在则创建，并设置name属性
                    "MERGE (a)-[r:" + f"`{relation}`" + "]->(b)"  # 创建或合并关系r，关系类型由relation参数指定
            )
            session.run(query, entity1=entity1, entity2=entity2)  # 执行Cypher查询，将实体和关系插入Neo4j中

# 定义一个示例函数，用于查询数据库中的关系并打印输出
def query_example():
    with driver.session() as session:  # 创建一个会话
        result = session.run("MATCH (a)-[r]->(b) RETURN a.name, r.type, b.name LIMIT 10")  # 执行Cypher查询，获取节点和关系
        for record in result:  # 遍历查询结果
            print(f"{record['a.name']} --{record['r.type']}--> {record['b.name']}")  # 打印每条关系的格式：实体1 --关系--> 实体2

# 定义一个函数，用于计算句子中“核心关系”的数量
def calculate_root_count(sentence_dependency):
    """
    计算句子中 '核心关系' 的数量
    """
    num = 0  # 初始化计数器
    for word in sentence_dependency.iterator():  # 遍历句子中的每个词语及其依存关系
        if word.DEPREL == "核心关系":  # 如果该词语的依存关系类型为“核心关系”
            num += 1  # 计数器加1
    return num  # 返回核心关系的数量

# 打开并读取文本文件，将内容存储在变量text中
with open('output.txt', 'r', encoding='utf-8') as file:
    text = file.read()

# 使用HanLP提取文本中的关键词，这里提取前10个关键词
keywords = HanLP.extractKeyword(text, 10)
print(keywords)  # 输出提取的关键词

# 手动或程序化地过滤掉不需要的关键词
# 定义一个关键词移除列表，包含要删除的关键词
keywords_to_remove = ["#", "c", "说", "展开"]
# 根据移除列表过滤掉提取的关键词
filtered_keywords = [keyword for keyword in keywords if keyword not in keywords_to_remove]

print("过滤后的关键词:", filtered_keywords)  # 输出过滤后的关键词

# 定义一个分句函数，用于将文本切分成多个句子
def split_sentences(text):
    sentences = regex.split(r'[。！？ ，]', text)  # 使用正则表达式根据标点符号切分句子
    sentences = [s.strip() for s in sentences if s.strip()]  # 去除每个句子的首尾空白，并过滤掉空字符串
    return sentences  # 返回分句后的句子列表

# 调用分句函数，将文本分割为句子列表
sentences = split_sentences(text)

# 定义一个函数，用于筛选出包含关键词的句子
def filter_key_sentences(sentences, keywords):
    key_sentences = [sentence for sentence in sentences if any(keyword in sentence for keyword in keywords)]  # 筛选包含关键词的句子
    return key_sentences  # 返回包含关键词的句子列表

# 将句子存储在一个迭代器中，便于后续逐个处理
sentences_iter = iter(sentences)

# 筛选出包含关键词的关键句子
key_sentences = filter_key_sentences(list(sentences_iter), filtered_keywords)
# print("关键句：", key_sentences)

# 初始化一个空列表，用于存储从关键句中提取的三元组（关系数据）
relation_data = []

# 遍历每一个关键句，提取其依存关系，并解析为三元组
for sen in key_sentences:
    relation = HanLP.parseDependency(sen)  # 使用HanLP进行依存句法分析
    # print(relation)
    root_count = calculate_root_count(relation)  # 计算该句子中的核心关系数量
    r1 = '0'  # 初始化第一个实体
    re = '0'  # 初始化关系
    r2 = '0'  # 初始化第二个实体
    s = 0  # 初始化计数器，用于控制循环次数
    for word in relation.iterator():  # 遍历句子中的每个词语及其依存关系
        if s >= root_count:  # 如果已处理的核心关系数量达到预期，跳出循环
            break
        if r1 != '0' and re != '0' and r2 != '0':  # 如果所有三元组元素均已初始化
            relation_data.append((r1, re, r2))  # 将三元组添加到关系数据列表中
            s += 1  # 增加已处理的核心关系计数
            r1 = '0'  # 重置第一个实体
            re = '0'  # 重置关系
            r2 = '0'  # 重置第二个实体
        if word.DEPREL == "主谓关系":  # 如果词语的依存关系类型为“主谓关系”
            r1 = word.LEMMA  # 将该词语作为第一个实体
        if word.DEPREL == "动宾关系":  # 如果词语的依存关系类型为“动宾关系”
            r2 = word.LEMMA  # 将该词语作为第二个实体
        if word.DEPREL == "核心关系":  # 如果词语的依存关系类型为“核心关系”
            re = word.LEMMA  # 将该词语作为关系

print(relation_data)  # 输出提取出的关系数据

# 定义一个函数，用于清理关系中的非法字符
def clean_relation(relation):
    # 移除所有非字母和非汉字字符，保留中文汉字和英文字母
    return regex.sub(r'[^a-zA-Z\u4e00-\u9fa5]', '', relation)

# 清理关系数据中的非法字符，并过滤掉空的三元组
cleaned_relation_data = [(clean_relation(e1), clean_relation(re), clean_relation(e2)) for e1, re, e2 in relation_data]
cleaned_relation_data = [(e1, re, e2) for e1, re, e2 in cleaned_relation_data if e1 and re and e2]

# 创建一个Pandas DataFrame，用于存储清理后的三元组数据
df = pd.DataFrame(cleaned_relation_data, columns=['entities1', 'relations', 'entities2'])

# 将DataFrame保存为Excel文件
df.to_excel('relation_data3.xlsx', index=False)

print("三元组数据已保存为 Excel 文件 'relation_data.xlsx'")  # 输出提示信息，表明数据已保存

# 将清理后的关系数据添加到Neo4j数据库中
add_triples(cleaned_relation_data)

# 执行示例查询，输出数据库中前10条关系
query_example()

# 关闭数据库驱动，断开与Neo4j的连接
driver.close()
