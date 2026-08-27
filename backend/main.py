from backend.auth import (
    authenticate_user,
    change_username,
    register_user,
    reset_password,
)
from backend.catalog import FRUIT_CATALOG, market_details
from backend.database import Base, engine, get_db
from backend.models import Product
from backend.optimizer import optimize_price
from backend.schemas import (
    OptimizeRequest,
    PasswordReset,
    ProductCreate,
    UserLogin,
    UserRegister,
    UsernameChange,
)
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)


def seed_fruit_catalog():
    db = next(get_db())
    try:
        for item in FRUIT_CATALOG:
            existing = (
                db.query(Product)
                .filter(Product.product_id == item["product_id"])
                .first()
            )
            if not existing:
                db.add(
                    Product(
                        product_id=item["product_id"],
                        product_name=item["product_name"],
                        category=item["category"],
                        cost=item["cost"],
                        min_price=item["min_price"],
                        max_price=item["max_price"],
                    )
                )
        db.commit()
    finally:
        db.close()


seed_fruit_catalog()

app = FastAPI(title="Dynamic Retail Price Optimization API")


@app.get("/")
def home():
    return {"message": "Retail Price Optimization API Running"}


@app.post("/register")
def register(user: UserRegister, db: Session = Depends(get_db)):
    new_user = register_user(user.username, user.password, db)
    if not new_user:
        raise HTTPException(
            status_code=400, detail="Username already exists"
        )
    return {"message": "Registration successful"}


@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    existing_user = authenticate_user(user.username, user.password, db)
    if not existing_user:
        raise HTTPException(
            status_code=401, detail="Invalid username or password"
        )
    return {
        "message": "Login successful",
        "username": existing_user.username,
    }


@app.post("/reset-password")
def reset_user_password(
    request: PasswordReset, db: Session = Depends(get_db)
):
    if len(request.new_password) < 4:
        raise HTTPException(
            status_code=400,
            detail="Password must contain at least 4 characters",
        )
    user = reset_password(
        request.username.strip(), request.new_password, db
    )
    if not user:
        raise HTTPException(status_code=404, detail="Username not found")
    return {"message": "Password changed successfully"}


@app.post("/change-username")
def change_user_name(
    request: UsernameChange, db: Session = Depends(get_db)
):
    user = change_username(
        request.current_username, request.new_username, db
    )
    if not user:
        raise HTTPException(
            status_code=400,
            detail="Current username was not found or new username is already in use",
        )
    return {
        "message": "Username changed successfully",
        "username": user.username,
    }


@app.post("/products")
def add_product(
    product: ProductCreate, db: Session = Depends(get_db)
):
    product_id = product.product_id.strip()
    product_name = product.product_name.strip()
    category = product.category.strip()

    if not product_id or not product_name or not category:
        raise HTTPException(
            status_code=400,
            detail="Product ID, product name, and category are required",
        )

    if product.cost <= 0:
        raise HTTPException(
            status_code=400,
            detail="Cost price must be greater than zero",
        )

    if product.cost > product.max_price:
        raise HTTPException(
            status_code=400,
            detail="Cost price cannot be greater than maximum price",
        )

    if product.min_price <= 0 or product.max_price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Minimum and maximum prices must be greater than zero",
        )

    if product.min_price > product.max_price:
        raise HTTPException(
            status_code=400,
            detail="Minimum price cannot be greater than maximum price",
        )

    normalized_product_id = product_id.lower()

    existing = (
        db.query(Product)
        .filter(func.lower(Product.product_id) == normalized_product_id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=400,
            detail="This product ID already exists. Please use a unique product ID.",
        )

    new_product = Product(
        product_id=product_id,
        product_name=product_name,
        category=category,
        cost=product.cost,
        min_price=product.min_price,
        max_price=product.max_price,
    )

    db.add(new_product)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="This product already exists. Use a different product ID.",
        )

    return {"message": "Product added successfully"}


@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    output = []
    for product in products:
        m_details = market_details(
            product.product_name,
            product.category,
            product.min_price,
            product.max_price,
        )
        output.append({
            "id": product.id,
            "product_id": product.product_id,
            "product_name": product.product_name,
            "category": product.category,
            "cost": product.cost,
            "min_price": product.min_price,
            "max_price": product.max_price,
            **m_details,
        })
    return output


@app.delete("/products/{product_id}")
def delete_product(product_id: str, db: Session = Depends(get_db)):
    product = (
        db.query(Product)
        .filter(Product.product_id == product_id.strip())
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully"}


@app.post("/optimize")
def optimize(
    request: OptimizeRequest, db: Session = Depends(get_db)
):
    product = (
        db.query(Product)
        .filter(Product.product_id == request.product_id)
        .first()
    )

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    result = optimize_price(
        product=product,
        current_price=request.current_price,
        competitor_price=request.competitor_price,
        inventory=request.inventory,
        promotion=request.promotion,
        season=request.season,
    )

    if not result:
        raise HTTPException(
            status_code=400, detail="No valid price found for optimization"
        )

    return result