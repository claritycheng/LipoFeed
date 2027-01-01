"""Local LipoFeed service. Only the bundled page and two allowlisted API operations are exposed."""
import json, os, re, secrets, sys, threading, webbrowser, time, ssl
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib import request,error

PORT=17961
HOST=f'127.0.0.1:{PORT}'
ORIGIN='http://'+HOST
TOKEN=secrets.token_urlsafe(32)
HTML=Path(__file__).with_name("LipoFeed.html").read_bytes()
def endpoint(provider,workspace):
    if provider=='openai':return 'https://api.openai.com/v1'
    if provider=='deepseek':return 'https://api.deepseek.com'
    if provider=='qwen' and re.fullmatch(r'[a-z0-9][a-z0-9-]{0,61}',workspace):
        return 'https://'+workspace+'.cn-beijing.maas.aliyuncs.com/compatible-mode/v1'
    raise ValueError()
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
def upstream(url,method,key,body):
    opener=request.build_opener(request.ProxyHandler({}),NoRedirect())
    headers={'Authorization':'Bearer '+key,'Accept':'application/json','Content-Type':'application/json'}
    req=request.Request(url,headers=headers,method=method,data=body)
    with opener.open(req,timeout=150) as response:
        data=response.read(4000001)
        if len(data)>4000000:raise ValueError()
        return json.loads(data)
def dispatch(op,d):
    key=d['key'].strip()
    if not re.fullmatch(r'[!-~]{6,2048}',key): raise ValueError()
    base=endpoint(d['provider'],d.get('workspace',''))
    if op=='models':
        out=upstream(base+'/models','GET',key,None)
        models=sorted({x['id'] for x in out['data'] if isinstance(x.get('id'),str) and re.fullmatch(r'[a-zA-Z0-9._:/-]{1,200}',x['id']) and key not in x['id']})
        return {'models':models}
    model=d['model'].strip()
    if not re.fullmatch(r'[a-zA-Z0-9._:/-]{1,200}',model):raise ValueError()
    msg=d['messages']
    if len(msg)!=2 or [x['role'] for x in msg]!=['system','user']:raise ValueError()
    payload={'model':model,'messages':[{'role':x['role'],'content':str(x['content'])} for x in msg],'stream':False}
    if d['provider']=='openai':payload['store']=False
    if d['provider']=='qwen':payload['enable_thinking']=False
    res=upstream(base+'/chat/completions','POST',key,json.dumps(payload,ensure_ascii=False).encode())
    ans=res['choices'][0]
    if ans.get('finish_reason') in ('length','content_filter'):return {'error':'incomplete'}
    content=ans['message']['content']
    if not isinstance(content,str) or not content.strip() or len(content)>60000:return {'error':'empty'}
    return {'text':content.strip().replace(key,'[redacted]')}
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,status,data,typ='application/json'):
        if not isinstance(data,bytes):data=json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type',typ+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self' https://pubchem.ncbi.nlm.nih.gov https://www.ebi.ac.uk; font-src data:; img-src data: blob:")
        self.send_header('Content-Length',str(len(data)));self.end_headers()
        try:self.wfile.write(data)
        except OSError:pass
    def do_GET(self):
        if self.headers.get('Host')!=HOST or self.path!='/':return self.reply(404,{})
        self.reply(200,HTML.replace(b'__LOCAL_SESSION__',TOKEN.encode()),'text/html')
    def do_POST(self):
        if self.headers.get('Host')!=HOST or self.headers.get('Origin')!=ORIGIN or self.headers.get('X-LipoFeed')!=TOKEN or self.headers.get_content_type()!='application/json':
            return self.reply(403,{'error':'session'})
        if self.path not in ('/ai/models','/ai/generate'):return self.reply(404,{})
        try:
            length=int(self.headers['Content-Length'])
            if not 0<length<=220000: return self.reply(413,{'error':'size'})
            d=json.loads(self.rfile.read(length))
            result=dispatch(self.path.split('/')[-1],d)
        except error.HTTPError as e: return self.reply(502,{'error':'upstream','code':e.code})
        except (OSError,TimeoutError):return self.reply(502,{'error':'network'})
        except Exception:return self.reply(400,{'error':'invalid'})
        self.reply(200,result)
if __name__=='__main__':
    try:server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    except OSError:
        print('Port 17961 is busy. Close the earlier LipoFeed window or check the port.')
        input('Press Enter to exit.');sys.exit(1)
    print('LipoFeed 5 | '+ORIGIN+'  -  Keep this window open. Press Ctrl+C to stop.')
    if '--no-browser' not in sys.argv:threading.Timer(.7,webbrowser.open,args=(ORIGIN,)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
