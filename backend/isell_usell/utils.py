from pwdlib import PasswordHash

passw_context = PasswordHash.recommended()

def hash_password(password: str):
    hashed_password = passw_context.hash(password)
    return hashed_password

def verify_password(plain_pw: str, hashed_pw: str):
    return passw_context.verify(plain_pw, hashed_pw)