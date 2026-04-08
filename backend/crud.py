from sqlalchemy.orm import Session
from sqlalchemy import func
from passlib.context import CryptContext
from datetime import datetime
from decimal import Decimal
from typing import Optional, List

import models
import schemas

# ===== Password Hashing =====
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ============================================================
# ===== USER CRUD =====
# ============================================================

def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    hashed_pw = hash_password(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        password_hash=hashed_pw,
        full_name=user.full_name,
        phone=user.phone,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, email: str, password: str) -> Optional[models.User]:
    user = get_user_by_email(db, email)
    if not user:
        print(f"DEBUG: authenticate_user: User with email '{email}' NOT FOUND.")
        return None
    
    match = verify_password(password, user.password_hash)
    if not match:
        print(f"DEBUG: authenticate_user: Password MISMATCH for user '{email}'.")
        return None
        
    print(f"DEBUG: authenticate_user: Success for user '{email}'.")
    return user


# ============================================================
# ===== PARCEL CRUD =====
# ============================================================

def get_parcel_by_tracking_no(db: Session, tracking_no: str, user_id: int = None) -> Optional[models.Parcel]:
    q = db.query(models.Parcel).filter(models.Parcel.tracking_no == tracking_no)
    if user_id is not None:
        q = q.filter(models.Parcel.user_id == user_id)
    return q.first()


def get_parcel_by_id(db: Session, parcel_id: int, user_id: int) -> Optional[models.Parcel]:
    return (
        db.query(models.Parcel)
        .filter(models.Parcel.id == parcel_id, models.Parcel.user_id == user_id)
        .first()
    )


