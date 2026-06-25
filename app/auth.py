from datetime import datetime, timedelta

from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User


pwd_context = CryptContext(schemes=["bcrypt"],deprecated = "auto")

# SECRET_KEY：密钥，用来签名 JWT，防止令牌被伪造。重要：上线前必须改成一个随机字符串。
SECRET_KEY = "your-secret-key-change-this-in-production"
# ALGORITHM：加密算法，HS256 是常用的对称加密算法。
ALGORITHM = "HS256"
# ACCESS_TOKEN_EXPIRE_MINUTES = 120：令牌有效期为 120 分钟，过期后用户需要重新登录。
ACCESS_TOKEN_EXPIRE_MINUTES = 120

def hash_password(password:str):
    """对明文密码进行加密，返回加密后的密文"""
    return pwd_context.hash(password)

def verify_password(plain_password:str,hashed_password:str):
    """验证明文密码是否与加密密码匹配"""
    return pwd_context.verify(plain_password,hashed_password)

def create_access_token(data:dict,expires_delta:timedelta = None):
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now() + expires_delta
    else:
        expire = datetime.now() + timedelta(minutes= ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp":expire})
    encoded_jwt = jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(HTTPBearer(scheme_name="BearerAuth")),
    db: AsyncSession = Depends(get_db)
):
    token = credentials.credentials
# ----------------------------------------------------------------------------------
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401,detail="无效令牌")
    except JWTError: 
        raise HTTPException(status_code=401, detail="无效或过期令牌")  
    quit_user = select(User).where(User.username == username)
    result = await db.execute(quit_user)
    shuju_user = result.scalar_one_or_none()
    if shuju_user is None:
        raise HTTPException(status_code=400,detail="用户不存在")
    return shuju_user


