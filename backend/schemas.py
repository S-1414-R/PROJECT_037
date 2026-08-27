from pydantic import BaseModel


class UserRegister(BaseModel):
    username: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class PasswordReset(BaseModel):
    username: str
    new_password: str


class UsernameChange(BaseModel):
    current_username: str
    new_username: str


class ProductCreate(BaseModel):
    product_id: str
    product_name: str
    category: str
    cost: float
    min_price: float
    max_price: float


class OptimizeRequest(BaseModel):
    product_id: str
    current_price: float
    competitor_price: float
    inventory: int
    promotion: int
    season: str