from pydantic import BaseModel, Field
from typing import Literal


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)


class GenerateResponse(BaseModel):
    content: str

class AskDocumentRequest(BaseModel):
    context: str = Field(min_length=1, max_length=20000)
    question: str = Field(min_length=1, max_length=1000)

class AskDocumentResponse(BaseModel):
    content: str
    isFound: bool


class AskWithToolsRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)

class StreamChunk(BaseModel):
    type: Literal["chunk"] = "chunk"
    content: str

class StreamDone(BaseModel):
    type: Literal["done"] = "done"
    success: Literal[True] = True

class StreamError(BaseModel):
    type: Literal["error"] = "error"
    code: str
    message: str
    retryable: bool
