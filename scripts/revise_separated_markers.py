#!/usr/bin/env python3
"""Adjudicate separated predicative/name markers without changing source tokens.

prepare/plan operate on the preceding frozen release; apply is idempotent and
validation reconstructs that exact release. Ordinary case decisions are recorded
alongside authorized two-edge pivots. Full witnesses remain in private output.
"""
from __future__ import annotations
import argparse,collections,hashlib,json,os,re,sqlite3,shutil
from pathlib import Path
from corpus_io import blocks
from assess_deprels import context,summarize_lookup,export_review_tables,write_json
from revise_penn_dependency_heads import Dictionary,align_pb,raw_tree,tree_from_rows,lexical_inventory,paired_quotations
from rejudge_auxiliary_deprels import source_projection
from rejudge_residual_deprels import stdict_evidence,sha,write_jsonl
from rejudge_open_heads import rewrite_corpus
ROOT=Path(__file__).resolve().parents[1]
FORMS={'로','으로','로서','로서의','라는','이라는','란'}
NAMES={'nominal_predication':'명사 이차 서술','name_or_nominal_modifier':'명칭·자격 수식','quoted_content':'인용 내용','category_result':'범주명 결과','source_preserved_gapping':'원본 보존 생략절'}
NORMALIZE={'알리어지다':['알려지다','알리다'],'붙이어지다':['붙여지다','붙이다'],'짓다':['구분짓다','구분하다']}
def key(e):return e['source_sent_id'],e['token_id']
def read(p):return list(map(json.loads,p.open()))
def prepare(result,heads,work,propbank,harmonised,dictionary):
 work.mkdir(parents=True,exist_ok=True)
 sentences={h['source_sent_id']:(h,rs) for p in (result/'data').glob('*.conllu') for h,rs in blocks(p)}
 candidates=sorted((sid,int(r[0])) for sid,(h,rs) in sentences.items() for r in rs if r[11]=='case' and r[1] in FORMS)
 wanted={s for s,i in candidates}
 pb={h['source_sent_id']:rs for p in (propbank/'annotations/penn').glob('*.utf8') for h,rs in blocks(p) if h['source_sent_id'] in wanted}
 evidence={e['source_sent_id']:e for e in read(heads/'sentence-evidence.jsonl') if e['source_sent_id'] in wanted}
 D=Dictionary(dictionary);cache={};out=[]
 for index,(sid,m) in enumerate(candidates,1):
  h,rs=sentences[sid];n=int(rs[m-1][10]);g=int(rs[n-1][10])
  if sid not in cache:
   mapping,misses,_=align_pb(pb[sid],rs);assert not misses
   raw=raw_tree(pb[sid],mapping,len(rs));a={int(r[0]):{'lemma':r[2],'xpos':r[4],'upos':r[3]} for r in rs}
   # Lexical dictionary is consulted before a constructional judgment.
   lex,aux,ds=lexical_inventory(a,{'original':raw},D);cache[sid]=raw,a,ds
  raw,a,ds=cache[sid];hd={int(r[0]):int(r[10]) for r in rs};node=raw[2][m];anc=[]
  while node:anc.append({'label':node.label,'span':list(node.ids)});node=node.parent
  pairs=paired_quotations(rs)
  out.append({'review_index':index,'source_sent_id':sid,'sent_id':h['sent_id'],'split':h['split'],'source_file':h['source_file'],'text':h['text'],'marker':m,'marker_form':rs[m-1][1],'content':n,'content_form':rs[n-1][1],'external':g,'external_form':rs[g-1][1] if g else 'ROOT','dictionary':summarize_lookup(ds.get(g,[])),'frames':[{'frame_id':f['frame_id'],'pattern':f['pattern'],'arguments':f['arguments']} for e in ds.get(g,[]) for f in e.get('frames',[])],'tokens':[{'id':int(r[0]),'form':r[1],'lemma':r[2],'upos':r[3],'xpos':r[4],'head':int(r[10]),'label':r[11]} for r in rs],'pair':next(([l,r] for l,r in pairs if r==m-1),None),'original_context':context(n,g,raw,hd,a) if g else None,'original_ancestors':anc,'original_projection':source_projection(raw[0]),'propbank':[p for p in evidence[sid]['propbank_roles'] if p.get('argument_head')==n or p.get('lexical_predicate')==g]})
 assert len(out)==66;write_jsonl(work/'features.jsonl',out)
 terms=set(FORMS)|{'이다','라는','로서','의'}
 for f in out:
  for d in f['dictionary']:terms.add(d['lemma']);terms.update(NORMALIZE.get(d['lemma'],[]))
 write_json(work/'stdict-terms.json',sorted(terms))

