from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from database import engine, SessionLocal
from models import Base, Product
from schemas import ProductCreate

app = FastAPI(
    title="E-Commerce Product Management API",
    description="CRUD API for managing products using FastAPI and MySQL",
    version="1.0.0"
)


def setup_database():
    inspector = inspect(engine)
    if "products" not in inspector.get_table_names():
        Base.metadata.create_all(bind=engine)
        return

    existing_columns = {column["name"] for column in inspector.get_columns("products")}
    if "quantity" not in existing_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE products ADD COLUMN quantity INT"))


@app.on_event("startup")
def on_startup():
    setup_database()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Home API
@app.get("/")
def home():
    return {"message": "Welcome to E-Commerce Product Management API"}

# Add Product API
@app.post("/products")
def add_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
):
    new_product = Product(
        name=product.name,
        price=product.price,
        quantity=product.quantity
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return {"message": "Product Added Successfully"}
@app.get("/products")
def get_products(db: Session = Depends(get_db)):

    products = db.query(Product).all()

    return products
@app.get("/products/{id}")
def get_product(id: int,
                db: Session = Depends(get_db)):

    product = db.query(Product).filter(
        Product.id == id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product Not Found"
        )

    return product

@app.put("/products/{id}")
def update_product(
        id: int,
        product: ProductCreate,
        db: Session = Depends(get_db)):

    existing_product = db.query(Product).filter(
        Product.id == id
    ).first()

    if not existing_product:
        raise HTTPException(
            status_code=404,
            detail="Product Not Found"
        )

    existing_product.name = product.name
    existing_product.price = product.price
    existing_product.quantity = product.quantity

    db.commit()

    return {
        "message": "Product Updated Successfully"
    }

@app.delete("/products/{id}")
def delete_product(
        id: int,
        db: Session = Depends(get_db)):

    product = db.query(Product).filter(
        Product.id == id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product Not Found"
        )

    db.delete(product)
    db.commit()

    return {
        "message": "Product Deleted Successfully"
    }