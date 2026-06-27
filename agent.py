from google import genai
from google.genai import types
from connect import Neo4jConnection, graph_retriever,GraphTools
import os
from dotenv import load_dotenv
load_dotenv()

conn = Neo4jConnection(uri=os.getenv("NEO4J_URI"), user=os.getenv("NEO4J_USERNAME"), password=os.getenv("NEO4J_PASSWORD"))
retriever = graph_retriever(conn)
tools = GraphTools(retriever)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
response = client.models.generate_content(
    model="gemini-3.1-flash-lite",
    contents=input("Nhập câu hỏi của bạn về mối quan hệ, vai trò, kết nối trong knowledge graph: "),
    config=types.GenerateContentConfig(tools=[tools.search_knowledge_graph])
)

print(response.text)
conn.close()