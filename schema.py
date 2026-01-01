from pydantic import BaseModel

class Item(BaseModel):
    name:str
    category:str
    price:float
    
class ItemResponse(Item):
    class Config:
        form_attributes=True