from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.user import User
from app.models.module import Module
from app.models.test_case import TestCase
from app.models.defect import Defect
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/v1/modules", tags=["模块管理"])


class ModuleCreate(BaseModel):
    project_id: int
    name: str
    api_prefix: Optional[str] = None
    manager_id: Optional[int] = None
    remark: Optional[str] = None


class ModuleUpdate(BaseModel):
    name: Optional[str] = None
    api_prefix: Optional[str] = None
    manager_id: Optional[int] = None
    remark: Optional[str] = None
    is_active: Optional[bool] = None


@router.get("")
async def list_modules(
    project_id: Optional[int] = None,
    name: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Module)

    if project_id:
        query = query.filter(Module.project_id == project_id)
    if name:
        query = query.filter(Module.name.contains(name))

    total = query.count()
    modules = query.order_by(Module.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for m in modules:
        case_count = db.query(func.count(TestCase.id)).filter(TestCase.module_id == m.id).scalar()
        defect_count = db.query(func.count(Defect.id)).filter(Defect.module_id == m.id).scalar()
        manager = db.query(User).filter(User.id == m.manager_id).first() if m.manager_id else None
        result.append({
            "id": m.id,
            "project_id": m.project_id,
            "name": m.name,
            "api_prefix": m.api_prefix or "",
            "manager": manager.username if manager else "",
            "manager_id": m.manager_id,
            "case_count": case_count,
            "defect_count": defect_count,
            "is_active": m.is_active,
            "remark": m.remark or "",
            "created_at": m.created_at.strftime("%Y-%m-%d %H:%M:%S") if m.created_at else ""
        })

    return {"total": total, "items": result, "page": page, "page_size": page_size}


@router.post("")
async def create_module(
    module_data: ModuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_module = Module(
        project_id=module_data.project_id,
        name=module_data.name,
        api_prefix=module_data.api_prefix,
        manager_id=module_data.manager_id,
        remark=module_data.remark
    )
    db.add(db_module)
    db.commit()
    db.refresh(db_module)
    return {"id": db_module.id, "name": db_module.name, "message": "模块创建成功"}


@router.put("/{module_id}")
async def update_module(
    module_id: int,
    module_data: ModuleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    module = db.query(Module).filter(Module.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="模块不存在")

    if module_data.name:
        module.name = module_data.name
    if module_data.api_prefix is not None:
        module.api_prefix = module_data.api_prefix
    if module_data.manager_id is not None:
        module.manager_id = module_data.manager_id
    if module_data.remark is not None:
        module.remark = module_data.remark
    if module_data.is_active is not None:
        module.is_active = module_data.is_active

    db.commit()
    return {"message": "模块更新成功"}


@router.delete("/{module_id}")
async def delete_module(
    module_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    module = db.query(Module).filter(Module.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="模块不存在")

    db.delete(module)
    db.commit()
    return {"message": "模块删除成功"}
