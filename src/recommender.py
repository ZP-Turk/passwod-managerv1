import random 
import string 
import zxcvbn
import src.password_manager 
import verify_password

def recommend_password(previous_password=None, existing_hashes=None):
  characters = string.ascii_letters + string.digits + string.punctuation 
  length = max(len(previous_password), 12) if previous_password else 16 
  while True:
    new_password = ''.join(random.choices(characters,k=length))
    results = zxcvbn.zxcbn(new_password)
    if results['score'] >= 3:
      if existing_hashes and any(verify_password(new_password, h) for h in existing_hases): continue
      print(f"recommended password strength: {results['score']}/4")
      return new_password
