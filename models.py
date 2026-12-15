from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String(50), nullable=False, unique=True)
    full_name = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)

class Location(Base):
    __tablename__ = 'locations'
    id = Column(Integer, primary_key=True)
    code = Column(String(20), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    responsible_user_id = Column(Integer, ForeignKey('users.id'), nullable=True)

class Item(Base):
    __tablename__ = 'items'
    id = Column(Integer, primary_key=True)
    inventory_number = Column(String(50), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False)
    unit = Column(String(20), nullable=False)

class Batch(Base):
    __tablename__ = 'batches'
    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey('items.id'), nullable=False)
    doc_number = Column(String(50), nullable=False)
    unit_price = Column(Numeric(12, 2), nullable=False)
    received_at = Column(DateTime, default=datetime.utcnow)

class ItemBalance(Base):
    __tablename__ = 'item_balances'
    id = Column(Integer, primary_key=True)
    location_id = Column(Integer, ForeignKey('locations.id'), nullable=False)
    batch_id = Column(Integer, ForeignKey('batches.id'), nullable=False)
    mol_user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    quantity = Column(Numeric(10, 2), nullable=False, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)