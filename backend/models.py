from backend.database import Base
from sqlalchemy import Column, Float, Integer, String


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    product_id = Column(String, unique=True)
    product_name = Column(String)
    category = Column(String)
    cost = Column(Float)
    min_price = Column(Float)
    max_price = Column(Float)