import json
from pathlib import Path
P=Path(__file__).parent
items=[('opening hours','What time does the salon open?','We open daily from 10 AM to 8 PM.'),('haircut pricing','How much is a haircut?','Haircuts start at ₹499.'),('hair spa','How much is hair spa?','Hair spa starts at ₹999.'),('hair colouring','What is the hair colouring price?','Hair colouring starts at ₹1499.'),('appointment process','How do I book an appointment?','Contact the salon to book an appointment.'),('walk-ins','Do you accept walk-ins?','Walk-ins are subject to availability.'),('payment methods','Do you accept UPI?','We accept cash, cards and UPI.'),('cancellation','What is your cancellation policy?','Please inform us 24 hours in advance.'),('bridal makeup','How much is bridal makeup?','Bridal makeup starts at ₹7999.'),('parking','Is parking available?','Complimentary parking is available.'),('facial services','What is the facial price?','Facials start at ₹799.'),('discounts','Is there a student discount?','Students receive 10% off with valid ID.')]
faqs=[dict(id=f'FAQ{i+1:02}',topic=t,question=q,answer=a) for i,(t,q,a) in enumerate(items)]
rows=[]
def add(text,intent,sentiment,faq_id=None):
 rows.append(dict(text=text,intent=intent,sentiment=sentiment,faq_id=faq_id,channel=['telegram','whatsapp','instagram'][len(rows)%3],expected_route='alert' if intent=='complaint' and sentiment=='negative' else 'auto' if intent=='faq' and sentiment!='negative' else 'alert' if intent=='faq' else 'queue'))
for f in faqs:
 for prefix,s in [('', 'neutral'),('Please tell me: ','neutral'),('Love your salon! ','positive'),('Thanks! ','positive'),('I am frustrated. ','negative'),('Quick question: ','neutral')]: add(prefix+f['question'],'faq',s,f['id'])
for service in ['haircut','facial','hair spa','makeup','colouring','trim','styling','manicure','pedicure','consultation']:
 for template in ['Book a {} for tomorrow.','Reserve a {} for me today.','I need an appointment for {} on Friday.']: add(template.format(service),'booking','neutral')
 for template in ['Your {} service was terrible!','I hate the {} I received.','Very disappointed with my {}.']: add(template.format(service),'complaint','negative')
 for template in ['Loved my {}, thank you!','Amazing {} today!','Excellent {}, great work!']: add(template.format(service),'other','positive')
for t in ['Hey, I need some help.','Hello','Can you help me?','Anyone there?','I have a question','Please contact me','Hi there','Good morning','Just checking in','Can we talk?','Need information','Are you there?','Please respond','I need assistance','Hello team','One question','Message me','I am here','Checking something','Could you assist?']: add(t,'other','neutral')
add('Your service was terrible!','complaint','negative')
(P/'faqs.json').write_text(json.dumps(faqs,indent=2,ensure_ascii=False)); (P/'dataset.jsonl').write_text('\n'.join(json.dumps(r,ensure_ascii=False) for r in rows)+'\n')
assert len(rows)>=150 and len({r['text'] for r in rows})==len(rows)
