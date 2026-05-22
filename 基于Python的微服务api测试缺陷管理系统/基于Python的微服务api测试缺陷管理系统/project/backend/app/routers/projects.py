from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.models.module import Module
from app.models.defect import Defect
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/v1/projects", tags=["项目管理"])


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    status: str = "进行中"


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


@router.get("")
async def list_projects(
    name: Optional[str] = None,
    status: Optional[str] = None,
    owner: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Project)

    if name:
        query = query.filter(Project.name.contains(name))
    if status and status != "全部状态":
        query = query.filter(Project.status == status)
    if owner:
        query = query.join(User, Project.owner_id == User.id).filter(User.username.contains(owner))
    if start_date:
        query = query.filter(Project.created_at >= start_date)
    if end_date:
        query = query.filter(Project.created_at <= end_date)

    total = query.count()
    projects = query.order_by(Project.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for p in projects:
        module_count = db.query(func.count(Module.id)).filter(Module.project_id == p.id).scalar()
        owner_user = db.query(User).filter(User.id == p.owner_id).first()
        result.append({
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "owner": owner_user.username if owner_user else "",
            "owner_id": p.owner_id,
            "module_count": module_count,
            "status": p.status,
            "created_at": p.created_at.strftime("%Y-%m-%d %H:%M:%S") if p.created_at else ""
        })

    return {"total": total, "items": result, "page": page, "page_size": page_size}


@router.post("")
async def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing = db.query(Project).filter(Project.name == project_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="项目名称已存在")

    db_project = Project(
        name=project_data.name,
        description=project_data.description,
        owner_id=current_user.id,
        status=project_data.status
    )
    db.add(db_project)
    db.flush()

    member = ProjectMember(project_id=db_project.id, user_id=current_user.id)
    db.add(member)
    db.commit()
    db.refresh(db_project)
    return {"id": db_project.id, "name": db_project.name, "message": "项目创建成功"}


@router.get("/{project_id}")
async def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    owner = db.query(User).filter(User.id == project.owner_id).first()
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "owner": owner.username if owner else "",
        "status": project.status,
        "created_at": project.created_at.strftime("%Y-%m-%d %H:%M:%S") if project.created_at else ""
    }


@router.put("/{project_id}")
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if project_data.name:
        project.name = project_data.name
    if project_data.description is not None:
        project.description = project_data.description
    if project_data.status:
        project.status = project_data.status

    project.updated_at = datetime.utcnow()
    db.commit()
    return {"message": "项目更新成功"}


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    db.delete(project)
    db.commit()
    return {"message": "项目删除成功"}
