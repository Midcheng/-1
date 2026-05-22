from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class TestExecution(Base):
    __tablename__ = "test_executions"

    id = Column(Integer, primary_key=True, index=True)
    execution_no = Column(String(50), unique=True, index=True)  # EXE-20240521-00085
    case_id = Column(Integer, ForeignKey("test_cases.id"), nullable=False)
    case_name = Column(String(200))
    executor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    result = Column(String(20), nullable=False)  # 通过, 失败
    response_time = Column(Integer)  # ms
    actual_status_code = Column(Integer)
    actual_response = Column(Text)
    request_method = Column(String(10))
    request_url = Column(String(500))
    request_headers = Column(Text)
    request_body = Column(Text)
    related_defect_id = Column(Integer, ForeignKey("defects.id"), nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow)

    case = relationship("TestCase")
    executor = relationship("User")
