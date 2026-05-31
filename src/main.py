from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from src.password_manager import add_password, init_db, setup_master, login_master, get_accounts, get_connection, get_password

app = FastAPI()

class MasterRequest(BaseModel):
    password: str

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

@app.get("/master/check")
def check_master():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM master")
    count = c.fetchone()[0]
    conn.close()
    return {"exists": count > 0}

@app.post("/master/setup")
def master_setup(request: MasterRequest):
    result = setup_master(request.password)
    return result

@app.post("/master/login")
def master_login(request: MasterRequest):
    result = login_master(request.password)
    return result

@app.post("/passwords/add")
def add(request: PasswordRequest):
    result = add_password(request.account, request.password, request.is_sensitive)
    return result

@app.post("/passwords/signin")
def signin(request: SignInRequest):
    result = sign_in(request.account, request.password, request.change_if_breached, request.new_password)
    return result

@app.get("/passwords/list")
def list_accounts():
    result = get_accounts()
    return result

@app.get("/passwords/get/{account}")
def get_password_for_account(account: str):
    result = get_password(account)
    return result
