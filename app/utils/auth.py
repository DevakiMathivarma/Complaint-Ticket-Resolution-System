# auth utility functions

from datetime import datetime,timedelta
from jose import JWTError,jwt
from passlib.context import CryptContext
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User,UserRole
from app.config import settings


# password hashing

pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")


# oauth2 scheme

oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/auth/login")


# hash password

def hash_password(password:str): 
    return pwd_context.hash(password)


# verify password

def verify_password(plain_password:str,hashed_password:str): 
    return pwd_context.verify(plain_password,hashed_password)


# create access token

def create_access_token(data:dict,expires_delta:timedelta|None=None):
    to_encode=data.copy()
    expire=datetime.utcnow()+(expires_delta if expires_delta else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,settings.SECRET_KEY,algorithm=settings.ALGORITHM)


# decode access token

def decode_access_token(token:str):
    try:
        payload=jwt.decode(token,settings.SECRET_KEY,algorithms=[settings.ALGORITHM])
        email:str=payload.get("sub")
        role:str=payload.get("role")
        if email is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="invalid token")
        return {"email":email,"role":role}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="could not validate credentials")


# get current user

def get_current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(get_db)):
    payload=decode_access_token(token)
    user=db.query(User).filter(User.email==payload["email"]).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="user not found")
    return user


# admin only

def admin_required(current_user:User=Depends(get_current_user)):
    if current_user.role!=UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="admin access required")
    return current_user


# agent only

def agent_required(current_user:User=Depends(get_current_user)):
    if current_user.role!=UserRole.AGENT:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="agent access required")
    return current_user


# customer only

def customer_required(current_user:User=Depends(get_current_user)):
    if current_user.role!=UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="customer access required")
    return current_user


# admin or agent

def admin_or_agent_required(current_user:User=Depends(get_current_user)):
    if current_user.role not in [UserRole.ADMIN,UserRole.AGENT]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="admin or agent access required")
    return current_user


# admin or customer

def admin_or_customer_required(current_user:User=Depends(get_current_user)):
    if current_user.role not in [UserRole.ADMIN,UserRole.CUSTOMER]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="admin or customer access required")
    return current_user


# active user check

def active_user_required(current_user:User=Depends(get_current_user)):
    if hasattr(current_user,"is_active") and not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="inactive user")
    return current_user