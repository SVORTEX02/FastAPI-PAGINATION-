from connection import Base
from sqlalchemy import Integer,Float,String,Column

class ItemDb(Base):
    __tablename__="items"
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(255),nullable=False)
    category=Column(String(255),nullable=False)
    price=Column(Float,nullable=False)