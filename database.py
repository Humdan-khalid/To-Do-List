from sqlmodel import SQLModel , create_engine 
from dotenv import load_dotenv
import os

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

ENGINE = create_engine(DATABASE_URL , echo = True)

def create_table():
    SQLModel.metadata.create_all(ENGINE)
    print("Table Successfully Created")