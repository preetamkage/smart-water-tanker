from typing import Optional

from pydantic import BaseModel, Field


class SupplierProfileCreate(BaseModel):
    business_name: str = Field(..., min_length=1, max_length=200)
    address: str = Field(..., min_length=1, max_length=255)
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class SupplierProfileUpdate(BaseModel):
    business_name: Optional[str] = Field(None, min_length=1, max_length=200)
    address: Optional[str] = Field(None, min_length=1, max_length=255)
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class SupplierProfileResponse(BaseModel):
    id: int
    user_id: int
    business_name: str
    address: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    model_config = {"from_attributes": True}


class TankerProfileCreate(BaseModel):
    vehicle_number: str = Field(..., min_length=1, max_length=50)
    capacity_liters: int = Field(..., gt=0)
    water_type: str = Field("MUNICIPAL", min_length=1, max_length=50)
    price_per_1000_liters: float = Field(..., ge=0)
    is_available: bool = True


class TankerProfileUpdate(BaseModel):
    vehicle_number: Optional[str] = Field(None, min_length=1, max_length=50)
    capacity_liters: Optional[int] = Field(None, gt=0)
    water_type: Optional[str] = Field(None, min_length=1, max_length=50)
    price_per_1000_liters: Optional[float] = Field(None, ge=0)
    is_available: Optional[bool] = None


class TankerProfileResponse(BaseModel):
    id: int
    supplier_id: int
    vehicle_number: str
    capacity_liters: int
    water_type: str
    price_per_1000_liters: float
    is_available: bool

    model_config = {"from_attributes": True}