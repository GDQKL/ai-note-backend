from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.auth import get_current_user
from app.database import get_db
from app.models import Tag, User
from app.schemas import TagCreate, TagResponse

router = APIRouter(prefix="/tags",tags=["标签"])

@router.post("/",response_model=TagResponse)
async def create_tag(
    tag :TagCreate,
    db:AsyncSession = Depends(get_db),
    current_user :User = Depends(get_current_user)
):
    query_name = select(Tag).where(Tag.name == tag.name,Tag.user_id == current_user.id)
    result_name = await db.execute(query_name)
    tag_name = result_name.scalar_one_or_none()
    if tag_name is not None:
        raise HTTPException(status_code=400,detail="便签已存在")
    
     # 创建标签
    new_tag = Tag(
        name = tag.name,
        user_id= current_user.id
    )
    db.add(new_tag)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="标签名称已存在（全局唯一）")
    await db.refresh(new_tag)
    # 返回标签
    return TagResponse(
        id=new_tag.id,
        name=new_tag.name,
        user_id=new_tag.user_id
    )

@router.get("/",response_model=list[TagResponse])
async def get_tags(
    db:AsyncSession=Depends(get_db),
    current_user:User=Depends(get_current_user)
):
    query_id = select(Tag).where(Tag.user_id == current_user.id).order_by(Tag.id)
    result_id = await db.execute(query_id)
    tag_id = result_id.scalars().all()
    return [TagResponse(
        id = i.id,
        name = i.name,
        user_id = i.user_id
    ) for i in tag_id]

@router.delete("/{tag_id}")
async def delete_tag(
    tag_id :int,
    db:AsyncSession=Depends(get_db),
    current_user:User=Depends(get_current_user)
):
    query_id = select(Tag).where(Tag.id == tag_id)
    result_id = await db.execute(query_id)
    existing_tag = result_id.scalar_one_or_none()
    if existing_tag is None:
        raise HTTPException(status_code=404, detail="标签不存在")
    if existing_tag.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限访问")
    await db.delete(existing_tag)
    await db.commit()
    return Response(status_code=204)