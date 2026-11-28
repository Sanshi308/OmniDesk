import time,logging
from store import list_records,put
from worker.processor import process
while True:
 for j in list_records('job'):
  if not j['done']:
   try:process(j);j['done']=True;put('job',j)
   except Exception:logging.exception('Job failed');time.sleep(2)
 time.sleep(.5)
