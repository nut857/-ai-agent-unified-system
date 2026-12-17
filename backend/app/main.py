from fastapi import FastAPI

app = FastAPI(
    title="AI Agent Unified System",
    description="Unified API foundation for AI models, agents, skills, and knowledge tools.",
    version="0.1.0",
)


@app.get("/")
async def root():
    return {
        "name": "AI Agent Unified System",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/health")
async def health():
    return {"status": "ok"}
