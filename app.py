import os,json,urllib.request,urllib.parse,concurrent.futures
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from datetime import datetime,timezone
def scan():
 def fetch(country):
  url='https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages?'+urllib.parse.urlencode({'limit':20})
  try:
   with urllib.request.urlopen(url,timeout=12) as r: data=json.load(r)
   rows=[]
   for x in data.get('releases',[]):
    t=x.get('tender',{}); v=t.get('value',{})
    if t.get('title'): rows.append({'title':t['title'],'value':v.get('amount'),'currency':v.get('currency'),'status':t.get('status'),'url': 'https://www.find-tender.service.gov.uk/Search/Results?keywords='+urllib.parse.quote(t['title']),'deadline':t.get('tenderPeriod',{}).get('endDate')})
   return {'source':country,'items':rows,'error':None}
  except Exception as e:return {'source':country,'items':[],'error':str(e)}
 return {'time':datetime.now(timezone.utc).isoformat(),'sources':[fetch('UK Find a Tender')]}
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/api/scan': body=json.dumps(scan(),ensure_ascii=False).encode(); typ='application/json'
  elif self.path=='/healthz':body=b'ok';typ='text/plain'
  else:
   with open('index.html','rb') as f:body=f.read()
   typ='text/html; charset=utf-8'
  self.send_response(200);self.send_header('Content-Type',typ);self.end_headers();self.wfile.write(body)
ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8000'))),H).serve_forever()
