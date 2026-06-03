from fastapi import APIRouter, Depends, HTTPException, Path, status, Request
from ..models import Todos
from ..database import engine, SessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
from pydantic import BaseModel, Field
from .auth import get_current_user
from starlette.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="ToDoApp/templates")

router = APIRouter(
    prefix='/todos',
    tags=['todos']
)

# it prevents connection leaks. it's a fastapi dependency
def get_db():
    db = SessionLocal() # SQLAlchemy gets a database connection from the connection pool.
    try:
        yield db # opens the session, resource cleanup
    finally:
        db.close() # return the used session back to the pool

user_dependency = Annotated[dict, Depends(get_current_user)]
db_dependency = Annotated[Session, Depends(get_db)]

class TodoRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int =  Field(ge=0, le=10)
    complete: bool = Field(default=False)



''' 
    It created database session using get_db function and give it as db.
    Session is the object that allows to run database queries.
    Depends is the Dependency Injection that runs get_db and passes it as db = det_db()
    Annotate is to combine type information + metadata
'''

def redirect_to_login():
    redirect_response = RedirectResponse(url="/auth/login-page", status_code=status.HTTP_302_FOUND)
    redirect_response.delete_cookie(key="access_token")
    return redirect_response


### Pages ###
@router.get("/todo-page")
async def render_todo_page(request: Request, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get('access_token'))
        if user is None:
            return redirect_to_login()
        todos = db.query(Todos).filter(Todos.owner_id == user.get('id')).all()
        return templates.TemplateResponse("todo.html",{"request": request, "todos": todos, "user": user})
    except:
        return redirect_to_login()

@router.get("/add-todo-page")
async def render_todo_page(request: Request):
    try:
        user = await get_current_user(request.cookies.get('access_token'))
        if user is None:
            return redirect_to_login()

        return templates.TemplateResponse("add-todo.html",{"request": request, "user": user})
    except:
        return redirect_to_login()

@router.get("/edit-todo-page/{todo_id}")
async def render_edit_todo_page(request: Request, todo_id: int, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get('access_token'))

        if user is None:
            return redirect_to_login()

        todo = db.query(Todos).filter(Todos.id == todo_id).first()

        return templates.TemplateResponse("edit-todo.html", {"request": request, "todo": todo, "user": user})

    except:
        return redirect_to_login()


### Endpoints ###
@router.get("/todo", status_code=status.HTTP_200_OK)
async def read_all(user: user_dependency,
                   db: Annotated[Session, Depends(get_db)]): # Dependency Injection

    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")

    return db.query(Todos).filter(Todos.owner_id == user.get('id')).all()


@router.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
async def read_by_id(user: user_dependency,
                     db: Annotated[Session, Depends(get_db)],
                     todo_id: int = Path(gt=0)):

    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")

    todo_model = (db.query(Todos)
                  .filter(Todos.id == todo_id)\
                  .filter(Todos.owner_id == user.get('id'))\
                  .first())
    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=404, detail="This ToDo ID is not available in database")


@router.post("/create_todo", status_code=status.HTTP_201_CREATED)
async def create_todo(user: user_dependency,
                      db: Annotated[Session, Depends(get_db)],
                      todo_request: TodoRequest):

    print('User', user)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")

    todo_model = Todos(**todo_request.model_dump(), owner_id = user.get('id') )
    db.add(todo_model)
    db.commit()


@router.put("/edit_todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def edit_todo(user: user_dependency,
                    db: Annotated[Session, Depends(get_db)],
                    todo_request: TodoRequest,
                    todo_id: int = Path(gt=0)):

    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")

    todo_model = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get('id'))\
        .first()

    if todo_model is not None:
        todo_model.title = todo_request.title
        todo_model.description = todo_request.description
        todo_model.priority = todo_request.priority
        todo_model.complete = todo_request.complete
        db.commit()
    else:
        raise HTTPException(status_code=404, detail="This ToDo ID is not available in database")


@router.delete("/remove_todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_todo(user: user_dependency,
                      db: Annotated[Session,Depends(get_db)],
                      todo_id: int = Path(gt=0)):

    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")

    todo_model = db.query(Todos)\
        .filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get('id'))\
        .first()

    if todo_model is not None:
        db.delete(todo_model)
        db.commit()
    else:
        raise HTTPException(status_code=404, detail="This ToDo ID is not available in database")

