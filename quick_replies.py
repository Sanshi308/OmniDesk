import re
ALIASES={
'FAQ01':['timing','timings','opening hours','open today','are you open','what time do you open','closing time','salon timing'],
'FAQ02':['haircut price','haircut cost','haircut charges','price of haircut'],
'FAQ03':['hair spa price','hair spa cost'], 'FAQ04':['hair colour price','hair coloring price'],
'FAQ05':['can i book an appointment','how to book','appointment booking'],
'FAQ06':['walk in','walk ins','walk in available'], 'FAQ07':['upi','payment options','accept upi','card payment'],
'FAQ08':['cancellation policy'], 'FAQ09':['bridal makeup price'], 'FAQ10':['parking','parking available'],
'FAQ11':['facial price'], 'FAQ12':['discount','any discounts','student discount'],
'FAQ13':['address','location','where is your salon located','where are you located','salon address','where is your salon'],
'FAQ14':['hello','hey','hii','hi there'], 'FAQ15':['thanks','thank you so much','thank u'],
'FAQ16':['open on sunday','sunday timing','sunday open'], 'FAQ17':['contact number','phone number','contact details']}
def normalize(text):
 words=re.findall(r'\w+',text.casefold()); return ' '.join(w for w in words if w not in {'pls','please','plz'})
def match(text,faqs):
 q=normalize(text)
 for f in faqs:
  if q and q in {normalize(x) for x in [f['question'],*ALIASES.get(f['id'],[])]}:return f
 return None
