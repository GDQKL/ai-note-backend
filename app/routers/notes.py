from fastapi import APIRouter,Depends,HTTPException,Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select ,update,delete
from app.database import get_db
from app.models import User,Note,Tag
from app.schemas import NoteCreate,NoteResponse,NoteUpdate, TagResponse
from app.auth import get_current_user
from sqlalchemy import desc
from http import HTTPStatus
from sqlalchemy.orm import joinedload


router = APIRouter(prefix = "/notes",tags = ["笔记"])

# 实现创建添加笔记接口
@router.post("/",response_model=NoteResponse)
async def create_note(
    note:NoteCreate,
    db:AsyncSession=Depends(get_db),
    current_user:User=Depends(get_current_user)
):
    # 如果提供了 tag_ids，先查询并验证标签
    tags = []
    if note.tag_ids:
        query_id = select(Tag).where(Tag.id.in_(note.tag_ids), Tag.user_id == current_user.id)
        result_id = await db.execute(query_id)
        tags = result_id.scalars().all()
        if len(tags) != len(note.tag_ids):
            raise HTTPException(status_code=400, detail="部分标签不存在或不属于当前用户")

    new_note = Note(
        title=note.title,
        content=note.content,
        user_id=current_user.id
    )
    if tags:
        new_note.tags = tags

    db.add(new_note)
    await db.commit()
    await db.refresh(new_note)

    # ⚠️ refresh 后 tags relationship 已过期，任何访问（包括赋值）都会触发同步懒加载
    # 因此绝对不能碰 new_note.tags，直接用本地变量 tags 构建响应
    return NoteResponse(
        id=new_note.id,
        title=new_note.title,
        content=new_note.content,
        user_id=new_note.user_id,
        created_at=new_note.created_at,
        updated_at=new_note.updated_at,
        tags=tags
    )

# 获取所有笔记
@router.get("/",response_model = list[NoteResponse])
async def get_notes(
        skip: int = 0,
        limit: int = 10,
        tag_id:int | None = None,
        keyword: str | None = None,
        db:AsyncSession=Depends(get_db),
        current_user:User=Depends(get_current_user)
):
    
    query = select(Note).where(Note.user_id == current_user.id)

    # 如果传了 tag_id，只查询包含该标签的笔记
    if tag_id:
        # 验证标签属于当前用户
        tag_check = await db.execute(
            select(Tag).where(Tag.id == tag_id, Tag.user_id == current_user.id)
        )
        if tag_check.scalar_one_or_none() is None:
            raise HTTPException(status_code=404, detail="标签不存在")
        
        # 通过中间表筛选
        query = query.join(Note.tags).where(Tag.id == tag_id)

    if keyword:
        query = query.where(
            (Note.title.contains(keyword)) | (Note.content.contains(keyword))
        )


    query = query.order_by(Note.created_at.desc()).options(joinedload(Note.tags))
    query = query.offset(skip).limit(limit)
    # suo_user = (select(Note).where(Note.user_id == current_user.id)
    #                             .order_by(Note.created_at.desc())
    #                             .options(joinedload(Note.tags))# 预加载标签
    #                             .offset(skip)
    #                             .limit(limit)
    #                             )

    result =  await db.execute(query)
    notes = result.scalars().unique().all()  # unique() 去重：joinedload 集合关系会产生重复行
    return [NoteResponse(
        id=note.id,
        title=note.title,
        content=note.content,
        user_id=note.user_id,
        created_at=note.created_at,
        updated_at=note.updated_at,
        tags=note.tags
    )
    for note in notes
    ]

#实现获取单条笔记接口
@router.get("/{note_id}",response_model=NoteResponse)
async def get_note(
    note_id : int,
    db:AsyncSession = Depends(get_db),
    current_user:User = Depends(get_current_user)
):
    query_id = (select(Note).where(Note.id == note_id)
                            .options(joinedload(Note.tags)))
    result_id = await db.execute(query_id)
    note = result_id.unique().scalar_one_or_none()  # unique() 去重：joinedload 集合关系
    if note is None:
        raise HTTPException(status_code=404, detail="笔记不存在")

    if current_user.id != note.user_id:
        raise HTTPException(status_code=403, detail="无权限访问")
    return NoteResponse(
        id=note.id,
        title=note.title,
        content=note.content,
        user_id=note.user_id,
        created_at=note.created_at,
        updated_at=note.updated_at,
        tags=note.tags
    )

@router.put("/{note_id}",response_model=NoteResponse)
async def update_note(
    note_id:int,
    note_data:NoteUpdate,
    db:AsyncSession=Depends(get_db),
    current_user:User=Depends(get_current_user)
):
    query_id = select(Note).where(Note.id == note_id).options(joinedload(Note.tags))
    result_id = await db.execute(query_id)
    note = result_id.unique().scalar_one_or_none()  # unique() 去重：joinedload 集合关系
    if note is None:
        raise HTTPException(status_code=404, detail="笔记不存在")
    if note.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限访问")
    if note_data.title is not None:
        note.title = note_data.title
    if note_data.content is not None:
        note.content = note_data.content

    # 3. 更新标签
    if note_data.tag_ids is not None: # 这不判断的是否上传了note_data.tag_ids
        if note_data.tag_ids: # 这不判断的是上传note_data.tag_ids 是不是空列表
            # 查询新标签，验证属于当前用户
            result_tags = await db.execute(
                select(Tag).where(Tag.id.in_(note_data.tag_ids), Tag.user_id == current_user.id)
            )
            new_tags = result_tags.scalars().all()
            if len(new_tags) != len(note_data.tag_ids):
                raise HTTPException(status_code=400, detail="部分标签不存在或不属于当前用户")
            note.tags = new_tags
        else:
            # 传了空列表 → 移除所有标签
            note.tags = []

    # 在 refresh 前保存 tags 引用
    # ⚠️ refresh 后绝对不能访问 note.tags，否则触发过期关系的同步懒加载
    saved_tags = note.tags

    await db.commit()
    await db.refresh(note)

    return NoteResponse(
        id=note.id,
        title=note.title,
        content=note.content,
        user_id=note.user_id,
        created_at=note.created_at,
        updated_at=note.updated_at,
        tags=saved_tags
    )

@router.delete("/{note_id}")
async def delete_note(
    note_id:int,
    db:AsyncSession=Depends(get_db),
    current_user:User = Depends(get_current_user)
):
    quer_id = select(Note).where(Note.id == note_id)
    result_id =await db.execute(quer_id)
    note = result_id.scalar_one_or_none()
    if note is None:
        raise HTTPException(status_code= 404,detail = "笔记不存在")
    if note.user_id != current_user.id:
        raise HTTPException(status_code= 403,detail = "无权限访问") 
# -----------------------第一种写法-------------------------------
    # noteid = delete(Note).where(Note.id == note_id)
    # await db.execute(noteid)
# ----------------------------------------------------------------

# -----------------------第二种写法-------------------------------
    await db.delete(note)
# ----------------------------------------------------------------  

    await db.commit()
    return Response(status_code=204) #写法二：return Response(status_code=HTTPStatus.NO_CONTENT) from http import HTTPStatus