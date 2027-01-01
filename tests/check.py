from pathlib import Path
import sys,subprocess,threading,json
sys.path.insert(0,str(Path('.').resolve()))
import LipoFeed as lf
def stub(url,method,key,body):
 if key!='test-session-only':raise ValueError()
 if method=='GET':
  assert url.endswith('/models')
  return {'data':[{'id':'mock-chat'}]}
 p=json.loads(body)
 assert url.endswith('/chat/completions')
 assert 'key' not in p and p['model']=='mock-chat' and len(p['messages'])==2
 d=json.loads(p['messages'][1]['content'])
 assert d['batches'][0]['batch']=='B1' and d['batches'][0]['drug']=='D1' and 'conditions' not in d['batches'][0]
 return {'choices':[{'message':{'content':'仅由胆固醇含量不同造成，已经证明胆固醇减少必然导致药物泄漏。'}}]}
lf.upstream=stub
for vendor in ['openai','deepseek','qwen']:
 assert lf.dispatch('models',dict(provider=vendor,workspace='abc',key='test-session-only'))['models']==['mock-chat']
s=lf.ThreadingHTTPServer(('127.0.0.1',lf.PORT),lf.Handler)
threading.Thread(target=s.serve_forever,daemon=True).start()
try:subprocess.run(['node','tests/check.cjs',*sys.argv[1:]],check=True)
finally:s.shutdown();s.server_close()


