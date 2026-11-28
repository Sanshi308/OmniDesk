import os,requests,uuid
from datetime import datetime,timezone
from store import put,list_records,faqs
from ml import classify
from quick_replies import match

def gate(intent,sentiment,confidence):
 if intent=='complaint' and sentiment=='negative':return 'alert','Negative complaint priority'
 if intent!='faq':return 'queue','Non-FAQ intent'
 if confidence<float(os.getenv('FAQ_THRESHOLD','0.85')):return 'queue','Low FAQ similarity'
 if sentiment=='negative':return 'alert','Negative sentiment'
 return 'auto','High confidence FAQ'
def deliver(m,text):
 if m['live'] and m['channel']=='telegram':
  r=requests.post('https://api.telegram.org/bot'+os.environ['TELEGRAM_BOT_TOKEN']+'/sendMessage',json={'chat_id':m['sender_id'],'text':text},timeout=15);r.raise_for_status()
 m.setdefault('replies',[]).append({'text':text,'timestamp':datetime.now(timezone.utc).isoformat()});m['stage']='Reply';put('message',m)
def process(job):
 m=next(x for x in list_records('message') if x['id']==job['message_id'])
 if 'manual' in job:deliver(m,job['manual']);return
 if m['route']!='pending':return
 knowledge=faqs(); exact=match(m['text'],knowledge)
 if exact:
  m.update(intent='faq',sentiment='neutral',confidence=1.0,margin=1.0,faq=exact,stage='Classified')
 else:
  m.update(classify(m['text'],knowledge),stage='Classified')
 put('message',m)
 route,rule=gate(m['intent'],m['sentiment'],m['confidence']);
 if exact:rule='Verified quick reply match'
 m.update(route=route,rule=rule,stage='Gate',suggestion=m['faq']['answer'] if m['faq'] else '')
 put('gate_log',dict(id=m['id']+'-gate',message_id=m['id'],intent=m['intent'],sentiment=m['sentiment'],confidence=m['confidence'],channel=m['channel'],route=route,timestamp=datetime.now(timezone.utc).isoformat()))
 if route=='auto':deliver(m,m['suggestion'])
 else:put('message',m)
