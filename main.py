from fastapi import FastAPI,Depends
from sqlalchemy.orm import Session
from  groq_client import get_conversation
from models import Message
from database import get_db,engine
from schemas import ChatRequest,ChatResponse
import uuid


app = FastAPI()

@app.post("/chat")
def chat(request : ChatRequest, db : Session = Depends(get_db)):
    session_id = request.session_id
    if session_id is None:
        session_id = str(uuid.uuid4)

    else:
        session_id = request.session_id

    old_messages = db.query(Message).filter(Message.session_id == session_id).all()
    conversation = []
    for msg in old_messages:
        conversation.append({"role" : msg.role,"content" : msg.content})

    conversation.append({"role" : "user", "content" : request.message})
    bot_reply = get_conversation(conversation)
    
    UserMsg = Message(session_id = session_id, role = "user", content = request.message)
    BotMsg = Message(session_id = session_id, role = "assistant", content = bot_reply)
    db.add(UserMsg)
    db.add(BotMsg)
    db.commit()

    return ChatResponse(response = bot_reply, session_id = session_id)




    

