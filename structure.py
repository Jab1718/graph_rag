from pydantic import BaseModel, Field
from typing import List, Optional,Type
from google import genai


class Entity(BaseModel):
    name: str = Field(..., description="The name of the entity")
    type: str = Field(..., description="The type of the entity")
class property(BaseModel):
    key: str = Field(..., description="The key of the property")
    value: str = Field(..., description="The value of the property")
class relationship(BaseModel):
    source: str = Field(..., description="The source entity of the relationship")
    target: str = Field(..., description="The target entity of the relationship")
    relationship_type: str = Field(..., description="The type of the relationship")
    properties: Optional[List[property]] = Field(None, description="Additional properties of the relationship")
class knowledge_graph(BaseModel):
    entities: List[Entity] = Field(default_factory=list)
    relationships: List[relationship] = Field(default_factory=list)

class extractor:
    def __init__(self, api_key: str, model:str = "gemini-2.5-flash-lite"):
        self.model = model
        self.client = genai.Client(api_key=api_key)
    def extract(self, text: str, schema: Type[BaseModel]) -> BaseModel:
        system_instruction = """
        You are a professional graph data extractor. Your task is to extract entities and relationships.
        CRITICAL: You must normalize entity names and relationship types to their most common, standard forms to prevent duplicates.
        
        Normalization Rules:
        1. Entity Name Normalization:
           - Coffee beans / ingredients: 'Cà phê Arabica', 'Arabica coffee beans', 'hạt Arabica', 'Arabica' must all be normalized to 'Arabica'.
           - Farms / Locations: 'Nông trại Xanh Organic', 'Xanh Organic Farm', 'Xanh Organic' must all be normalized to 'Xanh Organic'.
           - Cities: 'Thành phố Hồ Chí Minh', 'TP.HCM', 'TP Hồ Chí Minh' -> 'Thành phố Hồ Chí Minh'.
           - Keep names clean: Strip generic prefixes like 'nông trại', 'quán', 'cửa hàng' unless they are part of the official brand name.
        2. Relationship Type Normalization:
           - Use standard UPPERCASE snake_case for relationship types (e.g., 'LOCATED_IN', 'PRODUCES', 'USES_INGREDIENT', 'SERVES', 'BUYS_FROM').
        3. Property Normalization:
           - Ensure property keys are in lowercase snake_case (e.g., 'roast_level', 'origin_country', 'price_vnd').
        4. Avoid Duplicates:
           - If the same entity or relationship appears multiple times in the text with slight variations, always map them to the same name and type to maintain a clean graph structure.
        """
        response = self.client.models.generate_content(
            model=self.model,
            contents=f"Extract entities and relationships from the following text: {text}.",
            config={
                "system_instruction": system_instruction,
                "response_mime_type": "application/json",
                "response_schema": schema.model_json_schema()
            }
        )
        return schema.model_validate_json(response.text)

    
