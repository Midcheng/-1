from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import json

from app.database import get_db
from app.models.user import User
from app.models.execution import TestExecution
from app.models.test_case import TestCase
from app.models.defect import Defect
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/v1/executions", tags=["执行记录"])


class ExecutionCreate(BaseModel):
    case_id: int
    result: str
    response_time: Optional[int] = None
    actual_status_code: Optional[int] = None
    actual_response: Optional[str] = None
    request_method: Optional[str] = None
    request_url: Optional[str] = None
    request_headers: Optional[str] = None
    request_body: Optional[str] = None


@router.get("")
async def list_executions(
    execution_no: Optional[str] = None,
    case_name: Optional[str] = None,
    executor: Optional[str] = None,
    result: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(TestExecution)

    if execution_no:
        query = query.filter(TestExecution.execution_no.contains(execution_no))
    if case_name:
        query = query.filter(TestExecution.case_name.contains(case_name))
    if result and result != "请选择结果":
        query = query.filter(TestExecution.result == result)
    if start_date:
        query = query.filter(TestExecution.executed_at >= start_date)
    if end_date:
        query = query.filter(TestExecution.executed_at <= end_date)

    total = query.count()
    executions = query.order_by(TestExecution.executed_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    result_list = []
    for e in executions:
        executor_user = db.query(User).filter(User.id == e.executor_id).first()
        # Find related defect
        related_defect = db.query(Defect).filter(Defect.related_execution_id == e.id).first()
        result_list.append({
            "id": e.id,
            "execution_no": e.execution_no,
            "case_id": e.case_id,
            "case_name": e.case_name or "",
            "executor": executor_user.username if executor_user else "",
            "executor_id": e.executor_id,
            "result": e.result,
            "response_time": e.response_time,
            "actual_status_code": e.actual_status_code,
            "actual_response": e.actual_response,
            "request_method": e.request_method,
            "request_url": e.request_url,
            "request_headers": e.request_headers,
            "request_body": e.request_body,
            "related_defect_no": related_defect.defect_no if related_defect else None,
            "executed_at": e.executed_at.strftime("%Y-%m-%d %H:%M:%S") if e.executed_at else ""
        })

    return {"total": total, "items": result_list, "page": page, "page_size": page_size}


@router.post("")
async def create_execution(
    exec_data: ExecutionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Generate execution number
    today = datetime.now().strftime("%Y%m%d")
    last = db.query(TestExecution).filter(TestExecution.execution_no.like(f"EXE-{today}%")).order_by(TestExecution.execution_no.desc()).first()
    if last:
        last_num = int(last.execution_no.split("-")[-1])
        execution_no = f"EXE-{today}-{str(last_num + 1).zfill(5)}"
    else:
        execution_no = f"EXE-{today}-00001"

    # Get case info
    case = db.query(TestCase).filter(TestCase.id == exec_data.case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="用例不存在")

    db_exec = TestExecution(
        execution_no=execution_no,
        case_id=exec_data.case_id,
        case_name=case.name,
        executor_id=current_user.id,
        result=exec_data.result,
        response_time=exec_data.response_time,
        actual_status_code=exec_data.actual_status_code,
        actual_response=exec_data.actual_response,
        request_method=exec_data.request_method or case.http_method,
        request_url=exec_data.request_url or case.api_endpoint,
        request_headers=exec_data.request_headers,
        request_body=exec_data.request_body
    )
    db.add(db_exec)

    # Update case last_result
    case.last_result = exec_data.result
    case.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(db_exec)
    return {"id": db_exec.id, "execution_no": db_exec.execution_no, "message": "执行记录创建成功"}


@router.get("/{execution_id}")
async def get_execution(
    execution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    execution = db.query(TestExecution).filter(TestExecution.id == execution_id).first()
    if not execution:
        raise HTTPException(status_code=404, detail="执行记录不存在")

    executor = db.query(User).filter(User.id == execution.executor_id).first()
    case = db.query(TestCase).filter(TestCase.id == execution.case_id).first()
    related_defect = db.query(Defect).filter(Defect.related_execution_id == execution.id).first()

    return {
        "id": execution.id,
        "execution_no": execution.execution_no,
        "case_id": execution.case_id,
        "case_no": case.case_no if case else "",
        "case_name": execution.case_name,
        "executor": executor.username if executor else "",
        "result": execution.result,
        "response_time": execution.response_time,
        "actual_status_code": execution.actual_status_code,
        "actual_response": execution.actual_response,
        "request_method": execution.request_method,
        "request_url": execution.request_url,
        "request_headers": execution.request_headers,
        "request_body": execution.request_body,
        "related_defect_no": related_defect.defect_no if related_defect else None,
        "executed_at": execution.executed_at.strftime("%Y-%m-%d %H:%M:%S") if execution.executed_at else ""
    }


@router.post("/import")
async def import_results(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Import test results from Postman/pytest JSON file"""
    content = await file.read()
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="文件格式错误，请上传JSON格式文件")

    imported_count = 0
    failed_count = 0

    results = data if isinstance(data, list) else data.get("results", [])

    for item in results:
        today = datetime.now().strftime("%Y%m%d")
        last = db.query(TestExecution).filter(TestExecution.execution_no.like(f"EXE-{today}%")).order_by(TestExecution.execution_no.desc()).first()
        if last:
            last_num = int(last.execution_no.split("-")[-1])
            execution_no = f"EXE-{today}-{str(last_num + 1).zfill(5)}"
        else:
            execution_no = f"EXE-{today}-00001"

        result = "通过" if item.get("status") in ["passed", "pass", "success"] else "失败"

        db_exec = TestExecution(
            execution_no=execution_no,
            case_id=item.get("case_id", 1),
            case_name=item.get("name", "导入用例"),
            executor_id=current_user.id,
            result=result,
            response_time=item.get("response_time"),
            actual_status_code=item.get("status_code"),
            actual_response=json.dumps(item.get("response", {}), ensure_ascii=False),
            request_method=item.get("method", "GET"),
            request_url=item.get("url", ""),
        )
        db.add(db_exec)
        imported_count += 1
        if result == "失败":
            failed_count += 1

    db.commit()
    return {
        "message": "导入成功",
        "total": imported_count,
        "passed": imported_count - failed_count,
        "failed": failed_count
    }


@router.delete("")
async def batch_delete_executions(
    ids: List[int] = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db.query(TestExecution).filter(TestExecution.id.in_(ids)).delete(synchronize_session=False)
    db.commit()
    return {"message": f"已删除 {len(ids)} 条记录"}
