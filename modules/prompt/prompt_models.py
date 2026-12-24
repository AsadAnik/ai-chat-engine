from sqlalchemy import Column, Integer, String, ForeignKey
from core.database import Base

class Prompt(Base):
    __tablename__ = "prompts"
    
    id = Column(Integer, primary_key = True, index = True, autoincrement = True)
    user_input = Column(String, nullable = False)
    bot_response = Column(String, nullable = False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete = "CASCADE"), nullable = True, index = True)
