from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


# ============================================================
# ===== USER SCHEMAS =====
# ============================================================

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    phone: Optional[str] = None

    @field_validator("username")
    @classmethod
    def username_min_length(cls, v):
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters")
        return v

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    phone: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserOut


# ============================================================
# ===== TRACKING EVENT SCHEMAS =====
# ============================================================

class TrackingEventOut(BaseModel):
    id: int
    parcel_id: int
    status: str
    location: Optional[str] = None
    notes: Optional[str] = None
    timestamp: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ============================================================
# ===== PARCEL SCHEMAS =====
# ============================================================

class ParcelCreate(BaseModel):
    tracking_no: str
    carrier: str
    description: Optional[str] = None
    sender_name: Optional[str] = None
    receiver_name: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    estimated_delivery: Optional[datetime] = None

    @field_validator("tracking_no")
    @classmethod
    def tracking_no_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Tracking number cannot be empty")
        return v.strip()


class ParcelUpdate(BaseModel):
    status: Optional[str] = None
    description: Optional[str] = None
    sender_name: Optional[str] = None
    receiver_name: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    estimated_delivery: Optional[datetime] = None
    location: Optional[str] = None      # สำหรับบันทึก tracking event
    notes: Optional[str] = None         # หมายเหตุการอัปเดต


class ParcelOut(BaseModel):
    id: int
    user_id: int
    tracking_no: str
    carrier: str
    status: str
    description: Optional[str] = None
    sender_name: Optional[str] = None
    receiver_name: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    estimated_delivery: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    tracking_events: List[TrackingEventOut] = []

    model_config = {"from_attributes": True}


# ============================================================
# ===== PURCHASE HISTORY SCHEMAS =====
# ============================================================

class PurchaseCreate(BaseModel):
    item_name: str
    item_description: Optional[str] = None
    amount: Decimal
    quantity: int = 1
    shop_name: Optional[str] = None
    parcel_id: Optional[int] = None
    purchase_date: Optional[datetime] = None

    @field_validator("amount")
    @classmethod
    def amount_positive(cls, v):
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        return v


class PurchaseOut(BaseModel):
    id: int
    user_id: int
    parcel_id: Optional[int] = None
    item_name: str
    item_description: Optional[str] = None
    amount: Decimal
    quantity: int
    shop_name: Optional[str] = None
    purchase_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    parcel: Optional[ParcelOut] = None

    model_config = {"from_attributes": True}


# ============================================================
# ===== DASHBOARD SCHEMAS =====
# ============================================================

class DashboardStats(BaseModel):
    total_parcels: int
    pending: int
    shipped: int
    in_transit: int
    delivered: int
    total_purchases: int
    total_spent: Decimal
