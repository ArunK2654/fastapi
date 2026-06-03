from fastapi import APIRouter, Depends, HTTPException, Path
from ..models import Todos
from ..database import SessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
from .auth import get_current_user

router = APIRouter(prefix='/admin',
                   tags=['admin'])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

user_dependency = Annotated[dict, Depends(get_current_user)]
db_dependency= Annotated[Session, Depends(get_db)]


@router.get("/todo_admin", status_code=status.HTTP_200_OK)
async def read_all(user: user_dependency, db: db_dependency):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code=401, detail="Authentication failed")

    return db.query(Todos).all()


@router.delete("/remove_todo_admin/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_todo(user: user_dependency,
                      db: Annotated[Session,Depends(get_db)],
                      todo_id: int = Path(gt=0)):

    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code=401, detail="Authentication failed")

    todo_model = db.query(Todos)\
        .filter(Todos.id == todo_id)\
        .first()

    if todo_model is not None:
        db.delete(todo_model)
        db.commit()
    else:
        raise HTTPException(status_code=404, detail="This ToDo ID is not available in database")

