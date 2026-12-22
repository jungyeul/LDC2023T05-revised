#!/usr/bin/env python3
"""Independently verify per-file Beamer tokens/arcs against current Penn rows."""
import argparse,collections,hashlib,json,re
from pathlib import Path
from corpus_io import blocks

def unescape(s):
 for escaped,plain in [(r'\textbackslash{}','\\'),(r'\textasciitilde{}','~'),(r'\textasciicircum{}','^'),(r'\ensuremath{\sim}','∼'),(r'\ensuremath{\rightarrow}','→'),(r'\ensuremath{\leftarrow}','←'),(r'\&','&'),(r'\%','%'),(r'\$','$'),(r'\#','#'),(r'\_','_'),(r'\{','{'),(r'\}','}')]:s=s.replace(escaped,plain)
 return s

def main(a):
 manifest=json.loads((a.out/'_checks/manifest.json').read_text());stats=collections.Counter();coverage={};per_file=[]
 for file in manifest['files']:
  path=a.source/file['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==file['source_sha256'];ss={h['source_sent_id']:(h,rs) for h,rs in blocks(path)};text=(a.out/(file['name']+'.tex')).read_text();seen=collections.Counter();sentence_frames=collections.Counter();arcs=collections.Counter()
  bodies={key:body for key,body in re.findall(r'% BEGIN DIAGRAM ([^\n]+)\n(.*?)% END DIAGRAM \1',text,re.S)}
  assert text.count(r'\begin{frame}')==len(file['frames'])
  for frame in file['frames']:
   sid=frame['source_sent_id'];h,rs=ss[sid];sentence_frames[sid]+=1;assert sid in text
   for d in frame['diagrams']:
    body=bodies.pop(d['key']);ids=json.loads(re.search('% Original token IDs: (.*)',body)[1]);assert ids==d['displayed'];pos={p:i for p,i in enumerate(ids,1) if i is not None};rendered={'original':[],'revised':[]}
    display=re.search(r'\\begin\{deptext\}\[[^\]]*\]\n(.*?)\n(.*?)\n\\end\{deptext\}',body,re.S);assert display
    words=re.split(r'\s+\\&\s+',display[1].removesuffix(r' \\'));numbers=re.split(r'\s+\\&\s+',display[2].removesuffix(r' \\'));assert len(words)==len(numbers)==len(ids)
    for i,word,number in zip(ids,words,numbers):
     if i is None:assert word==r'$\ldots$' and number=='{}'
     else:assert unescape(word)==rs[i-1][1] and number==r'{\tiny '+str(i)+'}'
    def record(options,g,i,label):
     stage='revised' if 'theme=grassy' in options else 'original';assert ('theme=copper' in options)==(stage=='original');assert ('edge below' in options)==(stage=='revised');dependent=pos[int(i)];head=pos[int(g)] if g else 0;assert dependent in d['focus'];hc,lc=(10,11) if stage=='revised' else (6,7);assert (head,label)==(int(rs[dependent-1][hc]),rs[dependent-1][lc]);assert (rs[dependent-1][6],rs[dependent-1][7])!=(rs[dependent-1][10],rs[dependent-1][11]);rendered[stage].append([head,dependent,label]);arcs[stage]+=1
    for opts,head,dep,label in re.findall(r'\\depedge\[([^]]+)\]\{(\d+)\}\{(\d+)\}\{([^{}]+)\}',body):record(opts,head,dep,label)
    for opts,dep,label in re.findall(r'\\deproot\[([^]]+)\]\{(\d+)\}\{([^{}]+)\}',body):record(opts,0,dep,label)
    for stage in rendered:assert sorted(rendered[stage])==sorted(map(list,d['arcs'][stage]))
    for i in d['focus']:seen[sid,i]+=1
    stats['diagrams']+=1
  assert not bodies
  expected={(sid,int(r[0])) for sid,(h,rs) in ss.items() for r in rs if (r[6],r[7])!=(r[10],r[11])};assert set(seen)==expected and set(seen.values())=={1};assert arcs['original']==arcs['revised']==len(expected)
  assert set(sentence_frames)=={sid for sid,i in expected};assert sum(sentence_frames.values())==file['counts']['slides']
  proof={'file':file['name'],'sentences':len(ss),'modified_sentences':len(sentence_frames),'changed_tokens':len(expected),'HEAD_changed':file['counts']['HEAD_changed'],'DEPREL_changed':file['counts']['DEPREL_changed'],'slides':sum(sentence_frames.values()),'old_arcs_above_copper':arcs['original'],'new_arcs_below_grassy':arcs['revised'],'unchanged_arcs_shown':0,'coverage_complete':True}
  if a.pdf:
   import pypdfium2 as pdfium
   pdf=pdfium.PdfDocument(a.out/(file['name']+'.pdf'));assert len(pdf)==len(file['frames'])
   for page,frame in zip(pdf,file['frames']):assert frame['source_sent_id'] in page.get_textpage().get_text_range()
   pdf.close();log=(a.out/'_checks'/file['name']/(file['name']+'.log')).read_text(errors='replace');assert not re.search(r'Overfull|Missing character|^!',log,re.M)
   proof.update(PDF_matches_LaTeX=True,missing_characters=0,overfull_boxes=0)
  stats.update({k:v for k,v in proof.items() if isinstance(v,int) and not isinstance(v,bool)});per_file.append(proof)
 report={'passed':True,'files':len(per_file),'counts':dict(stats),'selection':'HEAD_ORIGINAL != HEAD_REVISED or DEPREL_ORIGINAL != DEPREL_REVISED','input_files_unchanged':True,'all_arcs_and_displayed_tokens_match_actual_corpus':True,'each_changed_token_in_exactly_one_panel':True,'all_original_arcs_above_copper':True,'all_revised_arcs_below_grassy':True,'all_modified_sentences_included':True,'per_file':per_file}
 (a.out/'_checks/validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='per_file'},ensure_ascii=False,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--pdf',action='store_true');main(p.parse_args())
