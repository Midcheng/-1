from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from typing import Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models.user import User
from app.models.defect import Defect
from app.models.module import Module
from app.models.project import Project
from app.models.test_case import TestCase
from app.models.execution import TestExecution
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/v1/statistics", tags=["统计报表"])


@router.get("/dashboard")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Dashboard overview statistics"""
    project_count = db.query(func.count(Project.id)).scalar()
    pending_defects = db.query(func.count(Defect.id)).filter(
        Defect.status.in_(["新建", "已分配", "处理中"])
    ).scalar()
    execution_count = db.query(func.count(TestExecution.id)).scalar()
    total_defects = db.query(func.count(Defect.id)).scalar()
    closed_defects = db.query(func.count(Defect.id)).filter(Defect.status == "已关闭").scalar()
    close_rate = round(closed_defects / total_defects * 100, 1) if total_defects > 0 else 0

    return {
        "project_count": project_count,
        "pending_defects": pending_defects,
        "execution_count": execution_count,
        "close_rate": close_rate
    }


@router.get("/defect-status-distribution")
async def get_defect_status_distribution(
    project_id: Optional[int] = None,
    module_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Defect status distribution for pie chart"""
    query = db.query(Defect.status, func.count(Defect.id))

    if project_id:
        query = query.filter(Defect.project_id == project_id)
    if module_id:
        query = query.filter(Defect.module_id == module_id)

    results = query.group_by(Defect.status).all()
    total = sum(r[1] for r in results)

    return {
        "total": total,
        "items": [
            {"status": r[0], "count": r[1], "percentage": round(r[1] / total * 100, 1) if total > 0 else 0}
            for r in results
        ]
    }


@router.get("/defect-trend")
async def get_defect_trend(
    days: int = Query(7, ge=1, le=30),
    project_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Defect trend for line chart (last N days)"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days - 1)

    trend_data = []
    for i in range(days):
        day = start_date + timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0)
        day_end = day.replace(hour=23, minute=59, second=59)

        query = db.query(func.count(Defect.id)).filter(
            Defect.created_at >= day_start,
            Defect.created_at <= day_end
        )
        if project_id:
            query = query.filter(Defect.project_id == project_id)

        count = query.scalar()
        trend_data.append({
            "date": day.strftime("%m-%d"),
            "count": count
        })

    return trend_data


@router.get("/module-distribution")
async def get_module_distribution(
    project_id: Optional[int] = None,
    limit: int = Query(10, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Module defect distribution for bar chart"""
    query = db.query(Module.name, func.count(Defect.id)).join(
        Defect, Defect.module_id == Module.id
    )

    if project_id:
        query = query.filter(Defect.project_id == project_id)

    results = query.group_by(Module.name).order_by(func.count(Defect.id).desc()).limit(limit).all()

    return [{"module": r[0], "count": r[1]} for r in results]


@router.get("/report")
async def get_full_report(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    project_id: Optional[int] = None,
    module_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Full statistics report"""
    query = db.query(Defect)

    if project_id:
        query = query.filter(Defect.project_id == project_id)
    if module_id:
        query = query.filter(Defect.module_id == module_id)
    if start_date:
        query = query.filter(Defect.created_at >= start_date)
    if end_date:
        query = query.filter(Defect.created_at <= end_date)

    total = query.count()
    pending = query.filter(Defect.status.in_(["新建", "已分配", "处理中"])).count()
    fixed = query.filter(Defect.status.in_(["待验证", "已关闭"])).count()
    closed = query.filter(Defect.status == "已关闭").count()

    # Average fix time (for closed defects)
    closed_defects = query.filter(Defect.status == "已关闭").all()
    if closed_defects:
        total_hours = 0
        for d in closed_defects:
            if d.updated_at and d.created_at:
                diff = (d.updated_at - d.created_at).total_seconds() / 3600
                total_hours += diff
        avg_fix_time = round(total_hours / len(closed_defects), 1)
    else:
        avg_fix_time = 0

    # Module fix time
    module_fix_times = []
    modules_with_defects = db.query(Module.id, Module.name).join(
        Defect, Defect.module_id == Module.id
    ).filter(Defect.status == "已关闭").distinct().all()

    for m_id, m_name in modules_with_defects:
        m_defects = db.query(Defect).filter(
            Defect.module_id == m_id, Defect.status == "已关闭"
        ).all()
        if m_defects:
            m_hours = sum(
                (d.updated_at - d.created_at).total_seconds() / 3600
                for d in m_defects if d.updated_at and d.created_at
            )
            module_fix_times.append({
                "module": m_name,
                "avg_hours": round(m_hours / len(m_defects), 1)
            })

    # Recently closed defects
    recent_closed = db.query(Defect).filter(Defect.status == "已关闭").order_by(
        Defect.updated_at.desc()
    ).limit(10).all()

    closed_list = []
    for d in recent_closed:
        module = db.query(Module).filter(Module.id == d.module_id).first() if d.module_id else None
        fix_hours = round((d.updated_at - d.created_at).total_seconds() / 3600, 1) if d.updated_at and d.created_at else 0
        closed_list.append({
            "title": d.title,
            "module": module.name if module else "",
            "closed_at": d.updated_at.strftime("%Y-%m-%d %H:%M") if d.updated_at else "",
            "fix_hours": fix_hours
        })

    return {
        "total": total,
        "pending": pending,
        "fixed": fixed,
        "closed": closed,
        "avg_fix_time": avg_fix_time,
        "module_fix_times": module_fix_times,
        "recent_closed": closed_list
    }
