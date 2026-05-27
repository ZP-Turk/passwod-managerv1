import bcrypt
import datetime
import os
from pysqlcipher3 import dbapi2 as sqlite
from src.hibp_checker import check_pwned
from src.recommender import recommend_password
from src.notifier import schedule_notification

DB = "passwords.db"

def get_connection():
    conn = sqlite.connect(DB)
    conn.execute(f"PRAGMA key='{os.environ.get('DB_ENCRYPTION_KEY')}'")
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS master (
        id INTEGER PRIMARY KEY,
        password_hash TEXT NOT NULL
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS passwords (
        id INTEGER PRIMARY KEY,
        account TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        is_sensitive INTEGER DEFAULT 0,
        last_changed TEXT,
        next_reminder TEXT
    )''')
    conn.commit()
    conn.close()

def hash_password(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode(), salt).decode()

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())

def setup_master(password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM master")
    existing = c.fetchone()
    conn.close()

    if existing:
        return {"error": "Master password already set up"}

    hashed = hash_password(password)
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO master (password_hash) VALUES (?)", (hashed,))
    conn.commit()
    conn.close()
    return {"message": "Master password set up successfully"}

def login_master(password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT password_hash FROM master")
    row = c.fetchone()
    conn.close()

    if not row:
        return {"error": "No master password set up. Please set up first."}

    if not verify_password(password, row[0]):
        return {"error": "Incorrect master password"}

    return {"message": "Master login successful"}

def add_password(account, password, is_sensitive=False):
    hashed = hash_password(password)
    now = datetime.datetime.now().isoformat()
    days = 90 if is_sensitive else 180
    reminder = (datetime.datetime.now() + datetime.timedelta(days=days)).isoformat()
    conn = get_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO passwords (account, password_hash, is_sensitive, last_changed, next_reminder)
                VALUES (?, ?, ?, ?, ?)''',
              (account, hashed, int(is_sensitive), now, reminder))
    conn.commit()
    conn.close()
    return {"message": f"Password saved for {account}"}

def get_accounts():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT account FROM passwords")
    rows = c.fetchall()
    conn.close()
    return {"accounts": [row[0] for row in rows]}

def sign_in(account, password, change_if_breached=False, new_password=None):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM passwords WHERE account=?", (account,))
    row = c.fetchone()
    conn.close()

    if not row:
        return {"error": "Account not found"}

    stored_hash = row[2]
    is_sensitive = row[3]
    next_reminder = datetime.datetime.fromisoformat(row[5])

    if not verify_password(password, stored_hash):
        return {"error": "Incorrect password"}

    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT password_hash FROM passwords WHERE account=? ORDER BY id DESC LIMIT 10", (account,))
    recent_hashes = [r[0] for r in c.fetchall()]
    conn.close()

    response = {"message": f"Welcome back! Signed into {account}"}

    breached = check_pwned(password)
    if breached:
        response["breach_warning"] = "This password was found in a data breach!"
        response["recommended_password"] = recommend_password(password, recent_hashes)
        if change_if_breached and new_password:
            add_password(account, new_password, bool(is_sensitive))
            response["password_updated"] = True

    if datetime.datetime.now() >= next_reminder:
        days = "90" if is_sensitive else "180"
        response["reminder"] = f"It has been {days} days. Please consider changing this password."
        if "recommended_password" not in response:
            response["recommended_password"] = recommend_password(password, recent_hashes)

    return response
