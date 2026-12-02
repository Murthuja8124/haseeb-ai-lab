from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)
real_client = httpx.AsyncClient

def fake_ollama(request):
    if request.url.path == '/api/tags':
        return httpx.Response(200, json={'models': [{'name': 'gemma:2b'}]})
    assert request.url.path == '/api/chat'
    import json
    payload = json.loads(request.content)
    assert payload['model'] == 'gemma:2b' and payload['stream'] is False
    assert payload['messages'][-1]['content'] == 'Hello'
    return httpx.Response(200, json={'message': {'content': 'Hello from test'}})

def test_routes():
    assert client.get('/').status_code == 200
    with patch.object(main.httpx, 'AsyncClient', side_effect=lambda **kw: real_client(transport=httpx.MockTransport(fake_ollama), **kw)):
        assert client.get('/api/health').json()['ready'] is True
        result = client.post('/api/chat', json={'messages':[{'role':'user','content':'Hello'}]})
        assert result.json()['reply'] == 'Hello from test'
    assert client.post('/api/chat', json={'messages':[]}).status_code == 422

def test_offline():
    def offline(request):
        raise httpx.ConnectError('offline', request=request)
    with patch.object(main.httpx, 'AsyncClient', side_effect=lambda **kw: real_client(transport=httpx.MockTransport(offline), **kw)):
        assert client.get('/api/health').json()['ready'] is False
        assert client.post('/api/chat', json={'messages':[{'role':'user','content':'Hello'}]}).status_code == 503
