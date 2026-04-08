"""
Force-fix: ลบ UNIQUE constraint ชื่อ 'tracking_no' ออก และเพิ่ม composite unique (user_id, tracking_no)
"""
import pymysql

conn = pymysql.connect(
    host="localhost", port=3307,
    user="root", password="",
    database="parcel_tracking",
)

steps = [
    # ลบ unique index ชื่อ tracking_no (จาก NOT NULL UNIQUE ใน column definition)
    ("DROP INDEX `tracking_no` ON parcels",
     "ลบ UNIQUE index 'tracking_no'"),
    # ลบ composite ถ้ามีอยู่แล้ว (กันซ้ำ)
    ("ALTER TABLE parcels DROP INDEX uq_user_tracking_no",
     "ลบ uq_user_tracking_no เก่า (ถ้ามี)"),
    # เพิ่ม composite unique ใหม่
    ("ALTER TABLE parcels ADD UNIQUE KEY uq_user_tracking_no (user_id, tracking_no)",
     "เพิ่ม UNIQUE KEY (user_id, tracking_no)"),
]

with conn.cursor() as cur:
    for sql, desc in steps:
        try:
            cur.execute(sql)
            conn.commit()
            print(f"✅ {desc}")
        except pymysql.err.OperationalError as e:
            print(f"⚠️  {desc}: {e} (ข้ามได้)")
        except Exception as e:
            print(f"❌ {desc}: {e}")

    # แสดง index ทั้งหมดของ parcels
    cur.execute("SHOW INDEX FROM parcels")
    print("\n── INDEX ปัจจุบันของ parcels ──")
    print(f"{'KEY_NAME':<30} {'COLUMN':<20} UNIQUE?")
    print("-" * 60)
    for r in cur.fetchall():
        print(f"{r[2]:<30} {r[4]:<20} {'YES' if r[1]==0 else 'no'}")

conn.close()
