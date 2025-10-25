from sqlmodel import SQLModel , Field
from pydantic import EmailStr
from passlib.context import CryptContext
from pydantic import BaseModel

pwd_context = CryptContext(schemes = ["bcrypt"] , deprecated = "auto")

def hash_password(password : str):
    plain_password = str(password)
    return pwd_context.hash(plain_password)

def verify_password(plained_password : str , hashed_password : str):
    return pwd_context.verify(plained_password , hashed_password)

class Signup(SQLModel , table = True):
    id : int = Field(default = None , primary_key = True)
    name : str = Field(nullable = False)
    age : int = Field(nullable = False)
    email : EmailStr = Field(unique = True , nullable = False , index = True)
    password : str = Field(nullable = False)


class Login(SQLModel):
    email : EmailStr = Field(nullable = False)
    password : str = Field(nullable = False)

class Task(SQLModel , table = True):
    id : int = Field(default = None , primary_key = True)
    user_task : str = Field(nullable = False)
    description : str = Field(nullable = True)
    user_id : int = Field(foreign_key = "signup.id", nullable = False)


class TaskCreate(BaseModel):
    user_task : str
    description : str | None = None
