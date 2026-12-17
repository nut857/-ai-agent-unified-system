# AI Agent Unified System

แพลตฟอร์ม AI Agent แบบรวมศูนย์ รองรับ Multi-provider chat gateway และ Agent orchestration แบบหลายขั้นตอน

> สถานะ: Backend รุ่น 0.5.0 — รองรับ OpenAI-compatible providers, Claude Messages API, Tavily Web Search และ workflow researcher → planner → writer

## เริ่มต้นใช้งาน

ใช้ Python 3.10–3.13

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

เปิดเอกสาร API ที่ http://127.0.0.1:8000/docs

## API

| Method | Endpoint | คำอธิบาย |
|---|---|---|
| GET | / | ข้อมูลบริการ |
| GET | /health | สถานะ backend |
| GET | /v1/providers | สถานะ provider และ integrations |
| GET | /v1/models | รายชื่อโมเดลที่ตั้งค่า |
| POST | /v1/chat/completions | ส่งข้อความไปยังโมเดล |
| POST | /v1/search | ค้นเว็บด้วย Tavily |
| GET | /v1/agents | รายชื่อ Agent |
| POST | /v1/agents/run | สั่ง Agent เดี่ยวทำงาน |
| POST | /v1/workflows/research-plan-write | รัน Research → Plan → Write |

## ตั้งค่า Claude API

ใส่คีย์ใน `backend/.env`:

```env
ANTHROPIC_API_KEY=your_claude_api_key
ANTHROPIC_MODEL=claude-sonnet-5-5
# Optional: required only for organization-scoped keys that can access multiple workspaces.
ANTHROPIC_WORKSPACE_ID=
AI_DEFAULT_PROVIDER=anthropic
```

Claude ใช้ Anthropic Messages API โดยตรง ไม่ใช่ OpenAI-compatible endpoint ระบบแปลงข้อความตอบกลับให้อยู่ในรูปแบบ Chat Completions เดิมแล้ว หลังแก้ไข `.env` ให้ restart backend

เรียกใช้งานโดยส่ง `provider: "anthropic"` ไปที่ `POST /v1/chat/completions`, `POST /v1/agents/run` หรือ `POST /v1/workflows/research-plan-write` ตัวอย่าง:

```json
{
  "provider": "anthropic",
  "messages": [{"role": "user", "content": "สวัสดี Claude"}]
}
```

## Multi-provider configuration

กำหนด AI_PROVIDERS_JSON เป็น JSON object โดยแต่ละ provider มี base_url, api_key และ model และต้องรองรับ OpenAI-compatible /chat/completions ดูตัวอย่างใน .env.example

## Tavily Web Search

ตั้งค่า `TAVILY_API_KEY` ใน `backend/.env` แล้วเรียก `POST /v1/search` ด้วย `{ "query": "หัวข้อที่ต้องการค้น", "max_results": 5 }` ได้ Research Agent จะค้นเว็บให้อัตโนมัติเมื่อมี Tavily key

## สถานะ integrations

Claude และ Tavily มี adapter พร้อมใช้งานเมื่อกำหนด API key ส่วน Serper, Brave Search, Exa, Gemini, CrewAI, OmniRoute, Graphify และ Ponytail ยังต้องพัฒนา adapter แยกก่อนใช้งาน

## ข้อจำกัดและความปลอดภัย

- ห้าม commit secrets ลง GitHub หรือส่ง API keys ไป frontend
- Agent ปัจจุบันเป็น prompt-based agents ที่ทำงานผ่าน chat provider ไม่ได้รันโค้ดหรือเรียก tools ภายนอกเอง
- workflow ทำงานเรียงลำดับและใช้ผลลัพธ์ก่อนหน้าเป็น context
- ยังไม่มี authentication, rate limiting, user quotas, persistence, background jobs หรือ sandbox
- ต้องเพิ่มมาตรการเหล่านี้ก่อนเปิดให้บุคคลทั่วไปใช้งาน
