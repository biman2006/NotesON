from backend.database import Base
from sqlalchemy import Column,String,Integer,Text, Boolean, DateTime
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__="users"
    user_id=Column(Integer,primary_key=True,index=True)
    username=Column(String(50), unique=True,nullable=False)
    email=Column(String(50),unique=True,nullable=False)
    password_hash=Column(String(255), nullable=False)

    created_at=Column(
        DateTime(timezone=True),server_default=func.now(),nullable=False)

    notes=relationship("Notes", back_populates="owner")
    


