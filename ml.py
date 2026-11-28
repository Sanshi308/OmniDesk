import os,json,hashlib,sqlite3
from pathlib import Path
import numpy as np, joblib, requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold,cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report,confusion_matrix,accuracy_score,f1_score
ROOT=Path(__file__).parent; MODE=os.getenv('EMBEDDING_MODE','offline'); DIR=ROOT/'models'/MODE

def embed(text):
 key=hashlib.sha256(text.encode()).hexdigest(); DIR.mkdir(parents=True,exist_ok=True)
 with sqlite3.connect(DIR/'cache.db',timeout=30) as c:
  c.execute('create table if not exists cache(k text primary key,v text)'); r=c.execute('select v from cache where k=?',(key,)).fetchone()
  if r:return json.loads(r[0])
  r=requests.post('https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-001:embedContent',headers={'x-goog-api-key':os.environ['GEMINI_API_KEY']},json={'content':{'parts':[{'text':text}]}},timeout=30); r.raise_for_status(); v=r.json()['embedding']['values']; c.execute('insert or replace into cache values (?,?)',(key,json.dumps(v))); return v

def train():
 DIR.mkdir(parents=True,exist_ok=True); rows=[json.loads(l) for l in (ROOT/'data-pipeline/dataset.jsonl').read_text().splitlines()]; texts=[r['text'] for r in rows]; X=np.array([embed(t) for t in texts]) if MODE=='gemini' else texts; metrics={}
 for field,name in [('intent','intent'),('sentiment','sent')]:
  y=[r[field] for r in rows]; lr=LogisticRegression(max_iter=2000,class_weight='balanced'); model=lr if MODE=='gemini' else make_pipeline(TfidfVectorizer(ngram_range=(1,2)),lr); pred=cross_val_predict(model,X,y,cv=StratifiedKFold(5,shuffle=True,random_state=0)); labels=sorted(set(y)); metrics[field]=dict(accuracy=accuracy_score(y,pred),macro_f1=f1_score(y,pred,average='macro'),report=classification_report(y,pred,output_dict=True,zero_division=0),labels=labels,confusion=confusion_matrix(y,pred,labels=labels).tolist()); model.fit(X,y); joblib.dump(model,DIR/(name+'.joblib'))
 (DIR/'metrics.json').write_text(json.dumps(metrics,indent=2))

def classify(text,faqs):
 x=[embed(text)] if MODE=='gemini' else [text]; out={}
 for field,name in [('intent','intent'),('sentiment','sent')]:
  model=joblib.load(DIR/(name+'.joblib')); out[field]=str(model.predict(x)[0]); out[field+'_probability']=float(max(model.predict_proba(x)[0]))
 if not faqs:return dict(out,confidence=0,margin=0,faq=None)
 questions=[f['question'] for f in faqs]; alltext=[text]+questions
 if MODE=='gemini': vectors=np.array([embed(t) for t in alltext])
 else: vectors=TfidfVectorizer(ngram_range=(1,2)).fit_transform(alltext).toarray()
 scores=vectors[1:]@vectors[0]/np.maximum(np.linalg.norm(vectors[1:],axis=1)*np.linalg.norm(vectors[0]),1e-12); order=np.argsort(scores)[::-1]; return dict(out,confidence=float(np.clip(scores[order[0]],0,1)),margin=float(scores[order[0]]-(scores[order[1]] if len(order)>1 else 0)),faq=faqs[int(order[0])])
if __name__=='__main__':train()
