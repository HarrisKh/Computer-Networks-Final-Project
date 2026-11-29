from sqlalchemy import Column, Integer, String
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
<<<<<<< HEAD
    username = Column(String, nullable=False, default="")   # added for auth (Step 4)
=======
>>>>>>> feature/backend-db
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="user")


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    category = Column(String, nullable=False)
    status = Column(String, nullable=False, default="pending")
    phone_encrypted = Column(String, nullable=False)