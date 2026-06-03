from ..routers.todos import get_db, get_current_user
from fastapi import status
from .utils import *


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_read_all(test_todo):
    response=client.get("/todos/todo")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{"title":"Buy Eggs",
        "description":"4 eggs",
        "priority":"5",
        "complete":False,
        "owner_id":1,
        "id":1}]

def test_read_one(test_todo):
    response=client.get("/todos/todo/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"title":"Buy Eggs",
        "description":"4 eggs",
        "priority":"5",
        "complete":False,
        "owner_id":1,
        "id":1}

def test_read_one_authenticated_not_found(test_todo):
    response=client.get("/todos/todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail":"This ToDo ID is not available in database"}

def test_create_todo(test_todo):
    request_data={"title":"New todo",
        "description":"New description",
        "priority":"1",
        "complete":False}
    response=client.post("/todos/create_todo",json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 2).first()
    assert model.title == request_data.get('title')
    assert model.description == request_data.get('description')
    assert model.priority == request_data.get('priority')
    assert model.complete == request_data.get('complete')

def test_update_todo(test_todo):
    request_data={"title":"Change the title",
        "description":"4 eggs",
        "priority":"5",
        "complete":False,}
    response=client.put("/todos/edit_todo/1",json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model.title == "Change the title"

def test_update_todo_not_found(test_todo):
    request_data={"title":"Change the title",
        "description":"4 eggs",
        "priority":"5",
        "complete":False,}
    response=client.put("/todos/edit_todo/999",json=request_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail":"This ToDo ID is not available in database"}


def test_delete_todo(test_todo):
    response=client.delete("/todos/remove_todo/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model is None


def test_delete_todo_not_found(test_todo):
    response=client.delete("/todos/remove_todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail":"This ToDo ID is not available in database"}



