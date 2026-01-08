import pandas as pd
from neo4j import GraphDatabase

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

# 从保存的Excel文件读取三元组数据
def load_triples_from_excel(file_path):
    df = pd.read_excel(file_path)
    triples = df.values.tolist()  # 转换为三元组的列表
    return triples

# 示例文本的处理部分省略（已在你的代码中实现）

# 清理非法字符函数（已在你的代码中实现）

# 读取三元组数据
file_path = 'merged_output.xlsx'  # Excel文件的路径
triples = load_triples_from_excel(file_path)

# 导入数据到Neo4j
add_triples(triples)

print("三元组数据已导入Neo4j数据库")

# 执行查询示例（可选）
def query_example():
    with driver.session() as session:
        result = session.run("MATCH (a)-[r]->(b) RETURN a.name, r.type, b.name LIMIT 10")
        for record in result:
            print(f"{record['a.name']} --{record['r.type']}--> {record['b.name']}")

query_example()

# 关闭驱动
driver.close()
