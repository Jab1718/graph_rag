import os
import docx
from dotenv import load_dotenv
from connect import Neo4jConnection, graph_ingestor
from structure import extractor, knowledge_graph
import time

load_dotenv()

def read_docx(file_path):
    doc = docx.Document(file_path)
    full_text = []
    for para in doc.paragraphs:
        full_text.append(para.text)
    return '\n'.join(full_text)

def ingest_data(connector: Neo4jConnection, gemini_extractor: extractor):
    documents = f'{os.getcwd()}/data'
    ingestor = graph_ingestor(connector)
    for filename in os.listdir(documents):
        if filename.endswith('.docx') or filename.endswith('.txt'):
            file_path = os.path.join(documents, filename)
            if filename.endswith('.docx'):
                content = read_docx(file_path)
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            extracted_graph=gemini_extractor.extract(content, knowledge_graph)
            ingestor.ingestor(extracted_graph)
            print(f'Ingested {filename} into Neo4j.')
            time.sleep(5)


if __name__ == "__main__":
    conn = Neo4jConnection(
        uri=os.getenv("NEO4J_URI"),
        user=os.getenv("NEO4J_USERNAME"),
        password=os.getenv("NEO4J_PASSWORD")
    )
    conn.init_database()
    gemini_extractor = extractor(api_key=os.getenv("GEMINI_API_KEY"))
    ingest_data(conn, gemini_extractor)
    conn.close()