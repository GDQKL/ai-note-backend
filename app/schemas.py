from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict

#以下class+类名(BaseModel): 是 Pydantic 模型（对应 API 请求/响应）

# UserCreate：用于用户注册请求（包含 username、email、password）
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

# UserLogin：用于登录用户信息（包含 username、password）
class UserLogin(BaseModel):
    username:str
    password:str


# UserResponse：用于返回用户信息（包含 id、username、email、created_at）
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    created_at: datetime



# -----------------------------------------------------------------
# 创建笔记时接收的数据（title, content）
class NoteCreate(BaseModel):
    title:str 
    content: str
    tag_ids: list[int] = []  # 可选，创建时关联的标签 ID 列表

# 更新笔记时接收的数据（title, content 可选）
class NoteUpdate(BaseModel):
    title:str | None = None 
    content:str | None = None
    tag_ids: list[int] | None = None  # 新增：可选，传入新的标签列表 

# # 返回笔记时的数据结构（id, title, content, user_id, created_at, updated_at）
# class NoteResponse(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id:int
#     title:str
#     content:str
#     user_id : int
#     created_at:datetime
#     updated_at:datetime
#     tags: list[TagResponse] = []  # 新增：关联的标签列表，默认为空

# -----------------------------------------------------------------
# 创建标签时接收 name
class TagCreate(BaseModel):
    name:str

# 返回标签时包含 id, name, user_id
class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int
    name:str
    user_id:int

# 返回笔记时的数据结构（id, title, content, user_id, created_at, updated_at）
class NoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int
    title:str
    content:str
    user_id : int
    created_at:datetime
    updated_at:datetime
    tags: list[TagResponse] = []  # 新增：关联的标签列表，默认为空

# 注意：TagResponse 必须在 NoteResponse 之前定义，否则会报错。--
#   --因为 定义这个字段tags: list[TagResponse] = [] TagResponse这个类还没出现代码会报错--
#   -- 找不到TagResponse这个类
# Pydantic 的字段类型必须已经定义，SQLAlchemy 的 relationship("Tag") 可以用字符串延迟解析。--
#   --所以你在 schemas.py 里必须把 TagResponse 放在 NoteResponse 之前。