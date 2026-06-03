from fastapi import APIRouter, Depends, HTTPException, Path
from ..models import Users
from ..database import SessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
from passlib.context import CryptContext
from .auth import get_current_user
from pydantic import BaseModel, Field

router = APIRouter(prefix='/users',
                   tags=['users'])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

user_dependency = Annotated[dict, Depends(get_current_user)]
db_dependency= Annotated[Session, Depends(get_db)]

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

class UserVerification(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6)

@router.get("/get_user", status_code=status.HTTP_200_OK)
async def get_user(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")

    user_data=db.query(Users)\
            .filter(Users.id == user.get('id'))\
            .first()

    return user_data


@router.put("/change_password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(user: user_dependency,
                    db: Annotated[Session, Depends(get_db)],
                    user_verification: UserVerification):

    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")

    user_model = db.query(Users)\
            .filter(Users.id == user.get('id'))\
            .first()

    if not bcrypt_context.verify(user_verification.old_password, user_model.hashed_password):
        raise HTTPException(status_code=401, detail="Error on Password change")

    user_model.hashed_password = bcrypt_context.hash(user_verification.new_password)
    db.commit()

@router.put("/change_phone_number", status_code=status.HTTP_204_NO_CONTENT)
async def change_phone_number(user: user_dependency,
                              db: Annotated[Session, Depends(get_db)],
                              new_phone_number: str):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")

    user_model = db.query(Users) \
        .filter(Users.id == user.get('id')) \
        .first()

    user_model.phone_number = new_phone_number
    db.commit()

