from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import build_opener,HTTPRedirectHandler,Request
from pathlib import Path
import json,webbrowser,os
HOST='127.0.0.1:8367'
URL='http://'+HOST
API='https://aihubmix.com/v1'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):return None
def call(endpoint,key,data=None):
    req=Request(API+'/'+endpoint,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},data=json.dumps(data).encode() if data else None)
    with build_opener(NoRedirect).open(req,timeout=180 if data else 20) as r:return json.load(r)
def generate(role,model,prompt,key):
    if role not in ('writer','art','editor') or not key or not model or not prompt:raise ValueError()
    if role=='art':return call('images/generations',key,dict(model=model,prompt=prompt,n=1))
    return call('chat/completions',key,dict(model=model,messages=[dict(role='user',content=prompt)]))
class Handler(BaseHTTPRequestHandler):
    def reply(self,data,status=200):
        raw=isinstance(data,bytes)
        self.send_response(status)
        self.send_header('Content-Type',('text/html' if raw else 'application/json')+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(data if raw else json.dumps(data).encode())
    def do_GET(self):
        if self.headers.get('Host')!=HOST or self.path!='/':return self.reply({},404)
        self.reply(Path(__file__).with_name('settings.html').read_bytes())
    def do_POST(self):
        if self.headers.get('Host')!=HOST or self.headers.get('Origin')!=URL or self.headers.get('Content-Type')!='application/json':return self.reply({},403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<100000:raise ValueError()
            body=json.loads(self.rfile.read(size))
            if self.path=='/clear':
                self.server.key=''
                return self.reply({})
            if self.path=='/models':
                k=body.get('key') or self.server.key
                self.server.key=''
                if not k:raise ValueError()
                ids=sorted(set(m['id'] for m in call('models',k)['data'] if m.get('id')))
                if not ids:raise ValueError()
                self.server.key=k
                return self.reply(dict(ids=ids))
            if self.path=='/generate':
                return self.reply(generate(body['role'],body['model'],body['prompt'],self.server.key))
            self.reply({},404)
        except Exception:self.reply({},400)
if __name__=='__main__':
    with HTTPServer(('127.0.0.1',8367),Handler) as s:
        s.key=''
        print(URL,'Ctrl+C 停止服务并清除密钥')
        webbrowser.open(URL)
        s.serve_forever()
