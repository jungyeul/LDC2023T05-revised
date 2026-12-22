#!/usr/bin/env python3
"""Read-only per-file Beamer displays of changed Penn HEAD or DEPREL.

Original fields 7/8 are compared with final fields 11/12. Each changed
independent token appears in one panel, with original arcs above and final arcs
below. Unchanged arcs are excluded. Both labels and roots remain explicit.
All output, corpus manifests and typesetting logs belong in ignored output.
"""
from __future__ import annotations
import argparse,collections,concurrent.futures,hashlib,json,math,re,shutil,subprocess,sys,zipfile
from pathlib import Path
from corpus_io import blocks

PREAMBLE=r'''% !TeX program = latex
% Compile with latex, then dvipdfmx. UTF-8; this source is standalone.
% Original HEAD/DEPREL: 7/8. Final HEAD/DEPREL: 11/12.
% Only tokens with a changed HEAD or DEPREL have arcs in these slides.
\documentclass[dvipdfmx,aspectratio=169]{beamer}
\usetheme{default}
\usecolortheme{default}
\usefonttheme{serif}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{footline}[frame number]
\setbeamertemplate{headline}{}
\setbeamersize{text margin left=5mm,text margin right=5mm}
\setbeamerfont{frametitle}{size=\large,series=\bfseries}
\setbeamercolor{frametitle}{fg=black}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[cjk]{kotex}
\usepackage{tikz-dependency}
\usepackage{adjustbox}
\setlength{\parindent}{0pt}
\newsavebox{\dependencybox}
\begin{document}
'''
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tex(s):
 return ''.join({'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','∼':r'\ensuremath{\sim}','→':r'\ensuremath{\rightarrow}','←':r'\ensuremath{\leftarrow}'}.get(c,c) for c in s)
def char_units(s):return sum(1 if ord(c)>255 else .30 if c.isspace() else .54 for c in s)
def display(rs,focus):
 ids=set(focus)|{int(rs[i-1][k]) for i in focus for k in (6,10)};ids.discard(0)
 # Add adjacent context only where it fills a single-token gap.
 ids|={i+1 for i in ids if i+2 in ids}
 shown=[];prev=0
 for i in sorted(ids):
  if i>prev+1:shown.append(None)
  shown.append(i);prev=i
 if max(ids)<len(rs):shown.append(None)
 return shown
def width_estimate(rs,shown):
 return sum(7 if i is None else char_units(rs[i-1][1])*8.5+2 for i in shown)+5.525*(len(shown)-1)
def lanes(edges,pos):
 occupied=[];assigned={}
 for h,i,label in sorted(edges,key=lambda e:(abs(pos[e[0]]-pos[e[1]]) if e[0] else 1000,e[1])):
  if not h:continue
  lo,hi=sorted([pos[h],pos[i]]);lane=0
  while any(lane==z and not(hi+.25<a or b+.25<lo) for a,b,z in occupied):lane+=1
  occupied.append((lo,hi,lane));assigned[i]=lane
 return assigned
def stages(rs,focus):return {stage:[(int(rs[i-1][hc]),i,rs[i-1][lc]) for i in focus] for stage,hc,lc in [('original',6,7),('revised',10,11)]}
def group_tokens(rs,changed):
 groups=[];pending=changed[:]
 while pending:
  focus=[pending.pop(0)]
  while pending and len(focus)<3:
   candidate=focus+[pending[0]];shown=display(rs,candidate);pos={i:p for p,i in enumerate(shown,1) if i is not None};ss=stages(rs,candidate)
   if len(shown)>10 or width_estimate(rs,shown)>215 or max((max(lanes(es,pos).values(),default=0) for es in ss.values()),default=0)>1:break
   focus.append(pending.pop(0))
  shown=display(rs,focus);groups.append({'focus':focus,'displayed':shown,'wide':width_estimate(rs,shown)>270})
 return groups
def pack_rows(groups):
 rows=[];row=[]
 for g in groups:
  if g['wide']:
   if row:rows.append(row);row=[]
   rows.append([g])
  else:
   row.append(g)
   if len(row)==2:rows.append(row);row=[]
 if row:rows.append(row)
 return [rows[i:i+2] for i in range(0,len(rows),2)]
