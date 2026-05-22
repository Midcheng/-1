from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.test_case import TestCase
from app.models.module import Module
from app.models.project import Project
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/v1/testcases", tags=["测试用例"])


class TestCaseCreate(BaseModel):
    name: str
    project_id: int
    module_id: Optional[int] = None
    api_endpoint: str
    http_method: str
    request_headers: Optional[dict] = None
    request_body: Optional[str] = None
    expected_status_code: Optional[int] = None
    expected_result: Optional[str] = None
    description: Optional[str] = None


class TestCaseUpdate(BaseModel):
    name: Optional[str] = None
    module_id: Optional[int] = None
    api_endpoint: Optional[str] = None
    http_method: Optional[str] = None
    request_headers: Optional[dict] = None
    request_body: Optional[str] = None
    expected_status_code: Optional[int] = None
    expected_result: Optional[str] = None
    description: Optional[str] = None


@router.get("")
async def list_test_cases(
    project_id: Optional[int] = None,
    module_id: Optional[int] = None,
    http_method: Optional[str] = None,
    keyword: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(TestCase)

    if project_id:
        query = query.filter(TestCase.project_id == project_id)
    if module_id:
        query = query.filter(TestCase.module_id == module_id)
    if http_method and http_method != "全部方法":
        query = query.filter(TestCase.http_method == http_method)
    if keyword:
        query = query.filter(
            (TestCase.name.contains(keyword)) | (TestCase.api_endpoint.contains(keyword))
        )

    total = query.count()
    cases = query.order_by(TestCase.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for c in cases:
        result.append({
            "id": c.id,
            "case_no": c.case_no,
            "name": c.name,
            "project_id": c.project_id,
            "module_id": c.module_id,
            "api_endpoint": c.api_endpoint,
            "http_method": c.http_method,
            "expected_status_code": c.expected_status_code,
            "expected_result": c.expected_result or "",
            "last_result": c.last_result or "未执行",
            "created_at": c.created_at.strftime("%Y-%m-%d %H:%M:%S") if c.created_at else ""
        })

    return {"total": total, "items": result, "page": page, "page_size": page_size}


@router.post("")
async def create_test_case(
    case_data: TestCaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Generate case number
    today = datetime.now().strftime("%Y%m%d")
    last = db.query(TestCase).filter(TestCase.case_no.like(f"TC-{today}%")).order_by(TestCase.case_no.desc()).first()
    if last:
        last_num = int(last.case_no.split("-")[-1])
        case_no = f"TC-{today}-{str(last_num + 1).zfill(3)}"
    else:
        case_no = f"TC-{today}-001"

    db_case = TestCase(
        case_no=case_no,
        name=case_data.name,
        project_id=case_data.project_id,
        module_id=case_data.module_id,
        api_endpoint=case_data.api_endpoint,
        http_method=case_data.http_method,
        request_headers=case_data.request_headers or {},
        request_body=case_data.request_body,
        expected_status_code=case_data.expected_status_code,
        expected_result=case_data.expected_result,
        description=case_data.description,
        creator_id=current_user.id
    )
    db.add(db_case)
    db.commit()
    db.refresh(db_case)
    return {"id": db_case.id, "case_no": db_case.case_no, "message": "用例创建成功"}


@router.get("/{case_id}")
async def get_test_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="用例不存在")

    module = db.query(Module).filter(Module.id == case.module_id).first() if case.module_id else None
    project = db.query(Project).filter(Project.id == case.project_id).first()

    return {
        "id": case.id,
        "case_no": case.case_no,
        "name": case.name,
        "project_id": case.project_id,
        "project_name": project.name if project else "",
        "module_id": case.module_id,
        "module_name": module.name if module else "",
        "api_endpoint": case.api_endpoint,
        "http_method": case.http_method,
        "request_headers": case.request_headers,
        "request_body": case.request_body,
        "expected_status_code": case.expected_status_code,
        "expected_result": case.expected_result,
        "last_result": case.last_result,
        "created_at": case.created_at.strftime("%Y-%m-%d %H:%M:%S") if case.created_at else ""
    }


@router.put("/{case_id}")
async def update_test_case(
    case_id: int,
    case_data: TestCaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="用例不存在")

    update_data = case_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        if value is not None:
            setattr(case, key, value)

    case.updated_at = datetime.utcnow()
    db.commit()
    return {"message": "用例更新成功"}


@router.delete("/{case_id}")
async def delete_test_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="用例不存在")

    db.delete(case)
    db.commit()
    return {"message": "用例删除成功"}
