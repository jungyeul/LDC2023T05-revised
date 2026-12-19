#!/usr/bin/env python3
"""Read public Standard Korean Language Dictionary entries without credentials.

Cache complete source pages privately; the structured export is evidence for
local annotation review, not a redistributable dictionary release.
"""
from __future__ import annotations
import argparse,concurrent.futures,hashlib,json,re,subprocess,urllib.parse
from html.parser import HTMLParser
from pathlib import Path
BASE='https://kdict.korean.go.kr/standard'

class Node:
 def __init__(self,tag='',attrs=(),parent=None):self.tag=tag;self.attrs=dict(attrs);self.parent=parent;self.children=[]
 def text(self):return ' '.join(' '.join(c.text() if isinstance(c,Node) else c for c in self.children).split())
 def walk(self):
  yield self
  for c in self.children:
   if isinstance(c,Node):yield from c.walk()
class DOM(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.root=Node();self.stack=[self.root]
 def handle_starttag(self,tag,attrs):
  n=Node(tag,attrs,self.stack[-1]);self.stack[-1].children.append(n)
  if tag not in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:self.stack.append(n)
 def handle_endtag(self,tag):
  for i in range(len(self.stack)-1,0,-1):
   if self.stack[i].tag==tag:self.stack=self.stack[:i];break
 def handle_data(self,data):
  if self.stack[-1].tag not in {'script','style'}:self.stack[-1].children.append(data)
def dom(s):p=DOM();p.feed(s);return p.root

def fetch(url,path,data=None):
 if path.exists() and path.stat().st_size>100:return path.read_text()
 cmd=['curl','--fail','--location','--silent','--show-error','--retry','1','--max-time','35']
 if data:cmd+=['--data',urllib.parse.urlencode(data)]
 cmd+=[url,'--output',str(path)+'.part']
 r=subprocess.run(cmd,capture_output=True,text=True)
 if r.returncode:raise RuntimeError(r.stderr.strip())
 Path(str(path)+'.part').replace(path);return path.read_text()

def parse_search(html,word):
 root=dom(html);found={}
 for n in root.walk():
  if n.tag!='a':continue
  href=n.attrs.get('href','');m=re.search(r'wordNo=(\d+)',href)
  if not m or 'searchView' not in href:continue
  label=n.text();lemma=re.sub(r'\d+$','',label).replace('-','').strip()
  if lemma==word:found[int(m[1])]={'word_no':int(m[1]),'headword_label':label}
 return list(found.values())

def parse_entry(html):
 root=dom(html);pos='';frame='';senses=[];last=None
 for n in root.walk():
  cls=n.attrs.get('class','').split()
  if n.tag=='span' and 'tit_noun' in cls:pos=n.text();frame=''
  if n.tag=='p' and 't_tit2' in cls:frame=n.text()
  if n.tag=='p' and 't_number' in cls:
   t=n.text()
   if t:last={'pos':pos,'common_frame':frame,'text':t,'grammar':re.findall(r'\(\((.*?)\)\)',t),'sense_example_id':None};senses.append(last)
  if n.tag=='ul' and re.fullmatch(r'senseExample\d+',n.attrs.get('id','')) and last and last['sense_example_id'] is None:
   last['sense_example_id']=int(n.attrs['id'].removeprefix('senseExample'))
   last['examples']=[x.text() for x in n.children if isinstance(x,Node) and x.tag=='li'][:3]
 return senses

def run(terms,out,workers=4):
 out.mkdir(parents=True,exist_ok=True);(out/'search').mkdir(exist_ok=True);(out/'entries').mkdir(exist_ok=True)
 words=list(json.loads(terms.read_text()));results={};errors={}
 def one(word):
  key=hashlib.sha256(word.encode()).hexdigest()[:16]
  url=BASE+'/search/searchResult.do?'+urllib.parse.urlencode({'searchKeyword':word})
  html=fetch(url,out/'search'/(key+'.html'));entries=parse_search(html,word);items=[]
  for e in entries:
   n=e['word_no'];content=fetch(BASE+'/search/contentViewOne.do',out/'entries'/(str(n)+'.html'),{'wordNo':n})
   senses=parse_entry(content)
   if not senses:raise ValueError((word,n,'entry body not loaded'))
   items.append({**e,'url':BASE+'/search/searchView.do?'+urllib.parse.urlencode({'wordNo':n,'searchKeywordTo':3}),'senses':senses})
  return word,{'status':'verified_entries' if entries else 'no_exact_entry_on_search_page','query':word,'search_url':url,'entries':items}
 with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
  futures={pool.submit(one,w):w for w in words}
  for f in concurrent.futures.as_completed(futures):
   w=futures[f]
   try:k,v=f.result();results[k]=v;print(k,len(v['entries']),'entries',flush=True)
   except Exception as e:errors[w]=str(e);print(w,'ERROR',str(e),flush=True)
 result={'source':'Standard Korean Language Dictionary public entry content','terms':{w:results.get(w,{'status':'retrieval_failed','query':w,'error':errors.get(w)}) for w in words},'errors':errors,'public_api_credentials_used':False}
 (out/'entries.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'terms':len(words),'verified':len(results),'errors':errors},ensure_ascii=False),flush=True)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--terms',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args();run(a.terms,a.out,a.workers)
