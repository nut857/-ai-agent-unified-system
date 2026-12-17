# AI Agent Unified System

แพลตฟอร์ม AI Agent แบบรวมศูนย์ มี Multi-provider gateway สำหรับ API แชตที่รองรับ OpenAI-compatible protocol และทะเบียนตรวจสอบความพร้อมของ API integrations

> สถานะ: Backend gateway รุ่น 0.3.0 — รองรับหลาย chat providers ผ่าน config กลาง แต่ยังไม่ใช่ระบบ production และ integration keys บางรายการเป็นเพียงช่องเตรียม credentials ที่ต้องพัฒนา adapter เพิ่ม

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
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

เปิด API docs ที่ http://127.0.0.1:8000/docs

## API

| Method | Endpoint | คำอธิบาย |
|---|---|---|
| GET | `/` | ข้อมูลบริการ |
| GET | `/health` | สถานะ backend |
| GET | `/v1/providers` | สถานะ provider และ integrations โดยไม่เปิดเผย secrets |
| GET | `/v1/models` | โมเดลของ chat providers ที่ตั้งค่าไว้ |
| POST | `/v1/chat/completions` | ส่งข้อความไปยัง provider ที่เลือก |

ตัวอย่างเรียก provider:

```json
{
  "provider": "openrouter",
  "model": "YOUR_MODEL_ID",
  "messages": [{"role": "user", "content": "สวัสดี"}],
  "temperature": 0.7
}
```

## ตั้งค่า Chat APIs หลายค่าย

ใช้ environment variable `AI_PROVIDERS_JSON` เป็น JSON object โดยแต่ละ provider ต้องมี `base_url`, `api_key`, `model` และต้องรองรับ OpenAI-compatible `/chat/completions` เช่น OpenAI, OpenRouter, Groq, Together หรือ endpoint compatible อื่น ๆ

ตัวอย่าง:

```json
{
  "openai": {
    "base_url": "https://api.openai.com/v1",
    "api_key": "YOUR_OPENAI_KEY",
    "model": "gpt-4o-mini"
  },
  "openrouter": {
    "base_url": "https://openrouter.ai/api/v1",
    "api_key": "YOUR_OPENROUTER_KEY",
    "model": "YOUR_OPENROUTER_MODEL"
  }
}
```

ตั้ง `AI_DEFAULT_PROVIDER=openai` เพื่อเลือก provider เริ่มต้น หรือส่ง `provider` ในแต่ละ request หากใช้ provider เดียว สามารถใช้ `AI_BASE_URL`, `AI_API_KEY`, `AI_DEFAULT_MODEL` แบบเดิมได้

## API integrations ที่เตรียมช่อง credentials

`/v1/providers` แสดงว่ามีการตั้ง key แล้วหรือยัง สำหรับ Tavily, Serper, Brave Search, Exa, Anthropic, Gemini, CrewAI, OmniRoute, Graphify และ Ponytail

**ข้อสำคัญ:** ช่อง credentials เหล่านี้ยังไม่ใช่ adapter ที่ทำงานได้ การเชื่อมจริงต้องพัฒนาและทดสอบตาม API/SDK ของแต่ละบริการ โดยเฉพาะ Graphify และ Ponytail ต้องยืนยัน repository และเอกสารต้นทางก่อน ห้ามนำ key ไปใส่ใน frontend หรือ commit ลง GitHub

## ความปลอดภัยและข้อจำกัด

- เก็บ API keys ใน environment/secrets ของ hosting เท่านั้น
- ห้ามส่ง secrets กลับจาก endpoint หรือเขียนลง log
- gateway รุ่นนี้รองรับ chat แบบไม่ stream เฉพาะ OpenAI-compatible protocol
- ยังไม่มี authentication, user quotas, rate limiting, audit logging หรือ sandbox สำหรับ skills
- อย่าเปิด public production จนกว่าจะเพิ่มมาตรการเหล่านี้และทดสอบ integrations จริง

## Roadmap

1. เพิ่ม provider adapters สำหรับ API ที่ไม่ใช่ OpenAI-compatible
2. เชื่อม search APIs และแปลงผลเป็น unified tool interface
3. เพิ่ม CrewAI orchestration และ Agent Skills แบบ allowlist/sandbox
4. เพิ่ม Graphify knowledge graph adapter หลังยืนยัน upstream project
5. เพิ่ม frontend ภาษาไทย, authentication, database, quotas และ deployment
