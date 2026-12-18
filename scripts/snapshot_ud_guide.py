#!/usr/bin/env python3
"""Read the public Korean UD guide without changing it."""
import argparse,concurrent.futures,hashlib,json,re,subprocess
from html.parser import HTMLParser
from pathlib import Path
BASE='https://jungyeul.github.io/k-ud-deprel/'
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.definition=[];self.title=[];self.active=None
 def handle_starttag(self,t,a):
  if t=='h1':self.active='title'
  if t=='p' and dict(a).get('class')=='definition':self.active='definition'
 def handle_endtag(self,t):
  if t in {'h1','p'}:self.active=None
 def handle_data(self,t):
  if self.active:getattr(self,self.active).append(t)
def snapshot(out,local=None):
 out.mkdir(parents=True,exist_ok=True)
 def read(name):
  if local:return (local/name).read_text()
  return subprocess.check_output(['curl','--fail','--location','--silent','--show-error',BASE+name],text=True)
 index=read('index.html');(out/'index.html').write_text(index)
 files=sorted(set(re.findall(r'<a href="([a-z-]+\.html)"><code class="tag">',index)));assert len(files)==66
 def collect(name):
  text=read(name);(out/name).write_text(text);p=Extract();p.feed(text)
  tag=re.search(r'<h1[^>]*>.*?<code[^>]*>(.*?)</code>',text,re.S).group(1)
  return {'label':tag,'page':name,'title':''.join(p.title).strip(),'definition':''.join(p.definition).strip(),'url':BASE+name,'sha256':hashlib.sha256(text.encode()).hexdigest()}
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:relations=list(pool.map(collect,files))
 (out/'relations.json').write_text(json.dumps(relations,ensure_ascii=False,indent=2)+'\n')
 print('Read 66 public relation definitions; the source website is unchanged.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--from-local',type=Path);a=p.parse_args();snapshot(a.out,a.from_local)
