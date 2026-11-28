import requests,time,os
base=os.getenv('API_URL','http://localhost:8000');token=requests.post(base+'/login',json={'password':os.getenv('OWNER_PASSWORD','demo123')}).json()['token'];h={'Authorization':'Bearer '+token}
for text,route in [('What time does the salon open?','auto'),('Your service was terrible!','alert'),('Hey, I need some help.','queue')]:
 r=requests.post(base+'/simulate',headers=h,json={'text':text});r.raise_for_status();id=r.json()['id']
 for _ in range(30):
  m=next(x for x in requests.get(base+'/messages',headers=h).json() if x['id']==id)
  if m['route']!='pending':break
  time.sleep(1)
 assert m['route']==route,m
 assert bool(m.get('replies'))==(route=='auto'),m
 print('PASS',text,route)
