from backend.models import User
from sqlalchemy.orm import Session


def register_user(username, password, db: Session):
    existing_user = (
        db.query(User).filter(User.username == username.strip()).first()
    )
    if existing_user:
        return None

    new_user = User(username=username.strip(), password=password)
    db.add(new_user)
    db.commit()
    return new_user


def authenticate_user(username, password, db: Session):
    user = (
        db.query(User)
        .filter(User.username == username.strip(), User.password == password)
        .first()
    )
    return user


def reset_password(username, new_password, db: Session):
    user = db.query(User).filter(User.username == username.strip()).first()
    if not user:
        return None

    user.password = new_password
    db.commit()
    return user


def change_username(current_username, new_username, db: Session):
    user = (
        db.query(User)
        .filter(User.username == current_username.strip())
        .first()
    )
    if not user or db.query(User).filter(User.username == new_username.strip()).first():
        return None

    user.username = new_username.strip()
    db.commit()
    return user