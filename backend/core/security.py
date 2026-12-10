import os 
import jwt 
from datetime import datetime, timedelta,timezone 
from pwdlib import PasswordHash 
from dotenv import load_dotenv
from pathlib import Path 
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.Users import User 


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR/ ".env")

SECRET_KEY=os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("JWT enviornment variable is not set")



password_hash=PasswordHash.recommended()


def hashed_password(password:str)->str:
    return password_hash.hash(password)


def verify_password(plain_password:str, hashed_password:str)->bool:
    return password_hash.verify(plain_password,hashed_password)





ALGORITHM="HS256"
bearer_schema=HTTPBearer(auto_error=False)
ACCESS_TOKEN_EXPIRES_MINUTES=30


def create_access_token(data: dict) -> str:

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRES_MINUTES
    )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt

def get_current_user(
        credentials:HTTPAuthorizationCredentials=Depends(bearer_schema),
        db:Session=Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated",
            headers={"WWW-Authenticate":"Bearer"}
        )
    token=credentials.credentials

    try:
        payload=jwt.decode(
            token,SECRET_KEY,algorithms=[ALGORITHM]
        )
        user_id=payload.get("sub")

        if not isinstance(user_id,str) or not user_id.isdigit():
            raise HTTPException(status_code=401,
                                detail="Invalid Token",
                                headers={"WWW-Authentication":"Bearer"})
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate":"Bearer"}
        )

    current_user=db.query(User).filter(
        User.user_id==int(user_id)
    ).first()
    

    if current_user is None:
        raise HTTPException(
        status_code=401,
        detail="User not found"
    )
    return current_user