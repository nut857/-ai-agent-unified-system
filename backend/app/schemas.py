from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    provider: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]{1,40}$")
    model: str | None = None
    messages: list[ChatMessage] = Field(min_length=1)
    temperature: float | None = Field(default=0.7, ge=0, le=2)


class ChatChoiceMessage(BaseModel):
    role: str
    content: str


class ChatChoice(BaseModel):
    index: int
    message: ChatChoiceMessage
    finish_reason: str | None = None


class ChatResponse(BaseModel):
    id: str
    object: str
    created: int
    model: str
    choices: list[ChatChoice]


class AgentRunRequest(BaseModel):
    agent_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,40}$")
    task: str = Field(min_length=1, max_length=20000)
    context: str = Field(default="", max_length=30000)
    provider: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]{1,40}$")


class WorkflowRunRequest(BaseModel):
    task: str = Field(min_length=1, max_length=20000)
    context: str = Field(default="", max_length=30000)
    provider: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]{1,40}$")


class WebSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    max_results: int = Field(default=5, ge=1, le=10)
