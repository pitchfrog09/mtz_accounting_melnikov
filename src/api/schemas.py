from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class Role(str, Enum):
    ADMIN = "Admin"
    WORKER = "Worker"
    ANALYST = "Analyst"


class ItemCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=1, max_length=200)
    unit: str = Field(min_length=1, max_length=20)
    volume_per_unit: float = Field(ge=0)


class ItemUpdate(BaseModel):
    code: Optional[str] = Field(default=None, min_length=1, max_length=50)
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    unit: Optional[str] = Field(default=None, min_length=1, max_length=20)
    volume_per_unit: Optional[float] = Field(default=None, ge=0)


class ItemResponse(BaseModel):
    id: int
    code: str
    title: str
    unit: str
    volume_per_unit: float

    model_config = ConfigDict(from_attributes=True)


class CellCreate(BaseModel):
    code: str = Field(min_length=1, max_length=20)
    max_capacity_volume: float = Field(ge=0)


class CellUpdate(BaseModel):
    code: Optional[str] = Field(default=None, min_length=1, max_length=20)
    max_capacity_volume: Optional[float] = Field(default=None, ge=0)


class CellResponse(BaseModel):
    id: int
    code: str
    max_capacity_volume: float
    current_occupied_volume: float

    model_config = ConfigDict(from_attributes=True)


class ReceptionCreate(BaseModel):
    cell_id: int = Field(gt=0)
    item_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    price: float = Field(ge=0)


class StockResponse(BaseModel):
    id: Optional[int]
    item_id: int
    cell_id: int
    quantity: int

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    full_name: str = Field(min_length=1, max_length=100)
    role: Role
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    role: str

    model_config = ConfigDict(from_attributes=True)
