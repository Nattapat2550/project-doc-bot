# config.py
import os

# โฟลเดอร์เก็บไฟล์ความรู้ของโปรเจค
DOCS_DIR = os.getenv("DOCS_DIR", "docs")

# ถ้าคะแนนความคล้ายต่ำกว่านี้ จะถือว่า "ไม่เกี่ยว" แล้วตอบว่าออกนอก scope
MIN_SIMILARITY = float(os.getenv("MIN_SIMILARITY", "0.18"))

# ข้อความตอบกลับถ้าคำถามไม่เกี่ยวกับสิ่งที่อยู่ใน docs
OUT_OF_SCOPE_MESSAGE = os.getenv(
    "OUT_OF_SCOPE_MESSAGE",
    "ขอโทษครับ บอทตัวนี้ตอบได้เฉพาะคำถามที่เกี่ยวกับโปรเจคเว็บนี้ เช่น โครงสร้าง, backend, frontend, API, การ login/register ฯลฯ เท่านั้น"
)
