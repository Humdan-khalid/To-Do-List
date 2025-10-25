from jose import jwt , ExpiredSignatureError
from datetime import timedelta , timezone , datetime
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

def encoded_token(user_data : dict , expire_time : timedelta = timedelta(minutes = 20)):
    payload = user_data.copy()
    payload["exp"] = datetime.now(timezone.utc) + expire_time
    token = jwt.encode(payload , SECRET_KEY , algorithm = ALGORITHM)
    return{"Token Generated" : token}

def decoded_token(token : str):
    try:
        dec_token = jwt.decode(token , SECRET_KEY , algorithms = [ALGORITHM])
        return{f"Decode Token" : dec_token}
    except ExpiredSignatureError:
        return{"error" : "Token Expired!"}
