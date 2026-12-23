# Ultron Cloud (Render) - brain/Telegram/memory/sandbox only. NO laptop control.
import os, sqlite3, json, urllib.request
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException, Request
app=FastAPI(title="Ultron Cloud")
DATA=Path(os.environ.get("DATA_DIR","/data")); DATA.mkdir(parents=True,exist_ok=True)
def auth(h):
    tok=os.environ.get("ULTRON_CLOUD_TOKEN","")
    if not tok or h!=f"Bearer {tok}": raise HTTPException(401,"auth required")
def db():
    c=sqlite3.connect(DATA/"memory.db"); c.execute("CREATE TABLE IF NOT EXISTS m(id INTEGER PRIMARY KEY,fact TEXT)"); return c
@app.get("/health")
def health(): return {"status":"ok","mode":"cloud","laptop_control":False}
@app.post("/chat")
async def chat(req:Request, authorization:str=Header(default="")):
    auth(authorization); body=await req.json(); msg=str(body.get("message",""))[:4000]
    key=os.environ.get("GEMINI_API_KEY","")
    if not key: raise HTTPException(503,"GEMINI_API_KEY not set in Render env")
    payload=json.dumps({"contents":[{"parts":[{"text":"You are Ultron, MJ assistant. Reply Tagalog/Taglish short. Bawal hula-hula.\n"+msg}]}]}).encode()
    r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={key}",data=payload,headers={"Content-Type":"application/json"})
    data=json.load(urllib.request.urlopen(r,timeout=60))
    return {"reply":data["candidates"][0]["content"]["parts"][0]["text"]}
@app.post("/memory")
async def mem(req:Request, authorization:str=Header(default="")):
    auth(authorization); b=await req.json(); c=db(); c.execute("INSERT INTO m(fact) VALUES(?)",(str(b.get("fact",""))[:2000],)); c.commit(); return {"ok":True}
@app.get("/memory/search")
def search(q:str, authorization:str=Header(default="")):
    auth(authorization); c=db(); return {"results":[r[0] for r in c.execute("SELECT fact FROM m WHERE fact LIKE ? LIMIT 20",(f"%{q}%",))]}
