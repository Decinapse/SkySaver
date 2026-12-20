import json,os,socket,secrets,subprocess as sp,time,http.client,atexit
from pathlib import Path
HOME=Path.home()
BASE=HOME/'.lmstudio/extensions/backends'
ROOT=Path(__file__).resolve().parent
def hidden(args,**kw):
    return sp.Popen(args,creationflags=sp.CREATE_NO_WINDOW,**kw)

import re
CONFIG=Path(os.environ.get('LOCALAPPDATA',HOME))/'SkySaver'/'settings.json'

def models(roots=None):
    """Search local chat weights, skipping projectors, drafts and continuation shards."""
    roots=roots or [HOME/'.lmstudio/models',HOME/'.magnitude/models/hub',HOME/'Models',
                    HOME/'.cache/huggingface/hub',Path(os.environ.get('LOCALAPPDATA',HOME))/'hermes/models']
    found=set()
    for root in roots:
        if not root.is_dir():continue
        for path in root.rglob('*.gguf'):
            n=path.name.lower()
            if re.search(r'mmproj|embed|rerank|draft|dflash|dspark|lora|vocab|whisper|vision-proj',n):continue
            if '-of-' in n and '-00001-of-' not in n:continue
            try:
                if path.is_file() and path.stat().st_size>150_000_000:found.add(path)
            except OSError:continue
    return sorted(found,key=lambda p:('qwen' not in p.name.lower(),p.stat().st_size,str(p)))

def runtimes():
    if not BASE.is_dir():return []
    dirs=['nvidia-cuda12-avx2','vulkan-avx2','avx2']
    if not (Path(os.environ['SystemRoot'])/'System32/nvcuda.dll').exists():dirs.pop(0)
    return [p for kind in dirs for p in sorted(BASE.glob('llama.cpp-win-x86_64-'+kind+'-*/llama-server.exe'),reverse=True)]

def configured():
    try:
        data=json.loads(CONFIG.read_text(encoding='utf8'))
        if isinstance(data,dict):return data
    except (OSError,ValueError):pass
    return {}

def resolve():
    cfg=configured()
    def pick(key,choices):
        if cfg.get(key):return Path(cfg[key])
        return next(iter(choices()),None)
    return pick('model',models),pick('server',runtimes)

def validate(model,server):
    if not model or not model.is_file() or model.suffix.lower()!='.gguf':
        raise ValueError('Choose a GGUF chat model in Model settings.')
    if not server or not server.is_file() or server.name.lower()!='llama-server.exe':
        raise ValueError('Choose a trusted llama-server.exe in Model settings.')
    with model.open('rb') as f:
        if f.read(4)!=b'GGUF':raise ValueError('Invalid GGUF file header.')

def configure(model,server):
    model,server=Path(model).resolve(),Path(server).resolve()
    validate(model,server)
    CONFIG.parent.mkdir(parents=True,exist_ok=True)
    CONFIG.write_text(json.dumps(dict(model=str(model),server=str(server))),encoding='utf8')

class Engine:
    proc=None
    def __init__(self):
        atexit.register(self.stop)
    def stop(self):
        p,self.proc=self.proc,None
        if p and p.poll() is None:
            p.terminate()
            p.wait(6)
    def request(self,path,data=None,timeout=2):
        c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=timeout)
        try:
            c.request('POST' if data else 'GET',path,json.dumps(data) if data else None,
                      {'Authorization':'Bearer '+self.key,'Content-Type':'application/json'})
            r=c.getresponse()
            if r.status!=200:
                raise RuntimeError('Local engine HTTP '+str(r.status)+' — clear chat or shorten input.')
            return json.loads(r.read())
        finally:
            c.close()
    def start(self):
        if self.proc and self.proc.poll() is None: return
        model,server=resolve()
        validate(model,server)
        env={k:v for k,v in os.environ.items() if k.upper() in ('PATH','SYSTEMROOT','WINDIR','APPDATA','LOCALAPPDATA','USERPROFILE','TEMP','TMP','PROGRAMDATA','PROGRAMFILES','NUMBER_OF_PROCESSORS','CUDA_PATH')}
        if 'cuda12' in server.parent.name:env['PATH']=str(BASE/'vendor/win-llama-cuda12-vendor-v2')+';'+env['PATH']
        with socket.socket() as s:
            s.bind(('127.0.0.1',0))
            self.port=s.getsockname()[1]
        self.key=secrets.token_hex(24)
        args=[str(server),'-m',str(model),'--host','127.0.0.1','--port',str(self.port),'--api-key',self.key,
              '--no-webui','--no-mmproj','--reasoning','off','-c','8192','-np','1','-ngl','auto','--no-warmup']
        CONFIG.parent.mkdir(parents=True,exist_ok=True)
        with open(CONFIG.parent/'engine.log','wb') as f:
            self.proc=hidden(args,env=env,cwd=server.parent,stdout=f,stderr=f,stdin=sp.DEVNULL)
        try:
            for _ in range(360):
                if not self.proc or self.proc.poll()!=None: break
                try:
                    self.request('/health')
                    return
                except (OSError,RuntimeError,http.client.HTTPException): time.sleep(.25)
            raise RuntimeError('Model did not start. Check %LOCALAPPDATA%/SkySaver/engine.log and Model settings.')
        except Exception:
            self.stop()
            raise
    def ask(self,messages):
        self.start()
        result=self.request('/v1/chat/completions',dict(messages=messages,temperature=.25,max_tokens=1300),150)
        answer=result['choices'][0]['message']['content'].strip()
        if not answer: raise RuntimeError('Empty reply. Try a shorter question.')
        return answer
if __name__=='__main__':
    e=Engine()
    print(e.ask([dict(role='user',content='What is 19 times 12? Just the number.')]))
    e.stop()
