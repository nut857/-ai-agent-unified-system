# AI Agent Unified System

แพลตฟอร์ม AI Agent แบบรวมศูนย์ เชื่อมต่อผู้ให้บริการ AI ผ่าน API กลาง และเตรียมต่อยอดสู่ Agent workflows, Skills และ Knowledge Graph

> สถานะ: Backend gateway รุ่นเริ่มต้น (0.2.0) ยังไม่ใช่ระบบ production พร้อมใช้งาน

## โครงสร้าง

```text
.
├── .gitignore
├── README.md
└── backend/
    ├── .env.example
    ├── requirements.txt
    └── app/
        ├── __init__.py
        ├── config.py
        ├── main.py
        └── schemas.py
```

## เริ่มต้นใช้งาน

ต้องใช้ Python 3.10–3.13

```bash
cd backend
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

คัดลอก `.env.example` เป็น `.env` แล้วใส่ API key ของผู้ให้บริการที่คุณมีสิทธิ์ใช้ จากนั้นเริ่มเซิร์ฟเวอร์:

```bash
uvicorn app.main:app --reload
```

เปิดเอกสาร API ที่ http://127.0.0.1:8000/docs

## API

| Method | Endpoint | คำอธิบาย |
|---|---|---|
| GET | `/` | ข้อมูลบริการ |
| GET | `/health` | ตรวจสอบสถานะ |
| GET | `/v1/models` | ดูโมเดลที่ตั้งค่าไว้ |
| POST | `/v1/chat/completions` | ส่งข้อความไปยัง AI provider |

ตัวอย่างคำขอ:

```json
{
  "model": "gpt-4o-mini",
  "messages": [
    {"role": "user", "content": "สวัสดี"}
  ],
  "temperature": 0.7
}
```

API ใช้รูปแบบ OpenAI Chat Completions แบบไม่ stream และส่งต่อไปยัง `AI_BASE_URL/chat/completions` พร้อม Bearer token จาก environment เท่านั้น

## การตั้งค่า

- `AI_BASE_URL`: Base URL ของ OpenAI-compatible API เช่น `https://api.openai.com/v1`
- `AI_API_KEY`: API key (เก็บใน secret/environment ของระบบ deploy เท่านั้น)
- `AI_DEFAULT_MODEL`: โมเดลเริ่มต้น
- `AI_TIMEOUT_SECONDS`: timeout ของ upstream
- `CORS_ORIGINS`: รายชื่อ origin ของ frontend คั่นด้วย comma

ห้าม commit ไฟล์ `.env` หรือเปิดเผย API keys ใน frontend, log หรือ GitHub

## แผนเชื่อมต่อระบบ

1. AI Gateway — มีโครงเริ่มต้นแล้ว รองรับ provider ที่เข้ากันได้กับ OpenAI API
2. OmniRoute — ตรวจสอบ endpoint และรูปแบบ config ของ repository ต้นทางก่อนทำ adapter
3. CrewAI — เพิ่ม orchestration service และ flow หลัง gateway ผ่านการทดสอบ
4. Agent Skills — registry, permission และ execution sandbox
5. Graphify — adapter สำหรับ knowledge graph หลังยืนยัน repository/API
6. Ponytail — ต้องยืนยันว่าเป็นโปรเจกต์ใดและมี repository/เอกสารใด
7. Frontend ภาษาไทย, authentication, database, rate limits และ deployment

## ข้อจำกัดด้านความปลอดภัย

เวอร์ชันนี้ยังไม่มี authentication, per-user quotas, rate limiting, audit logging หรือ streaming จึงควรใช้เฉพาะ local development จนกว่าจะเพิ่มมาตรการเหล่านี้ก่อนเปิดสาธารณะ
