import os,uuid,hmac,hashlib,time
from datetime import datetime,timezone
from fastapi import FastAPI,Header,HTTPException,Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,Field
from store import put,list_records,enqueue,faqs
from ml import DIR
import json
app=FastAPI(title='OmniDesk'); app.add_middleware(CORSMiddleware,allow_origins=os.getenv('CORS_ORIGINS','http://localhost:3000').split(','),allow_methods=['*'],allow_headers=['*'])
def token():return hmac.new(os.getenv('AUTH_SECRET','local-demo-secret').encode(),b'owner',hashlib.sha256).hexdigest()
def auth(authorization:str=Header('')):
 if not hmac.compare_digest(authorization,'Bearer '+token()):raise HTTPException(401)
class Login(BaseModel):password:str
@app.post('/login')
def login(body:Login):
 if not hmac.compare_digest(body.password,os.getenv('OWNER_PASSWORD','demo123')):raise HTTPException(401)
 return {'token':token()}
class Message(BaseModel):channel:str='whatsapp';sender_id:str='demo';sender_name:str='Demo customer';text:str=Field(min_length=1,max_length=4000)
def receive(m,live=False,id=None):
 if m.channel not in ['telegram','whatsapp','instagram','gmail']:raise HTTPException(400,'Invalid channel')
 if id and any(x['id']==id for x in list_records('message')):return {'id':id}
 row=put('message',dict(m.model_dump(),id=id or str(uuid.uuid4()),live=live,timestamp=datetime.now(timezone.utc).isoformat(),conversation_id=m.channel+':'+m.sender_id,stage='Queued',route='pending')); enqueue({'message_id':row['id']}); return row
@app.post('/simulate',dependencies=[Depends(auth)])
def simulate(m:Message):return receive(m)
@app.post('/telegram')
def telegram(body:dict,x_telegram_bot_api_secret_token:str=Header('')):
 secret=os.getenv('TELEGRAM_WEBHOOK_SECRET','');
 if not secret or not hmac.compare_digest(secret,x_telegram_bot_api_secret_token):raise HTTPException(403)
 m=body.get('message',{}); chat=m.get('chat',{}); 
 if not m.get('text'):return {'ok':True}
 return receive(Message(channel='telegram',sender_id=str(chat['id']),sender_name=chat.get('first_name','Customer'),text=m['text']),True,'tg-'+str(body['update_id']))
@app.get('/messages',dependencies=[Depends(auth)])
def messages():return sorted(list_records('message'),key=lambda x:x['timestamp'],reverse=True)
@app.get('/faqs',dependencies=[Depends(auth)])
def get_faqs():return faqs()
class FAQ(BaseModel):id:str;topic:str;question:str;answer:str
@app.post('/faqs',dependencies=[Depends(auth)])
def save_faq(f:FAQ):
 for item in faqs():put('faq',item)
 return put('faq',f.model_dump())
@app.get('/metrics',dependencies=[Depends(auth)])
def metrics():return json.loads((DIR/'metrics.json').read_text()) if (DIR/'metrics.json').exists() else {}
class Reply(BaseModel):text:str=Field(min_length=1,max_length=4000)
@app.post('/messages/{id}/reply',dependencies=[Depends(auth)])
def reply(id:str,r:Reply):
 if not any(m['id']==id for m in list_records('message')):raise HTTPException(404)
 enqueue({'message_id':id,'manual':r.text});return {'queued':True}
@app.get('/health')
def health():return {'ok':True}

@app.get('/infrastructure',dependencies=[Depends(auth)])
def infrastructure():
 from store import MODE
 jobs=list_records('job') if MODE=='local' else []
 return {'mode':MODE,'api':'reachable','database':'reachable' if isinstance(list_records('message'),list) else 'unknown','queue':'SQLite' if MODE=='local' else 'Azure Service Bus','pending_jobs':sum(not j['done'] for j in jobs) if MODE=='local' else None,'completed_jobs':sum(j['done'] for j in jobs) if MODE=='local' else None}
