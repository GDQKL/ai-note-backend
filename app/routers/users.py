from fastapi import APIRouter, Depends, HTTPException, Header, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt, JWTError
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse, UserLogin
from app.auth import hash_password, verify_password, create_access_token,get_current_user


router = APIRouter(prefix="/users",tags=["用户"])

@router.post("/register",response_model = UserResponse)
async def register(user:UserCreate,db:AsyncSession=Depends(get_db)):
    query_user = select(User).where(User.username == user.username)
    result = await db.execute(query_user)
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    

    result = await db.execute(select(User).where(User.email == user.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="邮箱已被注册")
    
    new_user = User(
        username = user.username,
        email = user.email,
        hashed_password = hash_password(user.password)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return UserResponse(
        id = new_user.id,
        username= new_user.username,
        email = new_user.email,
        created_at = new_user.created_at
    )

@router.post("/login")
async def login(user:UserLogin,db:AsyncSession=Depends(get_db)):
    quit_user = select(User).where(User.username == user.username)
    result = await db.execute(quit_user)
    shu_user = result.scalar_one_or_none()
    if shu_user is None:
        raise HTTPException(status_code=400,detail='用户名不存在')
    user_password = verify_password(user.password,shu_user.hashed_password)
    if not user_password:  
        raise HTTPException(status_code=400,detail='用户密码错误')
    Token = create_access_token(data={"sub": user.username})
    return {
        "access_token": Token,
        "token_type": "bearer"
    }
# ================================================================================
# @router.get("/me", response_model=UserResponse)
# async def get_current_user(
#     authorization: str = Header(...),
#     db: AsyncSession = Depends(get_db)
# ):
#     # 1. 提取 token（去掉 "Bearer " 前缀）
#     if not authorization.startswith("Bearer "):
#         raise HTTPException(status_code=401, detail="无效认证格式")
#     token = authorization.replace("Bearer ", "")
# ================================================================================
# -------------------------------------AI----------------------------------------
@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    return current_user
     