def draw(rs,g,key,height):
 shown=g['displayed'];pos={i:p for p,i in enumerate(shown,1) if i is not None};ss=stages(rs,g['focus'])
 out=['% BEGIN DIAGRAM '+key,'% Original token IDs: '+json.dumps(shown),r'\begin{lrbox}{\dependencybox}',r'\begin{dependency}[dep id='+key+r',edge vertical padding=.3ex,label style={font=\bfseries\fontsize{6.3}{7}\selectfont}]',r'\begin{deptext}[column sep=.65em,font=\fontsize{8.5}{10}\selectfont]']
 out += [r' \& '.join(tex(rs[i-1][1]) if i is not None else r'$\ldots$' for i in shown)+r' \\',r' \& '.join(r'{\tiny '+str(i)+'}' if i is not None else '{}' for i in shown)+r' \\',r'\end{deptext}']
 for stage,es in ss.items():
  level=lanes(es,pos)
  for h,i,label in es:
   options=('theme=copper' if stage=='original' else 'theme=grassy,edge below')+r',label style={font=\bfseries\fontsize{6.3}{7}\selectfont}'
   if h:out.append(r'\depedge['+options+f',edge unit distance=1ex,edge height={.30+.32*level[i]:.2f}cm'+']{'+str(pos[h])+'}{'+str(pos[i])+'}{'+tex(label)+'}')
   else:
    unit=(max([.30+.32*v for v in level.values()],default=.30)+.43)/4
    out.append(r'\deproot['+options+f',edge unit distance={unit:.3f}cm'+']{'+str(pos[i])+'}{'+tex(label)+'}')
 out += [r'\end{dependency}',r'\end{lrbox}',r'\typeout{PENNBOX '+key+r' W=\the\wd\dependencybox; H=\the\ht\dependencybox; D=\the\dp\dependencybox}',r'\begin{adjustbox}{max width=\linewidth,max totalheight='+f'{height:.2f}cm'+r'}\usebox{\dependencybox}\end{adjustbox}','% END DIAGRAM '+key]
 return '\n'.join(out),{'key':key,'focus':g['focus'],'displayed':shown,'arcs':ss}
def make_file(path,out,reference=None):
 rows=list(blocks(path));name=path.name.removesuffix('.conllu');target=out/(name+'.tex');previous_sha=sha(target) if target.exists() else None;manifest={'file':path.name,'source_sha256':sha(path),'name':name,'frames':[]};counts=collections.Counter();text=PREAMBLE
 # Preserve the previously checked hand-arranged four-slide example.
 if name=='310011.fid' and reference and (reference/(name+'.tex')).exists():
  target.write_bytes((reference/(name+'.tex')).read_bytes());s=target.read_text();diagrams=[]
  for key,body in re.findall(r'% BEGIN DIAGRAM ([^\n]+)\n(.*?)% END DIAGRAM \1',s,re.S):
   sn=int(re.search(r'penn-s(\d+)-',key)[1]);shown=json.loads(re.search('% Original token IDs: (.*)',body)[1]);pos={p:i for p,i in enumerate(shown,1) if i is not None};focus=[]
   for dep in re.findall(r'\\depedge\[[^]]+\]\{\d+\}\{(\d+)\}',body):focus.append(pos[int(dep)])
   for dep in re.findall(r'\\deproot\[[^]]+\]\{(\d+)\}',body):focus.append(pos[int(dep)])
   focus=sorted(set(focus));diagrams.append({'key':key,'focus':focus,'displayed':shown,'arcs':stages(rows[sn-1][1],focus),'sentence':sn})
  for sn,(h,rs) in enumerate(rows,1):manifest['frames'].append({'source_sent_id':h['source_sent_id'],'source_sentence':sn,'diagrams':[e for e in diagrams if e['sentence']==sn]})
  manifest['preserved_hand_arranged_example']=True
 else:
  for sn,(h,rs) in enumerate(rows,1):
   changed=[int(r[0]) for r in rs if (r[6],r[7])!=(r[10],r[11])]
   if not changed:continue
   pages=pack_rows(group_tokens(rs,changed));line_estimate=math.ceil(char_units(h['text'])*8.5/425);diagram_height=1.75 if line_estimate>=4 else 1.98
   for pn,panel_rows in enumerate(pages,1):
    cont=' ('+str(pn)+'/'+str(len(pages))+')' if len(pages)>1 else '';key=f'{name.replace(".","-")}-s{sn}-page{pn}'
    text+='\n% BEGIN FRAME '+key+'\n'+r'\begin{frame}[t]{\texttt{'+tex(name)+r'}\quad 문장 '+str(h.get('source_sentence',sn))+cont+'}\n'
    text+=r'{\fontsize{7}{8}\selectfont\texttt{'+tex(h['source_sent_id'])+r'}\hfill '+tex(h.get('split',''))+r'\quad 변경 '+str(len(changed))+r'토큰}\par\vspace{1.2mm}'+'\n'
    text+=r'{\fontsize{8.5}{10.5}\selectfont '+tex(h['text'])+r'\par}\vspace{1.2mm}'+'\n'
    text+=r'{\fontsize{7}{8}\selectfont\textcolor{brown!80}{\textbf{위: 이전 (copper)}}\quad\textcolor{green!40!black}{\textbf{아래: 수정 (grassy)}}\hfill 번호: 원래 토큰 ID\quad $\ldots$: 표시 생략}\par\vspace{1mm}'+'\n'
    record={'source_sent_id':h['source_sent_id'],'source_sentence':sn,'part':pn,'parts':len(pages),'diagrams':[]};panel_n=0
    for pair in panel_rows:
     text+=r'\begin{columns}[T,onlytextwidth]'+'\n'
     for g in pair:
      panel_n+=1;size='1.0' if len(pair)==1 else '.485';text+=r'\begin{column}{'+size+r'\textwidth}'+'\n'
      label=', '.join(map(str,g['focus']));text+=r'{\fontsize{7.5}{9}\selectfont\textbf{변경 토큰 '+label+r'}}\par\vspace{.4mm}\centering'+'\n'
      rendered,d=draw(rs,g,key+f'-p{panel_n}',diagram_height);text+=rendered+'\n'+r'\end{column}'+'\n';record['diagrams'].append(d)
     text+=r'\end{columns}\vspace{1mm}'+'\n'
    text+=r'\end{frame}'+'\n% END FRAME '+key+'\n';record['end_line']=len(text.splitlines())-1;manifest['frames'].append(record)
  target.write_text(text+r'\end{document}'+'\n')
 counts.update(sentences=len(rows),modified_sentences=sum(any((r[6],r[7])!=(r[10],r[11]) for r in rs) for h,rs in rows),modified_tokens=sum((r[6],r[7])!=(r[10],r[11]) for h,rs in rows for r in rs),HEAD_changed=sum(r[6]!=r[10] for h,rs in rows for r in rs),DEPREL_changed=sum(r[7]!=r[11] for h,rs in rows for r in rs),slides=len(manifest['frames']))
 manifest['counts']=dict(counts);manifest['latex_unchanged']=previous_sha==sha(target);return manifest