def plan(result,heads,work,dictionary,propbank,harmonised,penn):
 from validate_penn_dependency_heads import verify_raw_constituency
 specs=json.loads((ROOT/'resources/separated-marker-adjudications.json').read_text())['records'];features={(f['source_sent_id'],f['marker']):f for f in read(work/'features.jsonl')}
 std=json.loads((work/'stdict/entries.json').read_text());assert not std['errors'];D=Dictionary(dictionary);reviews=[];out=[]
 for s in specs:
  f=features[s['source_sent_id'],s['marker']];ts={t['id']:t for t in f['tokens']};m,n,g=s['marker'],s['content'],s['external'];assert (ts[m]['head'],ts[n]['head'],ts[m]['label'],ts[n]['label'])==(n,g,s['expected_marker_DEPREL'],s['expected_content_DEPREL'])
  native=f['dictionary'];norm=[];extra=[]
  for d in native:
   if d['lemma'] in NORMALIZE:
    words=NORMALIZE[d['lemma']];norm.append({'native_citation':d['lemma'],'lookup_lemmas':words,'native_annotation_changed':False});extra+=summarize_lookup([D.lookup(w) for w in words])
  ds=[]
  for d in extra+native:
   if d not in ds:ds.append(d)
  qs={d['lemma'] for d in ds}|{s['marker_form']}
  if s['marker_form']=='이라는':qs|={'이다','라는'}
  if s['marker_form']=='로서의':qs|={'로서','의'}
  assert qs<=set(std['terms']),(f['source_sent_id'],qs-set(std['terms']))
  frames=[{'frame_id':ff['frame_id'],'pattern':ff['pattern'],'arguments':ff['arguments']} for d in ds for ff in D.lookup(d['lemma']).get('frames',[]) if '-로' in ff['pattern'] or '-으로' in ff['pattern']]
  if s['source_sent_id']=='302002.fid.utf8-s00029':frames=[x for x in frames if x['frame_id']=='vv:보다:1.22.4.1'];assert frames
  span=(f.get('original_context') or {}).get('span') or next((a['span'] for a in f['original_ancestors'] if not a['label'].startswith('@')), [n,m])
  common={**s,**{k:f[k] for k in ['sent_id','split','text']},'source_file':f.get('source_file',f['source_sent_id'].split('-s')[0].replace('.utf8','.conllu')),'dictionary_first':True,'all_dictionary_candidates':ds,'lookup_normalizations':norm,'selected_frame_evidence':frames,'dictionary_frame_status':'possible_frames_checked_source_scope_selected' if any(d.get('candidate_frame_ids') for d in ds) else 'entry_present_without_frames' if any(d.get('entry_ids') for d in ds) else 'no_lexical_selector_applicable' if not ds else 'entry_absent_source_based_prediction','unique_dictionary_sense_claimed':False,'stdict_evidence':stdict_evidence(std,qs),'original_context':f['original_context'],'original_span':span,'original_category':(f['original_context']or{}).get('branch'),'original_local_projection':f['original_projection'],'existing_PropBank':f['propbank'],'pair':f['pair'],'new_empty_nodes':0,'new_PropBank_roles':0,'native_tokens_changed':False,'original_10_fields_changed':False}
  reviews.append(common)
  if not s['apply']:continue
  for i,h,lab in [(m,g,s['external_relation']),(n,m,s['content_relation'])]:
   t=ts[i];out.append({**common,'token_id':i,'form':t['form'],'head':h,'head_form':ts[h]['form'],'head_native_analysis':{k:ts[h][k] for k in ['lemma','xpos','upos']},'label':lab,'proposed_deprel':lab,'previous_head':t['head'],'previous_deprel':t['label'],'HEAD_changed':h!=t['head'],'kind':s['type'],'target':True,'status':'supported','rule':'separated_marker_'+s['type']+'__'+lab.replace(':','_'),'group':NAMES[s['type']],'governing_dictionary':ds,'direct_head_dictionary':ds if h==g else [],'governing_predicate_token':g,'governing_predicate_chain':[{'token_id':g,'form':ts[g]['form'],'lookups':ds}],'inner_dictionary':[],'harmonised_context':None})
 assert len(out)==80 and sum(r['apply'] for r in reviews)==40 and len(reviews)==66
 stats=collections.Counter();verify_raw_constituency(penn,propbank,stats)
 summary={'reviewed_markers':66,'revised_markers':40,'retained_ordinary_case_markers':26,'changed_rows':80,'affected_sentences':len({p['source_sent_id'] for p in out}),'by_type':dict(collections.Counter(r['type'] for r in reviews)),'raw_Penn_constituency_verification':dict(stats),'all_dictionary_queries_retrieved':True,'original_10_fields_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0,'protected_Penn_source_analyses_preserved':True,'existing_public_k_ud_guideline_modified':False}
 write_jsonl(work/'reviews.jsonl',reviews);write_jsonl(work/'plan.jsonl',out);write_json(work/'plan-summary.json',summary);print(json.dumps(summary,ensure_ascii=False,indent=2))

def apply(result,heads,work):
 if (result/'separated-marker-rejudgment-summary.json').exists():return validate(result,heads)
 ps={key(e):e for e in read(work/'plan.jsonl')};report=json.loads((work/'plan-summary.json').read_text());assert len(ps)==80
 before=json.loads((result/'summary.json').read_text());assert before['counts']['context_review']==0
 report.update(before_deprel_data={p.name:sha(p) for p in (result/'data').glob('*.conllu')},before_head_data={p.name:sha(p) for p in (heads/'data').glob('*.conllu')},before_records={n:sha(result/n) for n in ['token-decisions.jsonl','dictionary-example-links.jsonl']},before_head_records={n:sha(heads/n) for n in ['head-changes.jsonl','sentence-evidence.jsonl','dictionary-examples.jsonl']},head_output_relative_to_deprel='../'+heads.name)
 for name,base in [('deprel',result),('heads',heads)]:
  for n in ['summary.json','validation.json']:write_json(work/('before-'+name+'-'+n),json.loads((base/n).read_text()))
 stage=work/'apply-stage';stage.mkdir();(stage/'deprel-data').mkdir();(stage/'head-data').mkdir()
 for base,sub in [(result,'deprel-data'),(heads,'head-data')]:
  for p in (base/'data').glob('*.conllu'):(stage/sub/p.name).write_text(rewrite_corpus(p.read_text(),ps))
 prior=[];counts=collections.Counter();labels=collections.Counter();rules=collections.Counter();oldlabels=collections.Counter();diffs=collections.Counter();adopted={};examples={};rule_specs={};seen=set()
 handles={n:(stage/n).open('w') for n in ['token-decisions.jsonl','proposals.jsonl','review.jsonl','dictionary-example-links.jsonl']}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in ps:
   p=ps[k];assert (e['form'],e['head'],e['proposed_deprel'])==(p['form'],p['previous_head'],p['previous_deprel']);prior.append({'source_sent_id':k[0],'token_id':k[1],'line':line})
   e.update({f:p[f] for f in ['head','head_form','head_native_analysis','proposed_deprel','status','rule','group','reason']});e.update(predicate_lookup_status='available' if any(d.get('entry_ids') for d in (p['direct_head_dictionary'] or p['governing_dictionary'])) else 'predicate_absent_source_based_prediction' if (p['direct_head_dictionary'] or p['governing_dictionary']) else 'no_lexical_selector_applicable_to_this_relation',candidates=[p['label']],dictionary=p['all_dictionary_candidates'],dictionary_case_bindings=[],constituency={'original_penn':p['original_context'],'harmonised':p['harmonised_context']},separated_marker_revision=p);adopted[k]=e;seen.add(k);line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
  handles['token-decisions.jsonl'].write(line);handles['proposals.jsonl' if e['status']=='supported' else 'review.jsonl'].write(line)
  counts['tokens']+=1;counts[e['status']]+=1;rules[e['rule']]+=1;labels[e['proposed_deprel']]+=1;oldlabels[e['original_deprel']]+=1;diffs['label_retained' if e['original_deprel']==e['proposed_deprel'] else 'label_changed']+=1
  pool=examples.setdefault(e['rule'],[]);pool.append(e);pool.sort(key=lambda e:(len(e['text']),key(e)));del pool[2:]
 assert seen==set(ps);linked=set();linkpre=[]
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in ps:
   linkpre.append({'source_sent_id':k[0],'token_id':k[1],'line':line});p=ps[k];a=adopted[k];e.update({f:a[f] for f in ['head','proposed_deprel','status','candidates','reason','dictionary']});e.update(separated_marker_revision=p,argument_span=p['original_span'],direct_head_dictionary=p['direct_head_dictionary'],governing_dictionary=p['governing_dictionary'],governing_predicate_token=p.get('governing_predicate_token'),dictionary_case_bindings=[]);line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n';linked.add(k)
  handles['dictionary-example-links.jsonl'].write(line)
 for k in sorted(set(ps)-linked):
  a=adopted[k];p=ps[k];e={f:a[f] for f in ['source_sent_id','sent_id','source_file','split','token_id','form','head','status','proposed_deprel','candidates','reason','dictionary','text']};e.update(separated_marker_revision=p,argument_span=p['original_span'],example_usage='dependency_relation_evidence_not_new_PropBank_annotation');handles['dictionary-example-links.jsonl'].write(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n')
 for h in handles.values():h.close()
 report['new_dictionary_link_keys']=[list(k) for k in sorted(set(ps)-linked)];write_jsonl(work/'before-token-records.jsonl',prior);write_jsonl(work/'before-dictionary-links.jsonl',linkpre)
 oldedits={(e['sent_id'],e['token_id']):e for e in read(heads/'head-changes.jsonl')};edits=[];sentence_changes={};actual_changes=0
 for path in (stage/'head-data').glob('*.conllu'):
  for meta,rs in blocks(path):
   sid=meta['source_sent_id'];n=0
   for r in rs:
    i=int(r[0]);k=sid,i
    if r[6]==r[10]:continue
    n+=1
    if k not in ps:edits.append(oldedits[k]);continue
    p=ps[k];edits.append({'sent_id':sid,'public_sent_id':meta['sent_id'],'source_file':meta['source_file'],'split':meta['split'],'token_id':i,'form':r[1],'original_head':int(r[6]),'revised_head':int(r[10]),'original_deprel':r[7],'basis':{'rule':'source_reviewed_separated_marker','kind':p['kind'],'reason':p['reason'],'dictionary':p['all_dictionary_candidates'],'constituency':{'original_penn':p['original_context'],'harmonised':p['harmonised_context']}},'governor_dictionary_evidence':[]})
   sentence_changes[sid]=n;actual_changes+=n
 write_jsonl(work/'before-head-edit-records.jsonl',[{'source_sent_id':k[0],'token_id':k[1],'record':e} for k,e in oldedits.items() if k in ps]);write_jsonl(stage/'head-changes.jsonl',edits);report['current_original_to_revised_HEAD_differences']=actual_changes;report['current_changed_sentences']=sum(n>0 for n in sentence_changes.values())
 evidence_pre=[]
 for name in ['sentence-evidence.jsonl','dictionary-examples.jsonl']:
  with (stage/name).open('w') as f:
   for line in (heads/name).open():
    e=json.loads(line);sid=e.get('source_sent_id',e.get('sent_id'));which=[p for (s,i),p in ps.items() if s==sid]
    if which:
     evidence_pre.append({'file':name,'source_sent_id':sid,'annotation_id':e.get('annotation_id'),'line':line})
     if name=='sentence-evidence.jsonl':e['head_changes']=sentence_changes[sid];e['separated_marker_scopes']=[{'token_id':p['token_id'],'head':p['head'],'label':p['label'],'kind':p['kind'],'reason':p['reason']} for p in which]
     for a in e.get('propbank_roles',e.get('arguments',[])):
      k=sid,a.get('argument_head')
      if k in ps:a['final_basic_head']=ps[k]['head'];a['final_basic_arc_realised']=ps[k]['head']==a.get('syntactic_predicate_head');a['separated_marker_repair_reference']=[sid,k[1]]
     line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
    f.write(line)
 write_jsonl(work/'before-head-evidence-records.jsonl',evidence_pre)
 counts.update(files=112,sentences=5010,context_review=0,policy_review=0);assert counts['supported']==132041 and labels['_']==0
 summary=dict(before);summary.update(counts=dict(counts),supported_labels=dict(labels),original_labels=dict(oldlabels),supported_vs_original=dict(diffs),sentence_status={'fully_supported':5010,'has_review':0})
 for r in summary['rules']:r['tokens']=rules[r['id']]
 for p in ps.values():rule_specs[p['rule']]={'id':p['rule'],'status':'supported','label':p['label'],'group':p['group'],'reason':p['reason'],'tokens':rules[p['rule']]}
 summary['rules']+=list(rule_specs.values());summary['separated_marker_revision']={k:v for k,v in report.items() if not k.startswith('before_')};write_json(stage/'summary.json',summary);write_json(stage/'examples.json',examples)
 for path in (stage/'deprel-data').glob('*.conllu'):
  for meta,rs in blocks(path):
   hd={int(r[0]):int(r[10]) for r in rs};assert sum(h==0 for h in hd.values())==1
   for r in rs:
    assert (r[11]=='root')==(int(r[10])==0);j=int(r[0]);seen=set()
    while j:assert j not in seen;seen.add(j);j=hd[j]
 for p in (stage/'deprel-data').iterdir():os.replace(p,result/'data'/p.name)
 for p in (stage/'head-data').iterdir():os.replace(p,heads/'data'/p.name)
 for n in ['token-decisions.jsonl','proposals.jsonl','review.jsonl','dictionary-example-links.jsonl','summary.json','examples.json']:os.replace(stage/n,result/n)
 for n in ['head-changes.jsonl','sentence-evidence.jsonl','dictionary-examples.jsonl']:os.replace(stage/n,heads/n)
 (stage/'deprel-data').rmdir();(stage/'head-data').rmdir();stage.rmdir()
 write_jsonl(result/'separated-marker-rejudgment.jsonl',ps.values());shutil.copy2(work/'reviews.jsonl',result/'separated-marker-reviews.jsonl');write_json(result/'separated-marker-rejudgment-summary.json',report)
 backup=result/'separated-marker-preimages';backup.mkdir(exist_ok=True)
 for p in work.glob('before-*'):shutil.copy2(p,backup/p.name)
 hs=json.loads((heads/'summary.json').read_text());hs['counts'].update(changed_heads=actual_changes,changed_sentences=report['current_changed_sentences']);hs['separated_marker_revision']=summary['separated_marker_revision'];write_json(heads/'summary.json',hs)
 export_review_tables(result,summary);dictionary_links(heads,result,ps);return validate(result,heads)

def dictionary_links(heads,result,ps):
 db=sqlite3.connect(heads/'sejong-valency-with-penn-dependency-examples.sqlite')
 counts={n:db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0] for (n,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
 db.execute('CREATE TABLE IF NOT EXISTS separated_marker_examples(source_sent_id TEXT,token_id INTEGER,sent_id TEXT,split TEXT,head INTEGER,deprel TEXT,source_span_json TEXT,dictionary_candidates_json TEXT,evidence_json TEXT,PRIMARY KEY(source_sent_id,token_id))')
 for p in ps.values():
  db.execute('INSERT OR REPLACE INTO separated_marker_examples VALUES(?,?,?,?,?,?,?,?,?)',(p['source_sent_id'],p['token_id'],p['sent_id'],p['split'],p['head'],p['label'],json.dumps(p['original_span']),json.dumps(p['all_dictionary_candidates'],ensure_ascii=False),json.dumps(p,ensure_ascii=False)))
  for d in p['all_dictionary_candidates']:
   if not d.get('entry_ids'):continue
   eid=hashlib.sha256((p['source_sent_id']+':'+str(p['token_id'])+':'+d['lemma']+':separated_marker').encode()).hexdigest()[:24]
   payload={'source_sent_id':p['source_sent_id'],'token_id':p['token_id'],'argument_span':p['original_span'],'lemma':d['lemma'],'candidate_frame_ids':d.get('candidate_frame_ids',[]),'sense_status':'candidate_not_uniquely_assigned','separated_marker_revision':p}
   db.execute('INSERT OR REPLACE INTO dependency_examples VALUES(?,?,?,?,?,?,?,?)',(eid,d['lemma'],p['source_sent_id'],p['sent_id'],p['split'],p['governing_predicate_token'],p['text'],json.dumps(payload,ensure_ascii=False)))
 db.execute('CREATE TABLE IF NOT EXISTS separated_marker_reviews(source_sent_id TEXT,marker INTEGER,applied INTEGER,evidence_json TEXT,PRIMARY KEY(source_sent_id,marker))')
 for r in read(result/'separated-marker-reviews.jsonl'):db.execute('INSERT OR REPLACE INTO separated_marker_reviews VALUES(?,?,?,?)',(r['source_sent_id'],r['marker'],int(r['apply']),json.dumps(r,ensure_ascii=False)))
 db.commit();assert db.execute('SELECT count(*) FROM separated_marker_examples').fetchone()[0]==80;assert db.execute('SELECT count(*) FROM separated_marker_reviews').fetchone()[0]==66
 for n,c in counts.items():
  if n not in {'dependency_examples','separated_marker_examples','separated_marker_reviews'}:assert db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0]==c
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok';db.close()
 write_json(result/'separated-marker-dictionary-validation.json',{'passed':True,'changed_rows_linked':80,'all_marker_reviews_linked':66,'original_tables_preserved':True,'source_dictionary_unchanged':True,'original_table_counts':counts})

def validate(result,heads=None):
 if (result/'klue-policy-transfer-rejudgment-summary.json').exists():
  from apply_klue_policy_to_penn import validate as validate_current
  return validate_current(result,heads)
 report=json.loads((result/'separated-marker-rejudgment-summary.json').read_text());heads=heads or result/report['head_output_relative_to_deprel']
 ps={key(p):p for p in read(result/'separated-marker-rejudgment.jsonl')};reviews=read(result/'separated-marker-reviews.jsonl');backup=result/'separated-marker-preimages';assert len(ps)==80 and len(reviews)==66
 pre={key(x):x['line'] for x in read(backup/'before-token-records.jsonl')};back=hashlib.sha256();decisions={};states=collections.Counter();allowed={r['label'] for r in json.loads((result/'summary.json').read_text())['guide_inventory']}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);k=key(e);states[e['status']]+=1;assert e['proposed_deprel'] in allowed and e['status']=='supported'
  if k in ps:assert e['separated_marker_revision']==ps[k] and (e['head'],e['proposed_deprel'])==(ps[k]['head'],ps[k]['label']);line=pre[k]
  back.update(line.encode());decisions[k]=(e['head'],e['proposed_deprel'])
 assert back.hexdigest()==report['before_records']['token-decisions.jsonl']
 linkpre={key(x):x['line'] for x in read(backup/'before-dictionary-links.jsonl')};newkeys={tuple(k) for k in report['new_dictionary_link_keys']};b=hashlib.sha256();linked=set()
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);k=key(e);assert (e['head'],e['proposed_deprel'])==decisions[k]
  if k in ps:
   assert e['separated_marker_revision']==ps[k];linked.add(k)
   if k in newkeys:continue
   line=linkpre[k]
  b.update(line.encode())
 assert b.hexdigest()==report['before_records']['dictionary-example-links.jsonl'] and linked==set(ps)
 labels=collections.Counter();sentences=files=changes=0;changed_sids=set();rows={};headers={}
 for path in sorted((result/'data').glob('*.conllu')):
  hp=heads/'data'/path.name;files+=1
  for p,snapshot in [(path,'before_deprel_data'),(hp,'before_head_data')]:assert hashlib.sha256(rewrite_corpus(p.read_text(),ps,restore=True).encode()).hexdigest()==report[snapshot][p.name],('corpus_preimage_mismatch',p)
  current=list(blocks(path));hr=list(blocks(hp));assert len(current)==len(hr)
  for (h,rs),(hh,rr) in zip(current,hr):
   sid=h['source_sent_id'];rows[sid]={int(r[0]):r for r in rs};headers[sid]=h;assert sid==hh['source_sent_id'] and [r[:11] for r in rs]==rr;sentences+=1
   hd={int(r[0]):int(r[10]) for r in rs};assert sum(h==0 for h in hd.values())==1
   for r in rs:
    i=int(r[0]);assert len(r)==12 and decisions[sid,i]==(hd[i],r[11]);labels[r[11]]+=1;assert (r[11]=='root')==(hd[i]==0)
    if r[6]!=r[10]:changes+=1;changed_sids.add(sid)
    j=i;visited=set()
    while j:assert j not in visited,(sid,i);visited.add(j);j=hd[j]
   assert int(h['head_changes'])==sum(r[6]!=r[10] for r in rs)
 assert len(decisions)==132041 and (files,sentences)==(112,5010) and labels['_']==0 and not (result/'review.jsonl').read_text().strip()
 for a in reviews:
  rs=rows[a['source_sent_id']];m,n,g=a['marker'],a['content'],a['external']
  if a['apply']:assert (int(rs[m][10]),int(rs[n][10]),rs[m][11],rs[n][11])==(g,m,a['external_relation'],a['content_relation'])
  else:assert (int(rs[m][10]),int(rs[n][10]),rs[m][11],rs[n][11])==(n,g,a['expected_marker_DEPREL'],a['expected_content_DEPREL'])
  if a['pair']:
   l,r=a['pair'];assert int(rs[l][10])==int(rs[r][10]),('paired_quote_heads',a['source_sent_id'])
 inventory=collections.Counter();reviewed={(r['source_sent_id'],r['marker']) for r in reviews}
 for sid,rs in rows.items():
  for i,r in rs.items():
   if r[1] not in FORMS:continue
   inventory['all']+=1
   if (sid,i) in reviewed:inventory['reviewed']+=1
   else:
    assert r[11]!='case' and any(int(x[10])==i and x[11] not in {'punct','case'} for x in rs.values()),('unreviewed_marker_bypass',sid,i)
    inventory['previously_mediated']+=1
 assert inventory=={'all':119,'reviewed':66,'previously_mediated':53}
 sample=rows['302002.fid.utf8-s00029'];assert (int(sample[10][10]),int(sample[8][10]),sample[10][11],sample[8][11])==(11,10,'xcomp','xcomp')
 edits=read(heads/'head-changes.jsonl');assert len(edits)==changes==report['current_original_to_revised_HEAD_differences']
 actual={(s,int(r[0])):(int(r[6]),int(r[10])) for s,rs in rows.items() for r in rs.values() if r[6]!=r[10]};assert actual=={(e['sent_id'],e['token_id']):(e['original_head'],e['revised_head']) for e in edits}
 old={(e['file'],e['source_sent_id'],e['annotation_id']):e['line'] for e in read(backup/'before-head-evidence-records.jsonl')}
 for name in ['sentence-evidence.jsonl','dictionary-examples.jsonl']:
  b=hashlib.sha256()
  for line in (heads/name).open():
   e=json.loads(line);sid=e.get('source_sent_id',e.get('sent_id'));k=name,sid,e.get('annotation_id')
   if k in old:
    before=json.loads(old[k]);a=e.get('propbank_roles',e.get('arguments',[]));z=before.get('propbank_roles',before.get('arguments',[]));assert len(a)==len(z)
    for x,y in zip(a,z):assert {k:v for k,v in x.items() if k not in {'final_basic_head','final_basic_arc_realised','separated_marker_repair_reference'}}=={k:v for k,v in y.items() if k not in {'final_basic_head','final_basic_arc_realised','separated_marker_repair_reference'}}
    line=old[k]
   b.update(line.encode())
  assert b.hexdigest()==report['before_head_records'][name]
 proof={'passed':True,'reviewed_markers':66,'revised_markers':40,'ordinary_case_preserved':26,'changed_rows':80,'affected_sentences':report['affected_sentences'],'current_unassigned':0,'counts':{'files':files,'sentences':sentences,'tokens':sum(labels.values())},'all_graphs_single_root_acyclic':True,'two_layers_share_current_HEADs':True,'original_10_fields_and_non_target_annotations_preserved':True,'pre_stage_corpus_and_token_records_exactly_reconstructed':True,'current_labels_match_all_token_records':True,'all_changed_dictionary_links_match_final_decisions':True,'existing_PropBank_roles_and_constituency_preserved':True,'protected_original_Penn_analyses_preserved':True,'paired_quotation_scope_preserved':True,'user_example_chain':[11,10,8],'same_form_inventory':dict(inventory),'unreviewed_marker_bypass_in_inventory':0,'new_empty_nodes':0,'new_PropBank_roles':0,'current_original_to_revised_HEAD_differences':changes,'current_changed_sentences':len(changed_sids)}
 write_json(result/'separated-marker-validation.json',proof)
 for base in [result,heads]:
  v=json.loads((base/'validation.json').read_text());v.update(separated_marker_revision=proof,passed=True,legacy_checks_stage='Earlier checks are historical stage witnesses; separated_marker_revision validates the authorized current pivots and exact prior restoration.')
  if base==heads:v['counts'].update(changed_heads=changes,changed_sentences=len(changed_sids))
  write_json(base/'validation.json',v)
 print(json.dumps(proof,ensure_ascii=False,indent=2));return proof

