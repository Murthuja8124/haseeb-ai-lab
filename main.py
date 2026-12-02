from pathlib import Path
from typing import Literal
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

MODEL = 'gemma:2b'
OLLAMA_URL = 'http://127.0.0.1:11434'
app = FastAPI(title='Haseeb AI Lab')
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['localhost', '127.0.0.1', 'testserver'])

class Message(BaseModel):
    role: Literal['user', 'assistant']
    content: str = Field(min_length=1, max_length=30000)

class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=100)

@app.get('/')
async def home():
    return FileResponse(Path(__file__).parent / 'static' / 'index.html')

@app.get('/api/health')
async def health():
    try:
        async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
            response = await client.get(f'{OLLAMA_URL}/api/tags')
            response.raise_for_status()
            models = response.json().get('models', [])
            ready = any(m.get('name') == MODEL or m.get('model') == MODEL for m in models)
        return {'ready': ready, 'model': MODEL, 'message': 'Model available' if ready else 'Run ollama pull gemma:2b'}
    except (httpx.HTTPError, ValueError, AttributeError):
        return {'ready': False, 'model': MODEL, 'message': 'Start the local Ollama application'}

@app.post('/api/chat')
async def chat(request: ChatRequest):
    if request.messages[-1].role != 'user' or not request.messages[-1].content.strip():
        raise HTTPException(400, 'The last message must be a nonempty user message.')
    payload = {'model': MODEL, 'messages': [m.model_dump() for m in request.messages], 'stream': False}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(300, connect=5), trust_env=False) as client:
            response = await client.post(f'{OLLAMA_URL}/api/chat', json=payload)
            if response.status_code == 404:
                raise HTTPException(503, 'Model unavailable. Run ollama pull gemma:2b.')
            response.raise_for_status()
            answer = response.json()['message']['content']
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError('Empty reply')
        return {'reply': answer, 'model': MODEL}
    except httpx.ConnectError:
        raise HTTPException(503, 'Cannot connect to Ollama. Start Ollama and try again.')
    except httpx.TimeoutException:
        raise HTTPException(504, 'Ollama timed out. Try a shorter prompt.')
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        raise HTTPException(502, 'Ollama could not generate a valid response. Check the Ollama terminal.')
