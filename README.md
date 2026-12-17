# AI Agent Unified System

แพลตฟอร์ม AI Agent แบบรวมศูนย์ รองรับการเชื่อมต่อโมเดล AI, การค้นหาข้อมูล, workflow และเครื่องมือของ Agent ผ่าน API กลาง

> สถานะ: เริ่มต้นโครงสร้างโปรเจกต์ (ไม่ใช่ระบบ production พร้อมใช้งาน)

## เป้าหมาย

- **OmniRoute** — วางชั้น routing สำหรับเลือกผู้ให้บริการ/โมเดล AI ผ่าน adapter
- **CrewAI** — จัดการ workflow และทีม AI agents
- **Graphify** — เตรียมชั้นเชื่อมโยงข้อมูลและความสัมพันธ์เป็นกราฟ
- **Agent Skills** — จัดการความสามารถของ Agent แบบโมดูลาร์
- **Ponytail** — ยังต้องระบุ repository หรือเอกสารของเครื่องมือที่ต้องการ เพื่อทำ adapter ให้ตรงกับของจริง

## โครงสร้างปัจจุบัน

```text
.
├── README.md
└── backend/
    ├── requirements.txt
    └── app/
        └── main.py
```

## เริ่มต้น Backend

ต้องใช้ Python 3.10–3.13

```bash
cd backend
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

เปิด API docs ที่ http://127.0.0.1:8000/docs และตรวจสถานะที่ http://127.0.0.1:8000/health

## API เริ่มต้น

- `GET /health` — ตรวจสอบว่า backend ทำงาน
- `GET /` — ข้อมูลบริการ

## ตัวแปรแวดล้อม

สร้างไฟล์ `.env` ในโฟลเดอร์ `backend` เมื่อเริ่มเพิ่ม API keys จริง ห้าม commit secrets ลง GitHub

## แผนพัฒนา

1. Backend API และการตั้งค่า environment
2. ระบบเลือกโมเดล/ผู้ให้บริการผ่าน OmniRoute adapter
3. เชื่อม CrewAI สำหรับ agent workflows
4. เพิ่ม Agent Skills registry และ execution sandbox
5. เพิ่ม Graphify adapter และ knowledge graph
6. Frontend ภาษาไทย, authentication, database และ dashboard
7. ทดสอบ integration, security และ deployment

## ข้อควรทราบ

ชื่อเครื่องมือเพียงอย่างเดียวไม่เพียงพอที่จะยืนยัน API หรือวิธีติดตั้งของ Ponytail, OmniRoute และ Graphify แต่ละตัว ต้องตรวจสอบ repository/เอกสารต้นทางก่อนเชื่อมต่อจริง และต้องใช้ API keys ของผู้ให้บริการที่ผู้ใช้มีสิทธิ์ใช้งาน
