import os, json
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import httpx, uvicorn

app = FastAPI()

env_file = Path(".env")
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))

API_KEY = os.environ["LLM_API_KEY"]
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
LLM_API_URL = os.getenv("LLM_API_URL", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions")
MCP_URL = os.getenv("MCP_URL", "http://127.0.0.1:8001")

@app.get("/")
async def index():
    return HTMLResponse(Path("index.html").read_text(encoding="utf-8"))

async def ask_llm(client: httpx.AsyncClient, messages: list, tools: list) -> dict:
    payload = {"model": LLM_MODEL, "messages": messages}
    if tools:
        payload["tools"] = tools
    r = await client.post(
        LLM_API_URL,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json=payload,
        timeout=60.0
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    messages = [{"role": "system", "content": "You are a helpful AI assistant with access to local .md files via tools."}]
    async with httpx.AsyncClient() as client:
        try:
            tools = (await client.get(f"{MCP_URL}/tools")).json()
        except Exception:
            tools = []
        try:
            while True:
                user_msg = await ws.receive_text()
                messages.append({"role": "user", "content": user_msg})
                while True:
                    msg = await ask_llm(client, messages, tools)
                    messages.append(msg)
                    if not msg.get("tool_calls"):
                        await ws.send_text(msg.get("content") or "")
                        break
                    for tc in msg["tool_calls"]:
                        fn = tc["function"]
                        args = json.loads(fn["arguments"] or "{}")
                        res = await client.post(f"{MCP_URL}/call", json={"name": fn["name"], "arguments": args})
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc["id"],
                            "content": json.dumps(res.json(), ensure_ascii=False)
                        })
        except WebSocketDisconnect:
            pass

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)