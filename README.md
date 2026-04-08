ระบบติดตามพัสดุ: บันทึกเลข Tracking, แจ้งเตือนสถานล่าสุด (จากAPI ขนส่ง), ประวัติการสั่งซื้อ

651310027 วิไลวรรณ วงค์คำใหญ่
661310573 ธีรพงศ์ อ่อนแก้ว

(เซคบ่าย)

# 📦 Parcel Tracking Management System

ระบบจัดเก็บและติดตามสถานะพัสดุ พร้อมประวัติการสั่งซื้อ พัฒนาด้วย **FastAPI** (Backend) และ **Flet** (Frontend) เชื่อมต่อฐานข้อมูล **MariaDB**

---

## ✨ Features

- 🔐 **Authentication**: ระบบสมาชิก Secure JWT (Login/Register)
- 📦 **Parcel Tracking**: เพิ่มพัสดุ, ติดตามสถานะ (Pending, Shipped, In Transit, Delivered)
- 🔄 **Mock Status Updates**: ระบบจำลองการอัปเดตสถานะพัสดุ (Live Update)
- 🛍️ **Purchase History**: บันทึกประวัติการซื้อสินค้า และผูกกับเลขพัสดุที่เกี่ยวข้อง
- 📊 **Dashboard Stats**: สรุปสถิติพัสดุรายสถานะ และยอดรวมการซื้อทั้งหมด
- 📱 **Mobile UI**: หน้าจอสวยงามแบบ Modern Mobile Application

---

## 🛠️ Tech Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy (ORM), Uvicorn, Jose (JWT)
- **Frontend**: Flet (Flutter for Python), Requests
- **Database**: MariaDB / MySQL
- **Design**: Vanilla CSS & Flet Rich Components

---

## 🚀 Getting Started

### 1. Installation
ติดตั้ง Python dependencies ทั้งหมด:
```bash
pip install -r requirements.txt
```

### 2. Database Setup (MariaDB)
1. เปิด **XAMPP / MariaDB** (ตรวจสอบให้มั่นใจว่ารันอยู่ที่ Port `3307` หรือแก้ใน `database.py`)
2. รันคำสั่ง SQL จากไฟล์: `scripts/sql_setup.sql` ในโปรแกรม DBeaver หรือ MySQL CLI เพื่อสร้าง Database และตาราง

### 3. Database Connection
ตรวจสอบไฟล์ `backend/database.py` ให้ตรงกับระบบของคุณ:
```python
DATABASE_URL = "mysql+pymysql://root:@localhost:3307/parcel_tracking"
```

### 4. Running the Project

**เปิดเทอร์มินัล 1: รัน Backend API**
```bash
cd backend
py -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload --reload-dir .
```
- API Docs (Swagger UI): [http://localhost:8000/docs](http://localhost:8000/docs)

**เปิดเทอร์มินัล 2: รัน Frontend App**
```bash
py frontend/app.py
```

### 5. Seed Data (Optional)
สร้างข้อมูลตัวอย่าง (User, Parcels, Purchases) เพื่อทดสอบทันที:
```bash
py scripts/seed.py
```
- **Username**: `demo@parcel.com`
- **Password**: `demo1234`

---

## 🔌 API Endpoints (FastAPI)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/login` | เข้าสู่ระบบ และรับ JWT Token |
| GET | `/parcels` | รายการพัสดุทั้งหมดของ User |
| POST | `/parcels` | เพิ่มพัสดุใหม่ (Composite Unique เช็คซ้ำราย User) |
| POST | `/parcels/{id}/advance-status` | จำลองการเปลี่ยนสถานะพัสดุ |
| GET | `/purchases` | ประวัติการซื้อสินค้าทั้งหมด |
| GET | `/dashboard` | ข้อมูลสถิติรวมสำหรับหน้าหลัก |

---

## 🗂️ Project Structure

```text
tracking/
├── backend/            # FastAPI: Models, CRUD, Routes
├── frontend/           # Flet: UI Components & Logic
├── scripts/            # SQL Setup, Seed Data, Fix Scripts
├── requirements.txt    # Project dependencies
└── README.md           # Documentation
```
