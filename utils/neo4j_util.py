from py2neo import Node, Relationship, Graph, NodeMatcher, RelationshipMatcher  # 导入我们需要的头文件
import json
from neo4j import GraphDatabase
from neo4j import GraphDatabase, Query

NEO4J_URL = "bolt://49.52.27.15:7687"
NEO4J_USERNAME = 'neo4j'
NEO4J_PASSWORD = 'table666'

driver = GraphDatabase.driver(NEO4J_URL, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
driver.verify_connectivity()
print("Connection established.")


def execute_cypher(cypher):
    try:
        with driver.session() as session:
            records = session.run(Query(cypher, timeout=10.0))
            results = [result.data() for result in records]
    except Exception as e:
        print(e)
        results = []

    return results


if __name__ == "__main__":
    cypher = "MATCH (q:ENTITY {name: '乙夜[日本军优]'})-[:Relationship {name: '职业'}]->(p) RETURN DISTINCT p.name"

    print(execute_cypher(cypher))
    pass
