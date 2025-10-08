from passlib.context import CryptContext
# app/utils/timezone.py
from .time import WIB, to_wib, fmt_wib


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)
