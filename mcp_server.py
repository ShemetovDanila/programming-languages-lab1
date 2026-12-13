from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI()

TOOLS = [
    {"type": "function", "function": {"name": "list_md", "description": "Get list of .md files in local folder", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "read_md", "description": "Read a .md file", "parameters": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}}},
    {"type": "function", "function": {"name": "create_md", "description": "Create a new .md file", "parameters": {"type": "object", "properties": {"name": {"type": "string"}, "content": {"type": "string"}}, "required": ["name", "content"]}}}
]

class CallReq(BaseModel):
    name: str
    arguments: dict

def safe_md(name: str) -> Path:
    p = Path(name).name
    return Path(p if p.endswith(".md") else f"{p}.md")

@app.get("/tools")
async def get_tools():
    return TOOLS

@app.post("/call")
async def call_tool(req: CallReq):
    try:
        if req.name == "list_md":
            return {"result": [f.name for f in Path(".").glob("*.md")]}
        if req.name == "read_md":
            p = safe_md(req.arguments["name"])
            return {"result": p.read_text(encoding="utf-8") if p.exists() else "Error: File not found"}
        if req.name == "create_md":
            p = safe_md(req.arguments["name"])
            p.write_text(req.arguments["content"], encoding="utf-8")
            return {"result": f"Created {p.name}"}
    except Exception as e:
        return {"result": f"Error: {e}"}
    return {"result": "Unknown tool"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)