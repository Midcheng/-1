from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import os

from app.database import get_db
from app.models.user import User
from app.models.defect import Defect, DefectComment, DefectAttachment
from app.models.module import Module
from app.models.project import Project
from app.models.test_case import TestCase
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/v1/defects", tags=["缺陷管理"])

# Status transition rules
STATUS_TRANSITIONS = {
    "新建": ["已分配", "已关闭"],
    "已分配": ["处理中", "新建"],
    "处理中": ["待验证", "已分配"],
    "待验证": ["已关闭", "重新打开"],
    "已关闭": ["重新打开"],
    "重新打开": ["已分配"],
}


class DefectCreate(BaseModel):
    title: str
    description: Optional[str] = None
    severity: str
    priority: str
    project_id: int
    module_id: Optional[int] = None
    assignee_id: Optional[int] = None
    related_case_id: Optional[int] = None
    related_execution_id: Optional[int] = None
    related_api: Optional[str] = None
    tags: Optional[str] = None


class DefectStatusUpdate(BaseModel):
    new_status: str
    assignee_id: Optional[int] = None
    comment: Optional[str] = None
    fix_version: Optional[str] = None


class DefectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[str] = None
    priority: Optional[str] = None
    assignee_id: Optional[int] = None
    tags: Optional[str] = None


class CommentCreate(BaseModel):
    content: str


