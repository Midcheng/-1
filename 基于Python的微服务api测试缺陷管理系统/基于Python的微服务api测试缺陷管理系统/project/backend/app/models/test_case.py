from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class TestCase(Base):
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)
    case_no = Column(String(50), unique=True, index=True)  # TC-20240521-001
    name = Column(String(200), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    module_id = Column(Integer, ForeignKey("modules.id"))
    api_endpoint = Column(String(500), nullable=False)
    http_method = Column(String(10), nullable=False)  # GET, POST, PUT, DELETE
    request_headers = Column(JSON, default=dict)
    request_body = Column(Text)
    expected_status_code = Column(Integer)
    expected_result = Column(Text)
    description = Column(Text)
    creator_id = Column(Integer, ForeignKey("users.id"))
    is_active = Column(Boolean, default=True)
    last_result = Column(String(20), default="")  # 通过, 失败, 未执行
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    project = relationship("Project")
    module = relationship("Module")
    creator = relationship("User")
