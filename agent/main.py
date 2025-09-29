from fastapi import FastAPI
from agent.handle_user_message import handle_user_message

app = FastAPI()

@app.post("/chat")
def chat(payload: dict):
    user_msg = payload.get("message")
    reply = handle_user_message(user_msg)
    return {"reply": reply}