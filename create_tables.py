import asyncio
from app.database import engine, Base
from app.models import User  # 确保模型被导入

async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("表创建成功！")

if __name__ == "__main__":
    asyncio.run(create_tables())