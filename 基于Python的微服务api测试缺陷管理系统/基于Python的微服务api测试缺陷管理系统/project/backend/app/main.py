from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.database import engine, Base, SessionLocal
from app.models import *
from app.routers import auth, projects, modules, test_cases, executions, defects, statistics
from app.seed import seed_database


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    seed_database()
    yield


app = FastAPI(
    title="API测试缺陷管理系统",
    description="基于Python的微服务API测试缺陷管理系统",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads/attachments", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(modules.router)
app.include_router(test_cases.router)
app.include_router(executions.router)
app.include_router(defects.router)
app.include_router(statistics.router)


@app.get("/")
async def root():
    return {"message": "API测试缺陷管理系统 - 后端服务运行中"}
