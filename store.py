import os,json,sqlite3,uuid
from pathlib import Path
MODE=os.getenv('APP_MODE','local'); DB=os.getenv('DB_PATH','/tmp/omnidesk.db')
if MODE=='azure':
 from azure.cosmos import CosmosClient
 cosmos=CosmosClient.from_connection_string(os.environ['COSMOS_CONNECTION']).get_database_client('omnidesk').get_container_client('records')
def put(kind,obj):
 obj=dict(obj,kind=kind); obj.setdefault('id',str(uuid.uuid4()))
 if MODE=='azure':cosmos.upsert_item(obj)
 else:
  with sqlite3.connect(DB,timeout=30) as c:
   c.execute('create table if not exists records(kind text,id text primary key,body text)'); c.execute('insert or replace into records values(?,?,?)',(kind,obj['id'],json.dumps(obj)))
 return obj
def list_records(kind):
 if MODE=='azure':return list(cosmos.query_items('SELECT * FROM c WHERE c.kind=@k',parameters=[{'name':'@k','value':kind}],enable_cross_partition_query=True))
 with sqlite3.connect(DB,timeout=30) as c:
  c.execute('create table if not exists records(kind text,id text primary key,body text)'); return [json.loads(r[0]) for r in c.execute('select body from records where kind=?',(kind,))]
def enqueue(job):
 if MODE=='azure':
  from azure.servicebus import ServiceBusClient,ServiceBusMessage
  with ServiceBusClient.from_connection_string(os.environ['SERVICEBUS_CONNECTION']) as c:
   with c.get_queue_sender('messages') as s:s.send_messages(ServiceBusMessage(json.dumps(job)))
 else:put('job',dict(job,id=str(uuid.uuid4()),done=False))
def faqs():
 defaults=json.loads((Path(__file__).parent/'data-pipeline/faqs.json').read_text())
 merged={f['id']:f for f in defaults}
 merged.update({f['id']:f for f in list_records('faq')})
 return list(merged.values())
