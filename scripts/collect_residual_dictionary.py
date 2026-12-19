#!/usr/bin/env python3
"""Reuse verified Standard Dictionary entries; retrieve only missing local terms."""
import argparse,collections,concurrent.futures,hashlib,json,re
from pathlib import Path
from urllib.parse import urlencode
from snapshot_stdict_entries import fetch,parse_search,parse_entry,BASE
def collect(terms,out,reuse,workers=8):
 out.mkdir(parents=True,exist_ok=True);(out/'search').mkdir(exist_ok=True);(out/'entries').mkdir(exist_ok=True)
 wanted=json.loads(terms.read_text());known={};origins={}
 for path in reuse:
  d=json.loads(path.read_text())
  for w,t in d['terms'].items():
   if t['status']=='retrieval_failed':continue
   if w not in known or len(t['entries'])>len(known[w]['entries']):known[w]=t;origins[w]=str(path)
 results={w:known[w] for w in wanted if w in known};errors={}
 ambiguous={'지','기','수','것','중','사','성','론','식','제','들','가량','당','신','원','주','씨'}
 # Broad homographic nouns/suffixes need the full result page.
 for w in ambiguous:results.pop(w,None)
 missing=[w for w in wanted if w not in results]
 def one(w):
  size=100 if w in ambiguous else 10
  url=BASE+'/search/searchResult.do?'+urlencode({'searchKeyword':w,'pageUnit':size,'pageSize':size})
  name=hashlib.sha256((w+':'+str(size)).encode()).hexdigest()[:16]
  html=fetch(url,out/'search'/(name+'.html'));es=parse_search(html,w);items=[]
  for e in es:
   n=e['word_no'];s=fetch(BASE+'/search/contentViewOne.do',out/'entries'/(str(n)+'.html'),{'wordNo':n});senses=parse_entry(s)
   if not senses:raise ValueError((w,n,'no_senses'))
   items.append({**e,'url':BASE+'/search/searchView.do?'+urlencode({'wordNo':n,'searchKeywordTo':3}),'senses':senses})
  return {'status':'verified_entries' if items else 'no_exact_entry_on_search_page','query':w,'search_url':url,'entries':items}
 with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
  pending={pool.submit(one,w):w for w in missing}
  done=0
  for f in concurrent.futures.as_completed(pending):
   w=pending[f]
   try:results[w]=f.result()
   except Exception as e:errors[w]=str(e)
   done+=1
   if done%20==0 or done==len(missing):print(json.dumps({'new_queries_completed':done,'new_queries':len(missing),'errors':len(errors)},ensure_ascii=False),flush=True)
 for w,msg in errors.items():results[w]={'status':'retrieval_failed','query':w,'error':msg}
 report={'source':'Standard Korean Language Dictionary public entry content','terms':{w:results[w] for w in wanted},'errors':errors,'reused_verified_terms':sum(w in origins and w not in missing for w in wanted),'reused_term_sources':{w:origins[w] for w in wanted if w in origins and w not in missing},'public_api_credentials_used':False}
 (out/'entries.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'terms':len(wanted),'reused':report['reused_verified_terms'],'errors':errors},ensure_ascii=False),flush=True)
 return report
def merge(out,paths):
 terms={}
 for path in paths:
  d=json.loads(path.read_text())
  for w,t in d['terms'].items():
   if w not in terms or t['status']!='retrieval_failed' and (terms[w]['status']=='retrieval_failed' or len(t.get('entries',[]))>=len(terms[w].get('entries',[]))):terms[w]=t
 errors={w:t.get('error','retrieval_failed') for w,t in terms.items() if t['status']=='retrieval_failed'}
 report={'source':'Standard Korean Language Dictionary public entry content','terms':terms,'errors':errors,'public_api_credentials_used':False}
 out.mkdir(parents=True,exist_ok=True);(out/'entries.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'terms':len(terms),'errors':errors},ensure_ascii=False));return report
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--terms',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--reuse',type=Path,action='append',default=[]);p.add_argument('--workers',type=int,default=8);p.add_argument('--merge',action='store_true');a=p.parse_args()
 if a.merge:assert a.reuse;merge(a.out,a.reuse)
 else:assert a.terms;collect(a.terms,a.out,a.reuse,a.workers)
