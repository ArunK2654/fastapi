from .utils import *
from ..routers.users import get_db, get_current_user
from fastapi import status
from ..models import Todos

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_return_user(test_user):
    response = client.get("/users/get_user")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()['user_name'] == 'test'
    assert response.json()['email'] == 'test@test.com'
    assert response.json()['first_name'] == 'test'
    assert response.json()['last_name'] == 'user'
    assert response.json()['phone_number'] == '9999933333'


def test_change_password_success(test_user):
    response = client.put("/users/change_password", json={
        "old_password":"test",
        "new_password":"newtest"
    })
    assert response.status_code == status.HTTP_204_NO_CONTENT

def test_change_password_invalid_current_password(test_user):
    response = client.put("/users/change_password", json={
        "old_password":"wrong",
        "new_password":"newtest"
    })
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {"detail":"Error on Password change"}


def test_change_phone_number_success(test_user):
    response = client.put("/users/change_phone_number?new_phone_number=9834567890")
    assert response.status_code == status.HTTP_204_NO_CONTENT

