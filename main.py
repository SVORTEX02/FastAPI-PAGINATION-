from connection import get_db,create_tables
from fastapi import FastAPI,Depends,Query
from schema import Item,ItemResponse
from sqlalchemy.orm import Session
from models import ItemDb
from typing import List,Dict

from fastapi_pagination import Page
from fastapi_pagination import add_pagination
from fastapi_pagination.ext.sqlalchemy import paginate


app=FastAPI(
    title="QUERY PARAMETERS PRACTICE",
    description="Practice Query Parameters Because using this we are going to apply the concept of paginaiton"
)

add_pagination(app)
@app.get("/",tags=["ITEM"])
def home():
    return {"message":"Welcome To Our Query Parameters Session"}


@app.on_event("startup")
async def startup():
    create_tables()


@app.post("/addItem",tags=["ITEM"])
def add_item_to_db(item:Item,db:Session=Depends(get_db)):
    new_info=ItemDb(**item.model_dump())
    db.add(new_info)
    db.commit()
    db.refresh(new_info)
    return {"message":"Added!!"}


@app.post("/addDictBulk",tags=["ITEM"])
def add_items_bulk(items: Dict[str,Item], db: Session = Depends(get_db)):
    for key, item in items.items():   # note: .items() to loop dict
        new_info = ItemDb(**item.model_dump())
        db.add(new_info)
    db.commit()
    return {"message": f"{len(items)} items added!"}


@app.post("/addBulk", tags=["ITEM"])
def add_items_bulk(items: List[Item], db: Session = Depends(get_db)):
    for item in items:
        new_info = ItemDb(**item.model_dump())
        db.add(new_info)
    db.commit()
    return {"message": f"{len(items)} items added!"}
    
    
@app.get("/viewItems",tags=["ITEM"],response_model=ItemResponse)
def view_item_from_db(id:int=Query(description=" View One Record At a Time",example=1,gt=0),db:Session=Depends(get_db)):
    exist_item=db.query(ItemDb).filter(ItemDb.id==id).first()
    return exist_item

@app.get("/viewAll", response_model=List[ItemResponse])
def view_all_item_from_db(db: Session = Depends(get_db)):
    return db.query(ItemDb).all()


@app.get("/getItemLikeOperator",tags=["ITEM"])
def view_item_using_like_operator(data:str,db:Session=Depends(get_db)):
    db_items=db.query(ItemDb).filter(ItemDb.name.ilike(f"{data}%")).all()
    return db_items


# this works with json list array

# @app.get("/pagination",tags=["PAGINATION_APPLIED"])
# def pagination_apply_on_db_items(page_number:int,page_size:int,db:Session=Depends(get_db)):
#     # OFFSET = start
#     # LIMIT = page_size

#     start=(page_number-1)*(page_size)
#     end=start+page_size
#     return data[start:end]
    
    
# standard way 


@app.get("/pagination", summary="Paginate items",tags=["PAGINATION_APPLIED"])
def pagination_apply_on_db_items(
    page_number: int = Query(1, ge=1, description="Page number, starts from 1"),
    page_size: int = Query(10, ge=1, description="Number of items per page"),
    db: Session = Depends(get_db)
):
    page_number = max(page_number, 1)
    page_size = min(page_size, 50)  

    offset = (page_number - 1) * page_size

    items = (
        db.query(ItemDb)
        .order_by(ItemDb.id)
        .offset(offset)
        .limit(page_size)
        .all()
    )


    total_count = db.query(ItemDb).count()
    total_pages = (total_count + page_size - 1) // page_size  # ceil division

    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_items": total_count,
        "items": items
    }
    

@app.get("/items", response_model=Page[ItemResponse])
def get_items(db: Session = Depends(get_db)):
    return paginate(db, db.query(ItemDb))