from backend.database import Base
from sqlalchemy import Column, String, Integer, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy import CheckConstraint
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship 
from backend.database_types import CompatibleBoolean



class Notes(Base):
    __tablename__="Notes"

    __table_args__=(
        CheckConstraint(
            "length(trim(content))>0",
            name="ck_notes_content_not_blank"
         
        ),

        CheckConstraint(
            "length(trim(title))>0",
            name="ck_notes_title_not_blank"
        )
    )


    id=Column(Integer,primary_key=True,index=True)

    title=Column(String(50),nullable=False)

    content=Column(Text,nullable=False)

    is_complete = Column(
    CompatibleBoolean(),
    default=False,
    nullable=False,
    server_default="0"
)
    
    created_at=Column(DateTime(timezone=True),
                      server_default=func.now(),
                      nullable=False)

    updated_at=Column(DateTime(timezone=True),
                          server_default=func.now(),
                          onupdate=func.now(),
                          nullable=False)
    category_id=Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=True
    )

    user_id=Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True,
        index=True
    )

    category=relationship("Category", back_populates="notes")

    owner=relationship("User", back_populates="notes")
                          
        
    
