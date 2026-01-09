
import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    tenant_id = Column(String, nullable=False)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default='user')  # Roles: user, admin

    api_keys = relationship("APIKey", back_populates="user")

class APIKey(Base):
    __tablename__ = 'api_keys'

    id = Column(Integer, primary_key=True)
    tenant_id = Column(String, nullable=False)
    api_key = Column(String, unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    tier = Column(String, nullable=False, default='Free')  # Tiers: Free, Pro

    user = relationship("User", back_populates="api_keys")
    usage = relationship("Usage", back_populates="api_key")

class Usage(Base):
    __tablename__ = 'usage'

    id = Column(Integer, primary_key=True)
    tenant_id = Column(String, nullable=False)
    api_key_id = Column(Integer, ForeignKey('api_keys.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    usage_count = Column(Integer, default=1)

    api_key = relationship("APIKey", back_populates="usage")

class TenantData(Base):
    __tablename__ = 'tenant_data'

    id = Column(Integer, primary_key=True)
    tenant_id = Column(String, nullable=False)
    data = Column(String)

# Example of creating a database and tables
# engine = create_engine('sqlite:///./test.db')
# Base.metadata.create_all(engine)
