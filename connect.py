from neo4j import GraphDatabase
import re


class Neo4jConnection:
    def __init__(self, uri:str, user:str, password:str):
        self.uri = uri
        self.user = user
        self.password = password
        self.driver = None
    def connect(self):
        if not self.driver:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
        return self.driver
    def close(self):
        if self.driver:
            self.driver.close()
            self.driver = None
    def run_query(self, query:str, parameters:dict=None):
        self.connect()
        with self.driver.session() as session:
            result = session.run(query, parameters)
            return list(result)
    def init_database(self):
        constraint_query = """
        CREATE CONSTRAINT unique_entity_name IF NOT EXISTS
        FOR (e:Entities) REQUIRE e.name IS UNIQUE
        """
        self.run_query(constraint_query)
        print("Database initialized with unique constraint on Entities.name")

class graph_retriever:
    def __init__(self, connector: Neo4jConnection):
        self.connector = connector
    def retrieve_graph(self, entity_name: list[str]) -> str:
        query = """ MATCH (start:Entities)
            WHERE start.name IN $names
            MATCH path = (start)-[r*1..2]-(end:Entities)
            RETURN path
            """
        records = self.connector.run_query(query, parameters={"names": entity_name})
        facts = []
        for record in records:
            path = record["path"]
            for relationship in path.relationships:
                source_name = relationship.start_node["name"]
                target_name = relationship.end_node["name"]
                relation_type = relationship.type
                facts.append(f"{source_name} {relation_type} {target_name}")
        return "\n".join(list(set(facts)))

class graph_ingestor:
    def __init__(self, connector: Neo4jConnection):
        self.connector = connector
    def ingestor(self, graph_data):
        for entity in graph_data.entities:
            entity_query = """
            MERGE (e:Entities {name: $name})
            ON CREATE SET e.type = $type
            """
            self.connector.run_query(entity_query, {"name": entity.name, "type": entity.type})
        for relationship in graph_data.relationships:
            clean_type = relationship.relationship_type.strip().upper().replace(" ", "_")
            if not clean_type:
                clean_type = "RELATED_TO"
            property_dicts = {}
            if relationship.properties:
                for prop in relationship.properties:
                    property_dicts[prop.key] = prop.value
            
            relationship_query = f"""
            MERGE (src:Entities {{name: $source}})
            MERGE (tgt:Entities {{name: $target}})
            MERGE (src)-[r:`{clean_type}`]->(tgt)
            SET r = $properties
            """
                
            self.connector.run_query(relationship_query, {
                "source": relationship.source,
                "target": relationship.target,
                "properties": property_dicts
            })
class GraphTools:
    def __init__(self, retriever: graph_retriever):
        self.retriever = retriever

    def search_knowledge_graph(self, names: list[str]) -> str:
        """
        Search the company knowledge graph for relationships, roles, and connections.
        Pass a list of names of entities you want to investigate.
        
        IMPORTANT: You MUST preserve Vietnamese accents (giữ nguyên dấu tiếng Việt đầy đủ) 
        exactly as they appear (e.g. use "Cầu Đất" instead of "Cau Dat", 
        "Espresso Đà Lạt Blend" instead of "Espresso Da Lat Blend"). Do not strip accents.
        """
        return self.retriever.retrieve_graph(names)