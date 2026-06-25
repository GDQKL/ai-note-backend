# from fastapi import FastAPI
# from app.routers import users
# from contextlib import asynccontextmanager
# from app.database import engine, Base
# from app.models import User
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from fastapi.openapi.utils import get_openapi

# # 添加认证方案
# security = HTTPBearer()

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # 启动时创建数据库表
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     yield
#     # 关闭时释放资源
#     await engine.dispose()


# # python -m uvicorn app.main:app --reload --port 8000
# #swagger_ui_parameters={"persistAuthorization": True} --
# # --这行配置会让 Swagger 显示 Authorize 按钮，并且保持认证状态。
# app = FastAPI(
#     title="AI 笔记助手",
#     lifespan=lifespan,
#     swagger_ui_parameters={"persistAuthorization": True}
# )
# # 注册路由
# app.include_router(users.router)


# @app.get("/")
# def root():
#     return {"message": "Hello AI Note123"}



# # ===== 添加 Swagger 认证配置 =====
# def custom_openapi():
#     if app.openapi_schema:
#         return app.openapi_schema
#     openapi_schema = get_openapi(
#         title="AI 笔记助手",
#         version="0.1.0",
#         routes=app.routes,
#     )
#     openapi_schema["components"]["securitySchemes"] = {
#         "bearerAuth": {
#             "type": "http",
#             "scheme": "bearer",
#             "bearerFormat": "JWT"
#         }
#     }
#     # 为所有接口添加安全要求（除了 / 和 /users/register）
#     openapi_schema["security"] = [{"bearerAuth": []}]
#     app.openapi_schema = openapi_schema
#     return app.openapi_schema

# app.openapi = custom_openapi

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from app.database import engine, Base
from app.models import User
from app.routers import users,notes,tags


# 读取 Base.metadata 里所有表的信息，然后在数据库里创建这些表。
# create_all()	按照清单，把所有表建到数据库里
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)# create_all()	按照清单，把所有表建到数据库里
    yield
    await engine.dispose()


# # python -m uvicorn app.main:app --reload --port 8000
app = FastAPI(
    title="AI 笔记助手",
    lifespan=lifespan,
    swagger_ui_parameters={"persistAuthorization": True}
)

app.include_router(users.router)
app.include_router(notes.router)
app.include_router(tags.router)

@app.get("/")
def root():
    return {"message": "Hello AI Note123"}

# ===== Swagger 认证配置 =====
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="AI 笔记助手",
        version="0.1.0",
        routes=app.routes,
    )
    openapi_schema["components"] = openapi_schema.get("components", {})
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }
    openapi_schema["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi