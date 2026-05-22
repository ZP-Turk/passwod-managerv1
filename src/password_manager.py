import bcrypt 
import sqlite3 
import datetime 
import hibp_checker 
import check_pwned
from recommender import recommend_password
from notifier import schedule_notification
from pysqlcipher3 import dbapi2 as sqlite

def get_connection():
    conn = sqlite.connect(DB)
    conn.execute(f"PRAGMA key='{os.environ.get('DB_ENCRYPTION_KEY')}'")
    return conn
  
DB = "passwords.db" 

def init_db():
  conn = sqlite3.connect(DB)
  c = conn.cursor()
  c.execute('''CREATE TABLE IF NOT EXISTS passwords (
    id INTERGER PRIMARY KEY,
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

def add_password(account, password, is_sensitive=False):
  hashed = hash_password(password)
  now = datetime.datetime.now().isoformat()
  days = 90 if is_sensitive else 180
  reminder = (datetime.datetime.now() + datetime.timedelta(days=days)).isoformat()

  conn = sqlite3.connect(DB)
  c = conn.cursor()
  c.execute('''INSERT INTO passwords(account, password_hash, is_sensitive, last_changed, next_reminder) 
              VALUES(?, ?, ?, ?, ?)''',(account, hashed, int(is_sensitive), now, reminder))
  conn.commit()
  conn.closed()
  print(f"Password saved for {account}")

def sign_in(account, password): 
  conn = sqlite3.connect(DB) 
  c = conn.cursor()
  c.execute("SELECT * FROM passwords WHERE account=?",(account,))
  row = c.fetchone()
  conn.close()

  if not row:
    print("Account not found.")
    return 

  stored_hash = row[2]
  is_sensitive = row[3]
  next_reminder = datetime.datetime.fromisoformat(row[5])

  if not verify_password(password, stored_hash):
    print("Incorrect password.") 
    return 

  print(f"Welcome back! Signed into {account}")

  conn = sqlite3.connect(DB) 
  c = conn.cursor()
  c.execute("SELECT password_hash FROM passwords WHERE account=? ORDER BY id DESC LIMIT 10", (account,))
  recent_hashes = [row[0] for row in c.fecthall()]
  conn.close()

  if check_pwned(password):
    print("WARNING: This password was found in a data breach!!!")
    print("Recommended new password:", recommend_password(password, recent_hashes))
    change = input("Would you like to change it now? (yes/no): ")
      
  if change.lower() == "yes":
    new_pass = input("Enter new password: ")
    add_password(account,new_pass, bool(is_sensitive))
    print("Password updated successfully.")

  if datetime.datetime.now() >= next reminder:
    days = "90" if is_sensitive else "180" 
    print(f"REMINDER: It has been {days} days. Please consider changing this password.")
    print("Recommended new password:", recommend_password(password, recently_hashes)) 

if _name_ = "_main_":
  init_db()
  print("1. Add password")
  print("2. Sign in")
  choice = input("Chose: ")

  if choice == "1":
        account = input("Account name: ")
        password = input("Password: ")
        sensitive = input("Is this a sensitive account (bank/work)? (yes/no): ")
        add_password(account, password, sensitive.lower() == "yes")
 
  elif choice == "2":
        account = input("Account name: ")
        password = input("Password: ")
        sign_in(account, password)
    
