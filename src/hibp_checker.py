import hashlib
import requests

def check_pwned(password):
    sha1 = hashlib.sha1(password.encode(), usedforsecurity=False).hexdigest().upper()
    prefix = sha1[:5]
    suffix = sha1[5:]

    try:
        response = requests.get(
            f"https://api.pwnedpasswords.com/range/{prefix}",
            timeout=5
        )
        hashes = response.text.splitlines()
        for line in hashes:
            h, count = line.split(":")
            if h == suffix:
                print(f"Password found in {count} breaches!")
                return True
        return False
    except requests.exceptions.RequestException as e:
        print(f"Could not reach HIBP API: {e}")
        return False
