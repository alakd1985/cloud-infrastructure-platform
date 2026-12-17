
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.src.api.webhook_routes import router as webhook_router
from app.src.database.repositories.item_repository import ItemRepository


class Item(BaseModel):
    name: str
    description: str


app = FastAPI(
    title="Cloud Infrastructure Platform",
    description="Cloud-native infrastructure demonstration API",
    version="1.0.0",
)

# Connect the API to PostgreSQL through the repository.
item_repository = ItemRepository()

# Register Stripe webhook routes.
app.include_router(webhook_router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/")
def root():
    return {
        "application": "Cloud Infrastructure Platform",
        "version": "1.0.0",
        "description": "Cloud-native infrastructure platform",
    }


def serialize_item(item):
    """Convert a database item into an API response."""
    return {
        "id": item.id,
        "name": item.name,
        "description": item.description,
    }


@app.post("/items", status_code=201)
def create_item(item: Item):
    new_item = item_repository.create(
        name=item.name,
        description=item.description,
    )
    return serialize_item(new_item)


@app.get("/items")
def get_items():
    items = item_repository.get_all()
    return [serialize_item(item) for item in items]


@app.get("/items/{item_id}")
def get_item(item_id: int):
    item = item_repository.get_by_id(item_id)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Item not found",
        )

    return serialize_item(item)


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    deleted = item_repository.delete(item_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Item not found",
        )

    return {"message": "Item deleted successfully"}


@app.put("/items/{item_id}")
def update_item(item_id: int, updated_item: Item):
    item = item_repository.update(
        item_id=item_id,
        name=updated_item.name,
        description=updated_item.description,
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Item not found",
        )

    return serialize_item(item)
