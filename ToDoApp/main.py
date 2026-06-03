from fastapi import FastAPI, Request
from .models import Base
from .database import engine
from .routers import auth, todos, admin, users
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()

# it converts Python models → database tables, if they dont exist in db
Base.metadata.create_all(bind=engine)

templates = Jinja2Templates(directory="ToDoApp/templates") # to direct the html template files using jinja

app.mount("/static", StaticFiles(directory="ToDoApp/static"), name='static') # to direct the static files

@app.get("/") # for home page response
def test(request: Request):
    return templates.TemplateResponse("home.html",{"request": request})

@app.get("/healthcheck")
async def health_check():
    return {'Status':'Healthy'}

app.include_router(auth.router) # to include auth api router
app.include_router(todos.router)
app.include_router(admin.router)
app.include_router(users.router)


