from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ===== ตั้งค่าการเชื่อมต่อ MariaDB =====
# ปรับ username, password, host, port, db_name ตามที่ตั้งค่าไว้
DATABASE_URL = "mysql+pymysql://root:@localhost:3307/parcel_tracking"

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,       # ตรวจสอบการเชื่อมต่อก่อนใช้งาน
    pool_recycle=3600,        # recycle connection ทุก 1 ชั่วโมง
    echo=False                # ตั้งเป็น True เพื่อ debug SQL queries
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency สำหรับ FastAPI - สร้าง DB session และปิดหลังใช้งาน"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