@router.get("")
async def list_defects(
    project_id: Optional[int] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    status: Optional[str] = None,
    assignee_id: Optional[int] = None,
    keyword: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Defect)

    if project_id:
        query = query.filter(Defect.project_id == project_id)
    if severity and severity != "请选择严重程度":
        query = query.filter(Defect.severity == severity)
    if priority and priority != "请选择优先级":
        query = query.filter(Defect.priority == priority)
    if status and status != "全部状态":
        query = query.filter(Defect.status == status)
    if assignee_id:
        query = query.filter(Defect.assignee_id == assignee_id)
    if keyword:
        query = query.filter(
            (Defect.title.contains(keyword)) | (Defect.defect_no.contains(keyword))
        )

    total = query.count()
    defects = query.order_by(Defect.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for d in defects:
        module = db.query(Module).filter(Module.id == d.module_id).first() if d.module_id else None
        assignee = db.query(User).filter(User.id == d.assignee_id).first() if d.assignee_id else None
        result.append({
            "id": d.id,
            "defect_no": d.defect_no,
            "title": d.title,
            "severity": d.severity,
            "priority": d.priority,
            "status": d.status,
            "project_id": d.project_id,
            "module_id": d.module_id,
            "module_name": module.name if module else "",
            "assignee": assignee.username if assignee else "",
            "assignee_id": d.assignee_id,
            "created_at": d.created_at.strftime("%Y-%m-%d %H:%M:%S") if d.created_at else ""
        })

    return {"total": total, "items": result, "page": page, "page_size": page_size}


@router.get("/stats")
async def get_defect_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get defect statistics for dashboard"""
    total = db.query(func.count(Defect.id)).scalar()
    new_count = db.query(func.count(Defect.id)).filter(Defect.status == "新建").scalar()
    processing = db.query(func.count(Defect.id)).filter(Defect.status.in_(["已分配", "处理中"])).scalar()
    pending = db.query(func.count(Defect.id)).filter(Defect.status == "待验证").scalar()
    closed = db.query(func.count(Defect.id)).filter(Defect.status == "已关闭").scalar()

    return {
        "total": total,
        "new": new_count,
        "processing": processing,
        "pending_verification": pending,
        "closed": closed
    }


@router.post("")
async def create_defect(
    defect_data: DefectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Generate defect number
    today = datetime.now().strftime("%Y%m%d")
    last = db.query(Defect).filter(Defect.defect_no.like(f"BUG-{today}%")).order_by(Defect.defect_no.desc()).first()
    if last:
        last_num = int(last.defect_no.split("-")[-1])
        defect_no = f"BUG-{today}-{str(last_num + 1).zfill(3)}"
    else:
        defect_no = f"BUG-{today}-001"

    db_defect = Defect(
        defect_no=defect_no,
        title=defect_data.title,
        description=defect_data.description,
        severity=defect_data.severity,
        priority=defect_data.priority,
        project_id=defect_data.project_id,
        module_id=defect_data.module_id,
        submitter_id=current_user.id,
        assignee_id=defect_data.assignee_id,
        related_case_id=defect_data.related_case_id,
        related_execution_id=defect_data.related_execution_id,
        related_api=defect_data.related_api,
        tags=defect_data.tags,
        status="新建"
    )
    db.add(db_defect)
    db.flush()

    # Add creation comment
    comment = DefectComment(
        defect_id=db_defect.id,
        user_id=current_user.id,
        content="创建了该缺陷",
        comment_type="status_change"
    )
    db.add(comment)
    db.commit()
    db.refresh(db_defect)

    return {"id": db_defect.id, "defect_no": db_defect.defect_no, "message": "缺陷创建成功"}


@router.get("/{defect_id}")
async def get_defect(
    defect_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    defect = db.query(Defect).filter(Defect.id == defect_id).first()
    if not defect:
        raise HTTPException(status_code=404, detail="缺陷不存在")

    module = db.query(Module).filter(Module.id == defect.module_id).first() if defect.module_id else None
    project = db.query(Project).filter(Project.id == defect.project_id).first()
    submitter = db.query(User).filter(User.id == defect.submitter_id).first()
    assignee = db.query(User).filter(User.id == defect.assignee_id).first() if defect.assignee_id else None
    related_case = db.query(TestCase).filter(TestCase.id == defect.related_case_id).first() if defect.related_case_id else None

    # Get comments
    comments = db.query(DefectComment).filter(DefectComment.defect_id == defect_id).order_by(DefectComment.created_at).all()
    comment_list = []
    for c in comments:
        comment_user = db.query(User).filter(User.id == c.user_id).first()
        comment_list.append({
            "id": c.id,
            "user": comment_user.username if comment_user else "",
            "user_role": comment_user.role if comment_user else "",
            "content": c.content,
            "comment_type": c.comment_type,
            "created_at": c.created_at.strftime("%Y-%m-%d %H:%M:%S") if c.created_at else ""
        })

    # Get attachments
    attachments = db.query(DefectAttachment).filter(DefectAttachment.defect_id == defect_id).all()
    attachment_list = [
        {
            "id": a.id,
            "filename": a.filename,
            "file_size": a.file_size,
            "uploaded_at": a.uploaded_at.strftime("%Y-%m-%d %H:%M:%S") if a.uploaded_at else ""
        }
        for a in attachments
    ]

    return {
        "id": defect.id,
        "defect_no": defect.defect_no,
        "title": defect.title,
        "description": defect.description,
        "status": defect.status,
        "severity": defect.severity,
        "priority": defect.priority,
        "project_id": defect.project_id,
        "project_name": project.name if project else "",
        "module_id": defect.module_id,
        "module_name": module.name if module else "",
        "submitter": submitter.username if submitter else "",
        "submitter_id": defect.submitter_id,
        "assignee": assignee.username if assignee else "",
        "assignee_id": defect.assignee_id,
        "related_case_id": defect.related_case_id,
        "related_case_no": related_case.case_no if related_case else None,
        "related_case_name": related_case.name if related_case else None,
        "related_api": defect.related_api,
        "fix_version": defect.fix_version,
        "tags": defect.tags,
        "created_at": defect.created_at.strftime("%Y-%m-%d %H:%M:%S") if defect.created_at else "",
        "updated_at": defect.updated_at.strftime("%Y-%m-%d %H:%M:%S") if defect.updated_at else "",
        "comments": comment_list,
        "attachments": attachment_list
    }


@router.put("/{defect_id}")
async def update_defect(
    defect_id: int,
    update_data: DefectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    defect = db.query(Defect).filter(Defect.id == defect_id).first()
    if not defect:
        raise HTTPException(status_code=404, detail="缺陷不存在")

    if update_data.title is not None:
        defect.title = update_data.title
    if update_data.description is not None:
        defect.description = update_data.description
    if update_data.severity is not None:
        defect.severity = update_data.severity
    if update_data.priority is not None:
        defect.priority = update_data.priority
    if update_data.assignee_id is not None:
        defect.assignee_id = update_data.assignee_id
    if update_data.tags is not None:
        defect.tags = update_data.tags

    defect.updated_at = datetime.utcnow()
    db.commit()
    return {"message": "缺陷更新成功"}


@router.delete("/{defect_id}")
async def delete_defect(
    defect_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    defect = db.query(Defect).filter(Defect.id == defect_id).first()
    if not defect:
        raise HTTPException(status_code=404, detail="缺陷不存在")
    # Delete related comments and attachments
    db.query(DefectComment).filter(DefectComment.defect_id == defect_id).delete()
    db.query(DefectAttachment).filter(DefectAttachment.defect_id == defect_id).delete()
    db.delete(defect)
    db.commit()
    return {"message": "缺陷删除成功"}


@router.put("/{defect_id}/status")
async def update_defect_status(
    defect_id: int,
    status_update: DefectStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    defect = db.query(Defect).filter(Defect.id == defect_id).first()
    if not defect:
        raise HTTPException(status_code=404, detail="缺陷不存在")

    # Check transition validity
    allowed = STATUS_TRANSITIONS.get(defect.status, [])
    if status_update.new_status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"不允许从 '{defect.status}' 转换到 '{status_update.new_status}'"
        )

    old_status = defect.status
    defect.status = status_update.new_status

    if status_update.assignee_id:
        defect.assignee_id = status_update.assignee_id
    if status_update.fix_version:
        defect.fix_version = status_update.fix_version

    defect.updated_at = datetime.utcnow()

    # Add status change comment
    comment_content = status_update.comment or f"将状态从 {old_status} → {status_update.new_status}"
    comment = DefectComment(
        defect_id=defect_id,
        user_id=current_user.id,
        content=comment_content,
        comment_type="status_change"
    )
    db.add(comment)
    db.commit()

    return {"message": "状态更新成功", "new_status": defect.status}


@router.post("/{defect_id}/comments")
async def add_comment(
    defect_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    defect = db.query(Defect).filter(Defect.id == defect_id).first()
    if not defect:
        raise HTTPException(status_code=404, detail="缺陷不存在")

    comment = DefectComment(
        defect_id=defect_id,
        user_id=current_user.id,
        content=comment_data.content,
        comment_type="comment"
    )
    db.add(comment)
    db.commit()
    return {"message": "评论添加成功"}


@router.post("/{defect_id}/attachments")
async def upload_attachment(
    defect_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    defect = db.query(Defect).filter(Defect.id == defect_id).first()
    if not defect:
        raise HTTPException(status_code=404, detail="缺陷不存在")

    # Save file
    upload_dir = "uploads/attachments"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{defect_id}_{file.filename}")

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    attachment = DefectAttachment(
        defect_id=defect_id,
        filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        uploader_id=current_user.id
    )
    db.add(attachment)
    db.commit()

    return {"message": "附件上传成功", "filename": file.filename}
