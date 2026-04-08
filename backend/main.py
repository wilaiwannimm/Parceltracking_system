from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import List, Optional
import os

import crud
import models
import schemas
from database import engine, get_db

# ===== สร้างตารางถ้ายังไม่มี =====
models.Base.metadata.create_all(bind=engine)

# ===== JWT Config =====
SECRET_KEY = os.getenv("SECRET_KEY", "parcel-tracking-secret-key-2024-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 ชั่วโมง

# ===== FastAPI App =====
app = FastAPI(
    title="Parcel Tracking Management System",
    description="API สำหรับระบบติดตามพัสดุ",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login-form")


# ============================================================
# ===== JWT HELPERS =====
# ============================================================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> models.User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = crud.get_user_by_id(db, int(user_id))
    if user is None:
        raise credentials_exception
    return user


# ============================================================
# ===== AUTH ROUTES =====
# ============================================================

@app.post("/auth/register", response_model=schemas.UserOut, status_code=201, tags=["Auth"])
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """สมัครสมาชิกใหม่"""
    if crud.get_user_by_email(db, user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    if crud.get_user_by_username(db, user.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    return crud.create_user(db, user)


@app.post("/auth/login", response_model=schemas.Token, tags=["Auth"])
def login(user_data: schemas.UserLogin, db: Session = Depends(get_db)):
    """เข้าสู่ระบบ (JSON body)"""
    print(f"DEBUG: Login attempt for email: {user_data.email}")
    user = crud.authenticate_user(db, user_data.email, user_data.password)
    if not user:
        print(f"DEBUG: Login failed for {user_data.email}")
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    print(f"DEBUG: Login success for {user_data.email} (User ID: {user.id})")
    token = create_access_token(data={"sub": str(user.id)})
    return schemas.Token(
        access_token=token,
        token_type="bearer",
        user=schemas.UserOut.model_validate(user)
    )


@app.post("/auth/login-form", response_model=schemas.Token, tags=["Auth"])
def login_form(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """เข้าสู่ระบบ (Form - สำหรับ Swagger UI)"""
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = create_access_token(data={"sub": str(user.id)})
    return schemas.Token(
        access_token=token,
        token_type="bearer",
        user=schemas.UserOut.model_validate(user)
    )


@app.get("/auth/me", response_model=schemas.UserOut, tags=["Auth"])
def get_me(current_user: models.User = Depends(get_current_user)):
    """ดึงข้อมูล User ปัจจุบัน"""
    return current_user


# ============================================================
# ===== PARCEL ROUTES =====
# ============================================================

@app.get("/parcels", response_model=List[schemas.ParcelOut], tags=["Parcels"])
def list_parcels(
    skip: int = 0, limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """ดูรายการพัสดุทั้งหมดของ User"""
    return crud.get_parcels_by_user(db, current_user.id, skip, limit)


@app.post("/parcels", response_model=schemas.ParcelOut, status_code=201, tags=["Parcels"])
def add_parcel(
    parcel: schemas.ParcelCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """เพิ่มพัสดุใหม่"""
    if crud.get_parcel_by_tracking_no(db, parcel.tracking_no, current_user.id):
        raise HTTPException(status_code=400, detail="Tracking number already exists")
    return crud.create_parcel(db, parcel, current_user.id)


@app.get("/parcels/{parcel_id}", response_model=schemas.ParcelOut, tags=["Parcels"])
def get_parcel(
    parcel_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """ดูรายละเอียดพัสดุและประวัติ Tracking"""
    parcel = crud.get_parcel_by_id(db, parcel_id, current_user.id)
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    return parcel


@app.patch("/parcels/{parcel_id}", response_model=schemas.ParcelOut, tags=["Parcels"])
def update_parcel(
    parcel_id: int,
    update_data: schemas.ParcelUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """อัปเดตสถานะหรือข้อมูลพัสดุ"""
    parcel = crud.update_parcel_status(db, parcel_id, current_user.id, update_data)
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    return parcel


@app.delete("/parcels/{parcel_id}", tags=["Parcels"])
def delete_parcel(
    parcel_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """ลบพัสดุ"""
    success = crud.delete_parcel(db, parcel_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Parcel not found")
    return {"message": "Parcel deleted successfully"}


@app.post("/parcels/{parcel_id}/advance-status", response_model=schemas.ParcelOut, tags=["Parcels"])
def advance_parcel_status(
    parcel_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """[Mock API] เลื่อนสถานะพัสดุไปขั้นต่อไปโดยอัตโนมัติ"""
    parcel = crud.mock_advance_parcel_status(db, parcel_id, current_user.id)
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    return parcel


# ============================================================
# ===== PURCHASE HISTORY ROUTES =====
# ============================================================

@app.get("/purchases", response_model=List[schemas.PurchaseOut], tags=["Purchases"])
def list_purchases(
    skip: int = 0, limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """ดูประวัติการซื้อทั้งหมดของ User"""
    return crud.get_purchases_by_user(db, current_user.id, skip, limit)


@app.post("/purchases", response_model=schemas.PurchaseOut, status_code=201, tags=["Purchases"])
def add_purchase(
    purchase: schemas.PurchaseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """บันทึกประวัติการซื้อใหม่"""
    return crud.create_purchase(db, purchase, current_user.id)


@app.put("/purchases/{purchase_id}", response_model=schemas.PurchaseOut, tags=["Purchases"])
def update_purchase_history(
    purchase_id: int,
    purchase: schemas.PurchaseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """แก้ไขประวัติการซื้อ"""
    db_purchase = crud.update_purchase(db, purchase_id, current_user.id, purchase)
    if not db_purchase:
        raise HTTPException(status_code=404, detail="Purchase history not found")
    return db_purchase


@app.delete("/purchases/{purchase_id}", tags=["Purchases"])
def delete_purchase_history(
    purchase_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """ลบประวัติการซื้อ"""
    success = crud.delete_purchase(db, purchase_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Purchase history not found")
    return {"message": "Purchase history deleted successfully"}


# ============================================================
# ===== DASHBOARD ROUTES =====
# ============================================================

@app.get("/dashboard", response_model=schemas.DashboardStats, tags=["Dashboard"])
def dashboard(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """สรุปสถิติพัสดุและการซื้อของ User"""
    return crud.get_dashboard_stats(db, current_user.id)


# ============================================================
# ===== HEALTH CHECK =====
# ============================================================

@app.get("/", tags=["Health"])
def root():
    return {"message": "Parcel Tracking API is running 🚚", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
