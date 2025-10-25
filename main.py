from fastapi import FastAPI , Depends , Header , HTTPException , Request , status
from auth_jwt import encoded_token , decoded_token
from user_accounts import Signup , Login , hash_password , verify_password , Task , TaskCreate
from database import ENGINE , create_table
from sqlmodel import select , Session
import time

app = FastAPI()

@app.middleware("http")
async def log_requests(request : Request , call_next):
    start_time = time.time()

    respone = await call_next(request)
    process_time = time.time() - start_time

    print(f"Request {request.url.path} took {process_time:.2f}s")
    return respone

def get_session():
    with Session(ENGINE) as session:
        yield session

@app.on_event("startup")
def startapp():
    create_table()

def get_current_user(token : str = Header(...)):
    decoded = decoded_token(token)

    if "error" in decoded:
        raise HTTPException(status_code = 401 , detail = "Token Expired or Invalid")
    
    user_id = decoded["Decode Token"]["id"]
    return user_id

@app.post("/signup" , status_code = status.HTTP_201_CREATED)
def signup(user : Signup , session : Session = Depends(get_session)):
    statement = select(Signup).where(Signup.email == user.email)
    existing_user = session.exec(statement).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT , detail="Account Already Exist.")

    user.password = hash_password(user.password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return{"Message" : "User Successfully Created"}

@app.post("/login" , status_code = status.HTTP_200_OK)
def login(user : Login , session : Session = Depends(get_session)):
    query = select(Signup).where(Signup.email == user.email)
    result = session.exec(query).first()

    if not result:  
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND , detail = "Invalid Email or Password!")
    
    if not verify_password(user.password , result.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="Invalid Email or Password!")
    
    token = encoded_token({"id" : result.id , "email" : result.email})
    return{"message" : "Successfully Logged In" , "Token" : token}
    
@app.get("/get_account/{email}" , status_code = status.HTTP_200_OK)
def check_account(email : str , session : Session = Depends(get_session)):
    query = select(Signup).where(Signup.email == email)
    result = session.exec(query).first()
    
    if result:
        return{"Account" : result}

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail = "Not Found!")
    
@app.get("/get_accounts")
def get_accounts(session : Session = Depends(get_session)):
    query = select(Signup)
    result = session.exec(query).all()
    return{"Account" : result}

@app.post("/create_task" , status_code = status.HTTP_201_CREATED)
def create_task(task_data : TaskCreate , session : Session = Depends(get_session) ,  user_id : int = Depends(get_current_user)):
    task = Task(user_task = task_data.user_task , description = task_data.description , user_id = user_id)

    session.add(task)
    session.commit()
    session.refresh(task)

    return{"message" : "Task Successfully Created" , "task" : task}

@app.get("/my_tasks" , status_code = status.HTTP_200_OK)
def get_my_task(session : Session = Depends(get_session) ,  user_id : int = Depends(get_current_user)):
    query = select(Task)
    result = session.exec(query.where(Task.user_id == user_id)).all()
    if not result:
        raise HTTPException(status_code = status.HTTP_404_UNAUTHORIZED , detail = "Task Not Found")
    if result:
        return{"Task" : result}
@app.delete("/task_delete" , status_code=status.HTTP_200_OK)
def task_delete(task_id : int , session : Session = Depends(get_session) , user_id : int = Depends(get_current_user)):
    query = select(Task)
    result = session.exec(query.where(Task.id == task_id)).first()

    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    session.delete(result)
    session.commit()
    return{"message" : "Successfully Task deleted"}

@app.put("/update_task" , status_code=status.HTTP_200_OK)
def update_task(task_id : int , user_task : str = None , description : str = None , session : Session = Depends(get_session) , user_id : int = Depends(get_current_user)):
    query = select(Task)
    result = session.exec(query.where(Task.id == task_id)).first()

    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if result.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    if user_task:
        result.user_task = user_task

    if description:
        result.description = description

    session.commit()
    session.refresh(result)

    return{"message" : "Task Successfully Updated" , "Task" : result}
