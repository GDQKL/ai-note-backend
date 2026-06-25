from sqlalchemy import Column,Integer,String,DateTime, Table,Text,ForeignKey
from app.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

# primary_key=True为主键，index=True允许检索，unique=True唯一，nullable=False不允许为空
# ForeignKey("表名.字段名")为外键约束
# SQLAlchemy 模型（对应数据库表）
class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,index=True)
    username = Column(String(50),unique=True,nullable=False)
    email = Column(String(100),unique=True,nullable=False)
    hashed_password = Column(String(255),nullable=False)
    created_at = Column(DateTime,server_default = func.now())


# 创建关联表 note_tags（中间表）
note_tag_association = Table( #告诉 SQLAlchemy 这是一个中间表，不是独立的模型
    "note_tags", #表名
    Base.metadata, #关联到你的数据库元数据，建表时一起创建
    Column("note_id", Integer, ForeignKey("notes.id"), primary_key=True),#引用笔记表的 id
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True)#引用标签表的 id
)



# SQLAlchemy 模型（对应数据库表）
class Note(Base):
    __tablename__ = "notes"
    # 数据库字段 写法：Column(...)
    id = Column(Integer,primary_key=True,index=True)
    title = Column(String(200),nullable=False)
    content = Column(Text,nullable=False)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    created_at = Column(DateTime,server_default=func.now())
    updated_at = Column(DateTime,server_default=func.now(),onupdate=func.now())

    # 多对多关系：一篇笔记可以有多个标签 # 这不是数据库字段！这是 ORM 关系！
    # ORM 关系	写法：relationship(...)
    tags = relationship("Tag", secondary=note_tag_association, back_populates="notes")# "notes" 不是表名，是 Tag 模型里的属性名。
    #相关知识点 ("Tag"：关联到哪个模型
                # secondary=note_tag_association：通过哪个中间表关联
                # back_populates="notes"：在 Tag 模型中对应的属性名)


# SQLAlchemy 模型（对应数据库表）
class Tag(Base):
    __tablename__="tags"
    id = Column(Integer,primary_key=True,index=True)
    name = Column(String(50),unique=True,nullable=False)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    # 多对多关系：一个标签可以属于多篇笔记
    notes = relationship("Note", secondary=note_tag_association, back_populates="tags")# "tags" 不是表名，是 Note 模型里的属性名。