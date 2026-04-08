from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Numeric, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


# ===== Enum สำหรับสถานะพัสดุ =====
class ParcelStatus(str, enum.Enum):
    PENDING = "Pending"
    SHIPPED = "Shipped"
    IN_TRANSIT = "In Transit"
    DELIVERED = "Delivered"


# ===== ตาราง Users =====
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(150), nullable=True)
    phone = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    parcels = relationship("Parcel", back_populates="owner", cascade="all, delete-orphan")
    purchases = relationship("PurchaseHistory", back_populates="buyer", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"


# ===== ตาราง Parcels =====
class Parcel(Base):
    __tablename__ = "parcels"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    tracking_no = Column(String(100), nullable=False, index=True)
    carrier = Column(String(100), nullable=False)       # ชื่อบริษัทขนส่ง เช่น Flash, Kerry
    status = Column(
        Enum("Pending", "Shipped", "In Transit", "Delivered", name="parcel_status"),
        default="Pending",
        nullable=False
    )
    description = Column(Text, nullable=True)           # รายละเอียดสินค้า
    sender_name = Column(String(150), nullable=True)
    receiver_name = Column(String(150), nullable=True)
    origin = Column(String(200), nullable=True)
    destination = Column(String(200), nullable=True)
    estimated_delivery = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="parcels")
    tracking_events = relationship("TrackingEvent", back_populates="parcel", cascade="all, delete-orphan")
    purchase = relationship("PurchaseHistory", back_populates="parcel", uselist=False)

    __table_args__ = (
        UniqueConstraint("user_id", "tracking_no", name="uq_user_tracking_no"),
    )

    def __repr__(self):
        return f"<Parcel(id={self.id}, tracking_no='{self.tracking_no}', status='{self.status}')>"


# ===== ตาราง Tracking Events (ประวัติการเปลี่ยนสถานะ) =====
class TrackingEvent(Base):
    __tablename__ = "tracking_events"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    parcel_id = Column(Integer, ForeignKey("parcels.id", ondelete="CASCADE"), nullable=False)
    status = Column(
        Enum("Pending", "Shipped", "In Transit", "Delivered", name="event_status"),
        nullable=False
    )
    location = Column(String(200), nullable=True)
    notes = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    parcel = relationship("Parcel", back_populates="tracking_events")

    def __repr__(self):
        return f"<TrackingEvent(parcel_id={self.parcel_id}, status='{self.status}')>"


# ===== ตาราง Purchase History =====
class PurchaseHistory(Base):
    __tablename__ = "purchase_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    parcel_id = Column(Integer, ForeignKey("parcels.id", ondelete="SET NULL"), nullable=True)
    item_name = Column(String(255), nullable=False)
    item_description = Column(Text, nullable=True)
    amount = Column(Numeric(10, 2), nullable=False)     # ราคาสินค้า
    quantity = Column(Integer, default=1, nullable=False)
    shop_name = Column(String(150), nullable=True)      # ชื่อร้านที่ซื้อ
    purchase_date = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    buyer = relationship("User", back_populates="purchases")
    parcel = relationship("Parcel", back_populates="purchase")

    def __repr__(self):
        return f"<PurchaseHistory(id={self.id}, item='{self.item_name}', amount={self.amount})>"
