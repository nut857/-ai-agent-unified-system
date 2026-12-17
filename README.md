# AI Agent Unified System

แพลตฟอร์ม AI Agent แบบรวมศูนย์ รองรับ Multi-provider chat gateway และ Agent orchestration แบบหลายขั้นตอน

> สถานะ: Backend รุ่น 0.4.0 — มี Agent registry, endpoint สำหรับรัน Agent เดี่ยว และ workflow researcher → planner → writer โดยต้องตั้งค่า chat provider ก่อนใช้งาน

## เริ่มต้นใช้งาน

ใช้ Python 3.10–3.13

\`\`\`bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
\`\`\`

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

## ตัวอย่างสั่ง Agent

\`\`\`json
{
  "agent_id": "researcher",
  "task": "วิเคราะห์แนวทางสร้างเว็บ AI ภาษาไทย",
  "context": "เน้นเริ่มต้นด้วยต้นทุนต่ำ",
  "provider": "openai"
}
\`\`\`

## ตัวอย่าง workflow หลาย Agent

\`\`\`json
{
  "task": "วางแผนสร้างแพลตฟอร์ม AI Agent ภาษาไทย",
  "context": "ต้องรองรับผู้ใช้หลายคนและมีระบบจัดการ API",
  "provider": "openai"
}
\`\`\`

workflow จะส่งผลลัพธ์จาก Research Agent ไปให้ Planning Agent และส่งต่อให้ Writing Agent ตามลำดับ ทั้งหมดใช้ provider ที่เลือก

## Multi-provider configuration

กำหนด AI_PROVIDERS_JSON เป็น JSON object โดยแต่ละ provider มี base_url, api_key และ model ต้องรองรับ OpenAI-compatible /chat/completions ตัวอย่างดูใน .env.example

## Tavily Web Search

ตั้งค่า `TAVILY_API_KEY` ใน `backend/.env` แล้วเรียก `POST /v1/search` ด้วย `{ "query": "หัวข้อที่ต้องการค้น", "max_results": 5 }` ได้ Research Agent จะค้นเว็บให้อัตโนมัติเมื่อมี Tavily key ตั้งค่าไว้ หากไม่มี key จะทำงานจาก context ที่ได้รับและไม่กล่าวอ้างว่าค้นเว็บแล้ว

## สถานะ integrations

Tavily มี adapter สำหรับ Web Search แล้ว โดย Research Agent จะค้นเว็บอัตโนมัติเมื่อกำหนด TAVILY_API_KEY ส่วน Serper, Brave Search, Exa, Anthropic, Gemini, CrewAI, OmniRoute, Graphify และ Ponytail ยังเป็นช่องเตรียม credentials ที่ต้องพัฒนา adapter แยกก่อนใช้งาน

## ข้อจำกัดและความปลอดภัย

- ห้าม commit secrets ลง GitHub หรือส่ง API keys ไป frontend
- Agent ปัจจุบันเป็น prompt-based agents ที่ทำงานผ่าน chat provider ไม่ได้รันโค้ดหรือเรียก tools ภายนอกเอง
- workflow ทำงานเรียงลำดับและใช้ผลลัพธ์ก่อนหน้าเป็น context
- ยังไม่มี authentication, rate limiting, user quotas, persistence, background jobs หรือ sandbox
- ต้องเพิ่มมาตรการเหล่านี้ก่อนเปิดให้บุคคลทั่วไปใช้งาน
