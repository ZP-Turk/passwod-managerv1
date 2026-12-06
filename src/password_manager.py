import bcrypt
import datetime
import psycopg2
import os
from cryptography.fernet import Fernet
from src.hibp_checker import check_pwned
from src.recommender import recommend_password
from src.notifier import schedule_notification

DB = "passwords.db"
ENCRYPTION_KEY = os.environ.get('PASSWORD_ENCRYPTION_KEY')

def get_fernet():
    return Fernet(ENCRYPTION_KEY.encode())

def get_connection():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST'),
        database=os.environ.get('DB_NAME'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD')
    )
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
        password_encrypted TEXT,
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

def encrypt_password(password):
    f = get_fernet()
    return f.encrypt(password.encode()).decode()

def decrypt_password(encrypted):
    f = get_fernet()
    return f.decrypt(encrypted.encode()).decode()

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
    encrypted = encrypt_password(password)
    now = datetime.datetime.now().isoformat()
    days = 90 if is_sensitive else 180
    reminder = (datetime.datetime.now() + datetime.timedelta(days=days)).isoformat()
    conn = get_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO passwords (account, password_hash, password_encrypted, is_sensitive, last_changed, next_reminder)
                VALUES (?, ?, ?, ?, ?, ?)''',
              (account, hashed, encrypted, int(is_sensitive), now, reminder))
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

def get_password(account):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT password_encrypted, password_hash FROM passwords WHERE account=%s", (account,))
    row = c.fetchone()
    conn.close()

    if not row:
        return {"error": "Account not found"}

    encrypted = row[0]
    password_hash = row[1]
    decrypted = decrypt_password(encrypted)
    pwned = check_pwned(decrypted)

    return {
        "account": account,
        "password": decrypted,
        "pwned": pwned
    }
