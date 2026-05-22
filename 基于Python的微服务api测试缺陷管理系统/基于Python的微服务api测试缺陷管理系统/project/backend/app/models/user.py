from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(200), nullable=False)
    role = Column(String(20), default="tester")  # admin, tester, developer
    is_active = Column(Boolean, default=True)
    avatar = Column(String(255), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
