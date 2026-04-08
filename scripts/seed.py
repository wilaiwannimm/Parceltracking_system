"""
seed.py - ข้อมูลตัวอย่างสำหรับ Parcel Tracking System
รันด้วยคำสั่ง: python scripts/seed.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from database import SessionLocal, engine
import models
import crud
import schemas
from datetime import datetime, timedelta

def seed():
    # สร้างตารางถ้ายังไม่มี
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        print("🌱 เริ่ม Seed ข้อมูลตัวอย่าง...")

        # ===== สร้าง User ตัวอย่าง =====
        user1 = crud.get_user_by_email(db, "demo@parcel.com")
        if not user1:
            user1 = crud.create_user(db, schemas.UserCreate(
                username="demo_user",
                email="demo@parcel.com",
                password="demo1234",
                full_name="สมชาย ใจดี",
                phone="0812345678",
            ))
            print(f"✅ สร้าง User: {user1.username} (email: {user1.email})")
        else:
            print(f"ℹ️  User {user1.email} มีอยู่แล้ว")

        # ===== สร้าง Parcel ตัวอย่าง =====
        parcels_data = [
            {
                "tracking_no": "TH123456789",
                "carrier": "Flash Express",
                "description": "หูฟัง Sony WH-1000XM5",
                "sender_name": "Shopee Thailand",
                "receiver_name": "สมชาย ใจดี",
                "origin": "กรุงเทพฯ",
                "destination": "เชียงใหม่",
            },
            {
                "tracking_no": "KR987654321",
                "carrier": "Kerry Express",
                "description": "เสื้อผ้า 3 ชิ้น",
                "sender_name": "Fashion Store",
                "receiver_name": "สมชาย ใจดี",
                "origin": "กรุงเทพฯ",
                "destination": "นนทบุรี",
            },
            {
                "tracking_no": "SCG111222333",
                "carrier": "SCG Express",
                "description": "หนังสือ 5 เล่ม",
                "sender_name": "SE-ED Bookstore",
                "receiver_name": "สมชาย ใจดี",
                "origin": "ขอนแก่น",
                "destination": "เชียงใหม่",
            },
        ]

        created_parcels = []
        for pd in parcels_data:
            existing = crud.get_parcel_by_tracking_no(db, pd["tracking_no"])
            if not existing:
                p = crud.create_parcel(db, schemas.ParcelCreate(**pd), user1.id)
                created_parcels.append(p)
                print(f"📦 สร้าง Parcel: {p.tracking_no}")
            else:
                created_parcels.append(existing)
                print(f"ℹ️  Parcel {pd['tracking_no']} มีอยู่แล้ว")

        # ===== จำลองการ Advance Status =====
        if len(created_parcels) >= 2:
            # พัสดุที่ 1 -> Shipped -> In Transit
            crud.mock_advance_parcel_status(db, created_parcels[0].id, user1.id)
            crud.mock_advance_parcel_status(db, created_parcels[0].id, user1.id)
            # พัสดุที่ 2 -> Shipped -> In Transit -> Delivered
            crud.mock_advance_parcel_status(db, created_parcels[1].id, user1.id)
            crud.mock_advance_parcel_status(db, created_parcels[1].id, user1.id)
            crud.mock_advance_parcel_status(db, created_parcels[1].id, user1.id)
            print("🔄 อัปเดตสถานะพัสดุตัวอย่างแล้ว")

        # ===== สร้าง Purchase History ตัวอย่าง =====
        purchases_data = [
            {
                "item_name": "หูฟัง Sony WH-1000XM5",
                "amount": 9900.00,
                "quantity": 1,
                "shop_name": "Shopee Thailand",
                "item_description": "หูฟัง Noise Cancelling รุ่นท็อป",
                "parcel_id": created_parcels[0].id,
            },
            {
                "item_name": "เสื้อยืด Uniqlo",
                "amount": 790.00,
                "quantity": 3,
                "shop_name": "Uniqlo Online",
                "parcel_id": created_parcels[1].id,
            },
            {
                "item_name": "หนังสือ Clean Code",
                "amount": 350.00,
                "quantity": 1,
                "shop_name": "SE-ED",
                "parcel_id": created_parcels[2].id,
            },
            {
                "item_name": "เคส iPhone 15 Pro",
                "amount": 450.00,
                "quantity": 2,
                "shop_name": "Lazada",
                "parcel_id": None,
            },
        ]

        for pur in purchases_data:
            crud.create_purchase(db, schemas.PurchaseCreate(**pur), user1.id)

        print("🛍️  สร้าง Purchase History ตัวอย่างแล้ว")
        print("\n✨ Seed ข้อมูลสำเร็จ!")
        print("=" * 40)
        print("📧 Email:    demo@parcel.com")
        print("🔑 Password: demo1234")
        print("=" * 40)

    except Exception as e:
        db.rollback()
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