def publish_report(result,site):
 proof=json.loads((result/'separated-marker-validation.json').read_text());rr=read(result/'separated-marker-reviews.jsonl')
 features={r['source_sent_id']:r for r in rr};data={h['source_sent_id']:(h,rs) for p in (result/'data').glob('*.conllu') for h,rs in blocks(p) if h['source_sent_id'] in features}
 chosen=[('302002.fid.utf8-s00029',10),('306004.fid.utf8-s00021',20),('306006.fid.utf8-s00005',21),('306000.fid.utf8-s00038',35),('303004.fid.utf8-s00023',16),('303006.fid.utf8-s00002',37),('320005.fid.utf8-s00040',13),('302001.fid.utf8-s00033',26)]
 examples=[]
 for sid,m in chosen:
  a=next(x for x in rr if x['source_sent_id']==sid and x['marker']==m);h,rs=data[sid]
  examples.append({k:a[k] for k in ['source_sent_id','sent_id','split','text','marker','marker_form','content','content_form','external','external_form','apply','type','reason','selected_frame_evidence','lookup_normalizations','dictionary_frame_status']}|{'current_chain':[a['external'],a['marker'],a['content']] if a['apply'] else [a['external'],a['content'],a['marker']],'actual_rows':[{'id':i,'form':rs[i-1][1],'head':int(rs[i-1][10]),'deprel':rs[i-1][11]} for i in [a['external'],a['marker'],a['content']]],'dictionary_references':[{'query':d['query'],'status':d['status'],'references':[{k:v for k,v in x.items() if k in {'word_no','headword','url','pos','sense_example_id'}} for x in d.get('references',[])]} for d in a['stdict_evidence']]})
 summary={'reviewed_markers':66,'revised_markers':40,'retained_ordinary_case_markers':26,'changed_rows':80,'affected_sentences':40,'by_type':dict(collections.Counter(a['type'] for a in rr)),'validation':proof,'examples':examples,'same_form_inventory':proof.get('same_form_inventory',{}),'scope':'Separated nominal predicative/name/content markers; ordinary case retained after dictionary and source review','before_original_to_revised_HEAD_differences':14015,'current_original_to_revised_HEAD_differences':proof['current_original_to_revised_HEAD_differences']}
 (site/'reports').mkdir(exist_ok=True);write_json(site/'reports/separated-marker-revision.json',summary)
 lines=['# 분리된 서술 보어·명칭 표지의 HEAD','', '기존 탐지기는 고·라고류를 처리했지만, 분리된 로·으로와 괄호 풀이 뒤 명칭 표지 일부를 일반 case로 남겼습니다. 이 때문에 이단자로 보다에서 보고 → 이단자로 직접 연결되는 우회가 남았습니다.','', '## 판정 기준','', '세종사전의 술어·가능 문형과 표준국어대사전의 실제 조사·어미 항목을 먼저 확인하고 Penn 원본의 보어·수식 범위와 기존 PropBank를 대조합니다. 로·으로는 인용조사로 이름을 바꾸지 않습니다. 명사 이차 서술·명칭을 매개하는 경우에 현재 기능핵 기준을 적용하며 토큰·native 품사는 보존합니다.','', '외부 지배소 → 분리 표지 → 내용 핵으로 연결합니다. 표지의 외부 관계는 구성 전체의 기능을 표시하고, 내부 관계는 통제된 명사 이차 서술 xcomp, 독립된 인용 내용 ccomp, 명칭·수식 nmod를 구별합니다. 시간·금액·비율·수단·원인·단순 자격 부가어에는 일반 case를 유지합니다. 모든 로·으로를 일괄 승격하지 않습니다.','', '## 범위와 집계','', '동일 표면형 전체 119개를 전수 확인했습니다. 기존에 중개 연결을 갖춘 53개를 보존하고, 일반 case로 남았던 66개를 개별 판정했습니다. 이 66개 가운데 40개를 수정하고 26개는 일반 격조사로 보존했습니다.','', '| 판정 | 표지 수 |','| --- | ---: |','| 명사 이차 서술 | 30 |','| 명칭·자격 수식 | 6 |','| 인용 내용 | 2 |','| 범주명 결과 | 1 |','| 원본 보존 생략절 | 1 |','| 일반 격조사 보존 | 26 |','| 검토 합계 | 66 |','', '40문장의 표지 40개에 대해 연결 두 개씩, 총 80행의 현재 HEAD·DEPREL을 수정했습니다. 원래 HEAD와 DEPREL을 포함한 첫 10열은 그대로입니다. 전체 원래 HEAD와 최종 HEAD의 차이는 14,015행에서 14,093행으로 바뀌었습니다. 이 차이의 순증가와 이번에 수정한 80행은 다른 집계입니다.','', '## 실제 예문','']
 for e in examples:
  chain=' → '.join(next(t['form'] for t in e['actual_rows'] if t['id']==i)+'_'+str(i) for i in e['current_chain'])
  lines+=['### '+('수정' if e['apply'] else '보존')+' · '+chain,'',e['text'],'', '`'+e['source_sent_id']+'` · '+e['split'],'',e['reason'],'', '| ID | FORM | 현재 HEAD | 현재 DEPREL |','| ---: | --- | ---: | --- |']
  lines+=['| '+str(t['id'])+' | '+t['form'].replace('|',r'\|')+' | '+str(t['head'])+' | '+t['deprel']+' |' for t in e['actual_rows']]
  lines+=['']
  if e['source_sent_id']=='302002.fid.utf8-s00029':lines+=['세종 문형 `vv:보다:1.22.4.1`: `X=N0-이 Y=N1-을 Z=N2-로 V`. 원본 NP-OBJ 매케인을과 NP-COMP 이단자로, 기존 `po.02` 의미역을 대조했습니다. **HEAD(로_10)=보고_11, HEAD(이단자_8)=로_10**입니다. 짝 따옴표와 이탈한의 내부 수식은 이단자에 그대로 붙습니다.','']
 lines+=['## 보존·검증','', '112파일·5,010문장·132,041행을 다시 읽어 단일 루트·순환 부재, HEAD 11열의 두 자료층 일치, 실제 DEPREL과 판정 기록 및 사전 용례 연결을 확인했습니다. 수정 전 자료와 기록을 정확하게 복원하는 검사로 첫 10열·비대상 연결·문장 순서·헤더 보존을 검증했습니다. 원본 구구조와 기존 의미역·보존 확정 Penn 3건의 원본 분석은 그대로입니다. 빈 노드나 새 의미역은 추가하지 않았습니다.','', '표준국어대사전 실제 조회 항목에는 로(조사, wordNo 421619), 으로(wordNo 473314), 로서(wordNo 421558), -라는(wordNo 100481)이 포함됩니다. 파생·축약형은 조회용 복원과 원래 형태소열 보존을 구별합니다. 알려지다는 항목이 있으나 특정 명칭 문형의 미기재를 사전 부재로 처리하지 않습니다.','', '[집계와 선별 근거](reports/separated-marker-revision.json) · [현재 기준](NEW_UD_GUIDELINES.md)','', '## 재현','', '기존 마지막 미부착 판정 단계 다음에 다음을 실행합니다. 전체 원본·사전·PropBank와 검토용 사전 조회 스냅숏은 별도 입력이며 전체 LDC 자료를 Git에 포함하지 않습니다.','', '```sh','python3 scripts/revise_separated_markers.py \\','  --result "$DEPREL_RESULT" --heads "$HEAD_RESULT" --work "$MARKER_REVIEW" \\','  --dictionary "$SEJONG_DICTIONARY" --propbank "$PENN_PROPBANK" \\','  --harmonised "$PENN_HARMONISED" --penn "$PENN_ORIGINAL_TREES" --prepare','python3 scripts/revise_separated_markers.py \\','  --result "$DEPREL_RESULT" --heads "$HEAD_RESULT" --work "$MARKER_REVIEW" \\','  --dictionary "$SEJONG_DICTIONARY" --propbank "$PENN_PROPBANK" \\','  --harmonised "$PENN_HARMONISED" --penn "$PENN_ORIGINAL_TREES" --plan --apply','python3 scripts/link_deprel_dictionary.py \\','  --source "$HEAD_RESULT/sejong-valency-with-penn-dependency-examples.sqlite" \\','  --result "$DEPREL_RESULT"','```','']
 from build_site import markdown_document_links
 (site/'SEPARATED_MARKER_REVISION.md').write_text(markdown_document_links('\n'.join(lines)+'\n'))
 return summary

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['result','heads','work','dictionary','propbank','harmonised','penn','site']:p.add_argument('--'+n,type=Path,required=n in {'result','heads'})
 for n in ['prepare','plan','apply','validate','report']:p.add_argument('--'+n,action='store_true')
 a=p.parse_args()
 if a.prepare:prepare(a.result,a.heads,a.work,a.propbank,a.harmonised,a.dictionary)
 if a.plan:plan(a.result,a.heads,a.work,a.dictionary,a.propbank,a.harmonised,a.penn)
 if a.apply:apply(a.result,a.heads,a.work)
 if a.validate:validate(a.result,a.heads)

 if a.report:publish_report(a.result,a.site or ROOT)
