from fastapi import APIRouter, Depends, \
    HTTPException , status, \
    Request # APIRouter- to group api routes together, Depends- for dependency injection
from pydantic import BaseModel, Field # BaseModel- to create request/response schemas, Field - to add data validation rules
from ..models import Users # importing sqlalchemy db models where we have declared user object
from passlib.context import CryptContext # password hashing utility
from typing import Annotated # used to combine type information which is session and metdata
from sqlalchemy.orm import Session # Imports SQLAlchemy Session class. A session is the database interaction object.
from ..database import SessionLocal # SessionLocal is your session factory created using SQLAlchemy.
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer # OAuth2PasswordRequestForm- This class reads login form data, OAuth2PasswordBearer- to check the bearer token in request
from jose import jwt, JWTError # for jwt authentication
from datetime import timedelta, datetime, timezone
from fastapi.templating import Jinja2Templates

# routing
router = APIRouter(prefix='/auth', tags=['auth']) # so that fastapi in main

oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token')

''' 
jwt structure - HEADER.PAYLOAD.SIGNATURE
HEADER - {"alg":"HS256", "typ":"JWT"}
PAYLOAD - {"sub":"name", "username":"id", "role":"admin", "exp":"timestamp"} - contains userdata + metadata
SIGNATURE - payload + SECRET_KEY + algorithm
Actually like this
HMAC_SHA256(
    base64(header) + "." + base64(payload),
    SECRET_KEY
)

For seckret key generation: openssl rand -base64 32
'''

SECRET_KEY = 'ca83869203186257e0f4a27d20a7c866eb80120c1195efbdfa9fe937b97b0deb'
ALGORITHM = 'HS256'

'''
JWT is used for Authentication & Authorization (NOT encryption) and stateless.

without jwt:  Every request → DB lookup → session check
with jwt: No DB needed → token itself has data


User registers
      ↓
Password hashed (bcrypt)
      ↓
Stored in DB
      ↓
User logs in
      ↓
Password verified
      ↓
JWT created
      ↓
Token sent to client
      ↓
Client sends token in future requests
      ↓
Server validates token
      ↓
Access granted
'''

# hashing password in database
# This tells Passlib to use bcrypt & automatically upgrade old hashes if needed
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

# to get db session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

dependency =  Annotated[Session, Depends(get_db)]

templates = Jinja2Templates(directory="ToDoApp/templates")

### Pages ###

@router.get("/login-page")
def render_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/register-page")
def render_register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

### Endpoints ###

def authenticate_user(username: str, password: str, db):
    user = db.query(Users).filter(Users.user_name == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user

def create_access_token(username: str,  user_id: int, role: str, expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id, 'role': role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires})
    print(encode)
    print(jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM))
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(token: Annotated[str ,Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        print(payload)
        username: str = payload.get('sub')
        user_id: str = payload.get('id')
        user_role: str = payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='Could not validate user')
        return {'username': username, 'id': user_id, 'role': user_role}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Could not validate user')




class CreateUserRequest(BaseModel):
    email: str = Field(min_length=3)
    user_name: str  = Field(min_length=3)
    first_name: str  = Field(min_length=1)
    last_name: str  = Field(min_length=1)
    password: str = Field(min_length=3)
    role: str = Field(min_length=3)
    phone_number: str = Field(min_length=10, max_length=10)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str



# api calls
@router.post("/create_user")
async def create_user(db: dependency, create_user_request: CreateUserRequest):
    new_user = Users(
        email = create_user_request.email,
        user_name = create_user_request.user_name,
        first_name = create_user_request.first_name,
        last_name = create_user_request.last_name,
        hashed_password = bcrypt_context.hash(create_user_request.password), # hashing password
        is_active = True,
        role = create_user_request.role,
        phone_number = create_user_request.phone_number
    )
    db.add(new_user)
    db.commit()



@router.post("/token", response_model=TokenResponse)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm,Depends()], db:dependency):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Could not validate user')
    token = create_access_token(user.user_name, user.id, user.role, timedelta(minutes=15))
    return {"access_token": token, "token_type": "Bearer"}



'''
AES - encryption, bcrypt - hashing, JWT -signing

AES + RSA or DH
1. Client connects
2. Server sends SSL certificate + (RSA public key)
3. Client generates AES key
4. Client encrypts AES key using RSA
5. Server decrypts AES key using private key
6. Both now share AES key
7. All further communication uses AES

Total Logic
Step 1: HTTPS handshake → AES key established
Step 2: Request encrypted using AES
Step 3: FastAPI receives request
Step 4: bcrypt verifies password
Step 5: JWT created
Step 6: Response encrypted using AES
'''