def get_parcels_by_user(
    db: Session, user_id: int, skip: int = 0, limit: int = 100
) -> List[models.Parcel]:
    return (
        db.query(models.Parcel)
        .filter(models.Parcel.user_id == user_id)
        .order_by(models.Parcel.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_parcel(db: Session, parcel: schemas.ParcelCreate, user_id: int) -> models.Parcel:
    db_parcel = models.Parcel(
        user_id=user_id,
        tracking_no=parcel.tracking_no,
        carrier=parcel.carrier,
        status="Pending",
        description=parcel.description,
        sender_name=parcel.sender_name,
        receiver_name=parcel.receiver_name,
        origin=parcel.origin,
        destination=parcel.destination,
        estimated_delivery=parcel.estimated_delivery,
    )
    db.add(db_parcel)
    db.commit()
    db.refresh(db_parcel)

    # สร้าง tracking event เริ่มต้น
    _create_tracking_event(db, db_parcel.id, "Pending", notes="Parcel registered in system")

    return db_parcel


def update_parcel_status(
    db: Session, parcel_id: int, user_id: int, update_data: schemas.ParcelUpdate
) -> Optional[models.Parcel]:
    db_parcel = get_parcel_by_id(db, parcel_id, user_id)
    if not db_parcel:
        return None

    if update_data.status:
        db_parcel.status = update_data.status
        # บันทึก tracking event ทุกครั้งที่เปลี่ยนสถานะ
        _create_tracking_event(
            db, parcel_id, update_data.status,
            location=update_data.location,
            notes=update_data.notes
        )

    for field in ["description", "sender_name", "receiver_name", "origin", "destination", "estimated_delivery"]:
        val = getattr(update_data, field, None)
        if val is not None:
            setattr(db_parcel, field, val)

    db.commit()
    db.refresh(db_parcel)
    return db_parcel


def delete_parcel(db: Session, parcel_id: int, user_id: int) -> bool:
    db_parcel = get_parcel_by_id(db, parcel_id, user_id)
    if not db_parcel:
        return False
    db.delete(db_parcel)
    db.commit()
    return True


# ============================================================
# ===== TRACKING EVENT CRUD =====
# ============================================================

def _create_tracking_event(
    db: Session, parcel_id: int, status: str,
    location: Optional[str] = None, notes: Optional[str] = None
) -> models.TrackingEvent:
    event = models.TrackingEvent(
        parcel_id=parcel_id,
        status=status,
        location=location,
        notes=notes,
        timestamp=datetime.now(),
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def get_tracking_events(db: Session, parcel_id: int) -> List[models.TrackingEvent]:
    return (
        db.query(models.TrackingEvent)
        .filter(models.TrackingEvent.parcel_id == parcel_id)
        .order_by(models.TrackingEvent.timestamp.asc())
        .all()
    )


# ============================================================
# ===== MOCK TRACKING API (จำลองการ Update สถานะ) =====
# ============================================================

STATUS_FLOW = ["Pending", "Shipped", "In Transit", "Delivered"]

def mock_advance_parcel_status(db: Session, parcel_id: int, user_id: int) -> Optional[models.Parcel]:
    """จำลอง API ขนส่งที่ Push status ไปเรื่อยๆ ตาม flow"""
    db_parcel = get_parcel_by_id(db, parcel_id, user_id)
    if not db_parcel:
        return None

    current_index = STATUS_FLOW.index(db_parcel.status) if db_parcel.status in STATUS_FLOW else 0
    if current_index < len(STATUS_FLOW) - 1:
        next_status = STATUS_FLOW[current_index + 1]
        location_map = {
            "Shipped": "Warehouse Hub",
            "In Transit": "Sorting Center",
            "Delivered": "Destination Address",
        }
        notes_map = {
            "Shipped": "Parcel has been picked up and shipped",
            "In Transit": "Parcel is in transit to destination",
            "Delivered": "Parcel delivered successfully",
        }
        db_parcel.status = next_status
        _create_tracking_event(
            db, parcel_id, next_status,
            location=location_map.get(next_status),
            notes=notes_map.get(next_status),
        )
        db.commit()
        db.refresh(db_parcel)

    return db_parcel


# ============================================================
# ===== PURCHASE HISTORY CRUD =====
# ============================================================

def get_purchases_by_user(
    db: Session, user_id: int, skip: int = 0, limit: int = 100
) -> List[models.PurchaseHistory]:
    return (
        db.query(models.PurchaseHistory)
        .filter(models.PurchaseHistory.user_id == user_id)
        .order_by(models.PurchaseHistory.purchase_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_purchase(
    db: Session, purchase: schemas.PurchaseCreate, user_id: int
) -> models.PurchaseHistory:
    db_purchase = models.PurchaseHistory(
        user_id=user_id,
        parcel_id=purchase.parcel_id,
        item_name=purchase.item_name,
        item_description=purchase.item_description,
        amount=purchase.amount,
        quantity=purchase.quantity,
        shop_name=purchase.shop_name,
        purchase_date=purchase.purchase_date or datetime.now(),
    )
    db.add(db_purchase)
    db.commit()
    db.refresh(db_purchase)
    return db_purchase


def update_purchase(
    db: Session, purchase_id: int, user_id: int, update_data: schemas.PurchaseCreate
) -> Optional[models.PurchaseHistory]:
    db_purchase = (
        db.query(models.PurchaseHistory)
        .filter(models.PurchaseHistory.id == purchase_id, models.PurchaseHistory.user_id == user_id)
        .first()
    )
    if not db_purchase:
        return None

    db_purchase.item_name = update_data.item_name
    db_purchase.amount = update_data.amount
    db_purchase.quantity = update_data.quantity
    db_purchase.shop_name = update_data.shop_name
    db_purchase.item_description = update_data.item_description
    db_purchase.parcel_id = update_data.parcel_id
    if update_data.purchase_date:
        db_purchase.purchase_date = update_data.purchase_date

    db.commit()
    db.refresh(db_purchase)
    return db_purchase


def delete_purchase(db: Session, purchase_id: int, user_id: int) -> bool:
    db_purchase = (
        db.query(models.PurchaseHistory)
        .filter(models.PurchaseHistory.id == purchase_id, models.PurchaseHistory.user_id == user_id)
        .first()
    )
    if not db_purchase:
        return False
    db.delete(db_purchase)
    db.commit()
    return True


# ============================================================
# ===== DASHBOARD STATS =====
# ============================================================

def get_dashboard_stats(db: Session, user_id: int) -> schemas.DashboardStats:
    parcels = db.query(models.Parcel).filter(models.Parcel.user_id == user_id).all()

    status_count = {"Pending": 0, "Shipped": 0, "In Transit": 0, "Delivered": 0}
    for p in parcels:
        if p.status in status_count:
            status_count[p.status] += 1

    total_spent_result = (
        db.query(func.sum(models.PurchaseHistory.amount))
        .filter(models.PurchaseHistory.user_id == user_id)
        .scalar()
    )
    total_purchases = (
        db.query(func.count(models.PurchaseHistory.id))
        .filter(models.PurchaseHistory.user_id == user_id)
        .scalar()
    )

    return schemas.DashboardStats(
        total_parcels=len(parcels),
        pending=status_count["Pending"],
        shipped=status_count["Shipped"],
        in_transit=status_count["In Transit"],
        delivered=status_count["Delivered"],
        total_purchases=total_purchases or 0,
        total_spent=Decimal(str(total_spent_result or 0)),
    )
