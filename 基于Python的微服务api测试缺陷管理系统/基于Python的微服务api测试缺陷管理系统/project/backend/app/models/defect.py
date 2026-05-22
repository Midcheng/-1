from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Defect(Base):
    __tablename__ = "defects"

    id = Column(Integer, primary_key=True, index=True)
    defect_no = Column(String(50), unique=True, index=True)  # BUG-20240521-001
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(20), default="新建")  # 新建, 已分配, 处理中, 待验证, 已关闭, 重新打开
    severity = Column(String(20), nullable=False)  # 严重, 高, 中, 低
    priority = Column(String(20), nullable=False)  # 高, 中, 低
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    module_id = Column(Integer, ForeignKey("modules.id"))
    submitter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assignee_id = Column(Integer, ForeignKey("users.id"))
    related_case_id = Column(Integer, ForeignKey("test_cases.id"))
    related_execution_id = Column(Integer, ForeignKey("test_executions.id"))
    related_api = Column(String(500))
    fix_version = Column(String(50))
    tags = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    project = relationship("Project")
    module = relationship("Module")
    submitter = relationship("User", foreign_keys=[submitter_id])
    assignee = relationship("User", foreign_keys=[assignee_id])
    related_case = relationship("TestCase")
    comments = relationship("DefectComment", back_populates="defect", order_by="DefectComment.created_at")
    attachments = relationship("DefectAttachment", back_populates="defect")


class DefectComment(Base):
    __tablename__ = "defect_comments"

    id = Column(Integer, primary_key=True, index=True)
    defect_id = Column(Integer, ForeignKey("defects.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    comment_type = Column(String(20), default="comment")  # comment, status_change, assign
    created_at = Column(DateTime, default=datetime.utcnow)

    defect = relationship("Defect", back_populates="comments")
    user = relationship("User")


class DefectAttachment(Base):
    __tablename__ = "defect_attachments"

    id = Column(Integer, primary_key=True)
    defect_id = Column(Integer, ForeignKey("defects.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    uploader_id = Column(Integer, ForeignKey("users.id"))
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    defect = relationship("Defect", back_populates="attachments")
    uploader = relationship("User")