def compile_file(job):
 texfile,work,out=map(Path,job);name=texfile.stem;logdir=work/name;logdir.mkdir(parents=True,exist_ok=True)
 for run in (1,2):
  p=subprocess.run(['latex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(logdir),str(texfile)],capture_output=True,text=True,cwd=out);(logdir/f'console-{run}.log').write_text(p.stdout+p.stderr)
  if p.returncode:return {'name':name,'error':'latex','returncode':p.returncode,'log':str(logdir/f'console-{run}.log')}
 log=(logdir/(name+'.log')).read_text(errors='replace');bad=re.findall(r'Overfull[^\n]*|Missing character[^\n]*|^![^\n]*',log,re.M)
 if bad:return {'name':name,'error':'typesetting','messages':bad,'log':str(logdir/(name+'.log'))}
 p=subprocess.run(['dvipdfmx','-q','-o',str(out/(name+'.pdf')),str(logdir/(name+'.dvi'))],capture_output=True,text=True);(logdir/'dvipdfmx.log').write_text(p.stdout+p.stderr)
 return {'name':name,'passed':p.returncode==0,'error':None if p.returncode==0 else p.stderr,'log':str(logdir/(name+'.log'))}

def main(a):
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);work=out/'_checks';work.mkdir(exist_ok=True)
 manifests=[make_file(p,out,a.reference) for p in sorted(a.source.glob(a.pattern))];assert manifests
 manifest={'pattern':a.pattern,'source':str(a.source.resolve()),'files':manifests,'original_columns':[7,8],'revised_columns':[11,12],'selection':'HEAD or DEPREL differs','unchanged_edges_rendered':False};(work/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'generated_files':len(manifests),'sentences':sum(m['counts']['sentences'] for m in manifests),'slides':sum(m['counts']['slides'] for m in manifests)},ensure_ascii=False),flush=True)
 if a.compile:
  results=[{'name':m['name'],'passed':True,'cached_identical_LaTeX':True,'error':None} for m in manifests if m['latex_unchanged'] and (out/(m['name']+'.pdf')).exists()]
  jobs=[(out/(m['name']+'.tex'),work,out) for m in manifests if not(m['latex_unchanged'] and (out/(m['name']+'.pdf')).exists())]
  with concurrent.futures.ProcessPoolExecutor(max_workers=a.workers) as pool:
   futures={pool.submit(compile_file,j):j for j in jobs}
   for f in concurrent.futures.as_completed(futures):r=f.result();results.append(r);print(json.dumps(r,ensure_ascii=False),flush=True)
  (work/'compile-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
  if any(not r.get('passed') for r in results):sys.exit(1)
 if any(sha(a.source/m['file'])!=m['source_sha256'] for m in manifests):raise ValueError('input changed during rendering')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--pattern',default='*1.fid.conllu');p.add_argument('--reference',type=Path);p.add_argument('--compile',action='store_true');p.add_argument('--workers',type=int,default=3);main(p.parse_args())
