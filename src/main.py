from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from src.password_manager import add_password, sign_in, init_db
 
app = FastAPI()
 
class PasswordRequest(BaseModel):
    account: str
    password: str
    is_sensitive: bool = False
 
class SignInRequest(BaseModel):
    account: str
    password: str
    change_if_breached: bool = False
    new_password: Optional[str] = None
 
@app.on_event("startup")
def startup():
    init_db()
 
@app.post("/passwords/add")
def add(request: PasswordRequest):
    result = add_password(request.account, request.password, request.is_sensitive)
    return result
 
@app.post("/passwords/signin")
def signin(request: SignInRequest):
    result = sign_in(request.account, request.password, request.change_if_breached, request.new_password)
    return result
