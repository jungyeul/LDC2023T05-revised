#!/usr/bin/env python3
"""Apply individually reviewed Penn HEAD/DEPREL repairs with reversible evidence."""
from __future__ import annotations
import argparse,collections,hashlib,json,os,re,sqlite3,shutil
from pathlib import Path
from corpus_io import blocks
from assess_deprels import context,summarize_lookup,export_review_tables,write_json
from revise_penn_dependency_heads import Dictionary,align_pb,raw_tree,tree_from_rows,lexical_inventory
from rejudge_auxiliary_deprels import source_projection
from rejudge_residual_deprels import stdict_evidence,sha,write_jsonl
ROOT=Path(__file__).resolve().parents[1]
NAMES={'adverbial_clause':'부가절의 지배 범위','oblique_scope':'명사형 부가어의 지배 범위','coordination':'대등·상관접속','gapping':'원본의 술어 생략','nominal_predication':'실제 명사 술어','relative_nominal':'관형절과 명사 핵','range_expression':'범위 표현','name_scope':'인명·직함·약칭','gapping_preserved_source':'원본 보존 생략절','reported_coordination':'인용 내용의 병렬'}
def key(e):return e['source_sent_id'],e['token_id']
def read(p):return list(map(json.loads,p.open()))
def prepare(result,heads,work,propbank,harmonised,dictionary):
 work.mkdir(parents=True,exist_ok=True);p=work/'targets-initial.jsonl'
 if not p.exists():
  xs=read(result/'review.jsonl');assert len(xs)==113;write_jsonl(p,xs)
 xs=read(p);wanted={x['source_sent_id'] for x in xs}
 rows={h['source_sent_id']:(h,r) for p in (result/'data').glob('*.conllu') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 pb={h['source_sent_id']:r for p in (propbank/'annotations/penn').glob('*.utf8') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 harm={h['source_sent_id']:r for p in harmonised.glob('*.conll9') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 ev={x['source_sent_id']:x for x in read(heads/'sentence-evidence.jsonl') if x['source_sent_id'] in wanted};D=Dictionary(dictionary);cache={};out=[]
 for index,e in enumerate(xs,1):
  sid,i=key(e);meta,rs=rows[sid]
  if sid not in cache:
   mapping,misses,_=align_pb(pb[sid],rs);assert not misses
   tree=raw_tree(pb[sid],mapping,len(rs));aa={int(r[0]):{'lemma':r[2],'xpos':r[4],'upos':r[3]} for r in rs};lex,aux,ds=lexical_inventory(aa,{'original':tree},D);cache[sid]=tree,aa,ds
  tree,aa,ds=cache[sid];node=tree[2][i];anc=[]
  while node:
   if not node.label.startswith('@'):anc.append({'label':node.label,'span':list(node.ids),'projection':source_projection(node)})
   node=node.parent
  tokens=[{'id':int(r[0]),'form':r[1],'lemma':r[2],'xpos':r[4],'upos':r[3],'head':int(r[10]),'deprel':r[11],'original_head':int(r[6]),'original_deprel':r[7],'dictionary':summarize_lookup(ds.get(int(r[0]),[]))} for r in rs]
  out.append({'index':index,'initial':e,'headers':meta,'tokens':tokens,'ancestors':anc,'source_evidence':ev[sid]})
 write_jsonl(work/'features.jsonl',out)

def plan(result,heads,work,dictionary,propbank,harmonised,penn,queries_only=False):
 from validate_penn_dependency_heads import verify_raw_constituency
 specs=json.loads((ROOT/'resources/open-head-deprel-adjudications.json').read_text())['records'];fs=read(work/'features.jsonl');features={f['initial']['source_sent_id']:f for f in fs};assert len(fs)==113
 std=json.loads((work/'stdict/entries.json').read_text()) if (work/'stdict/entries.json').exists() else {'terms':{},'errors':{}};assert not std['errors'];D=Dictionary(dictionary)
 rows={h['source_sent_id']:(h,r) for p in (result/'data').glob('*.conllu') for h,r in blocks(p) if h['source_sent_id'] in features}
 pb={h['source_sent_id']:r for p in (propbank/'annotations/penn').glob('*.utf8') for h,r in blocks(p) if h['source_sent_id'] in features}
 harm={h['source_sent_id']:r for p in harmonised.glob('*.conll9') for h,r in blocks(p) if h['source_sent_id'] in features}
 new={sid:{int(r[0]):int(r[10]) for r in rs} for sid,(meta,rs) in rows.items()}
 for s in specs:new[s['source_sent_id']][s['token_id']]=s['head']
 cache={};out=[];terms=set();missing=set()
 extra={'name_scope':{'전'},'coordination':{'그리고','혹은','아니다','뿐'},'nominal_predication':{'이다'},'adverbial_clause':{'관련하다'},'oblique_scope':{'때문','경우'}}
 for s in specs:
  sid,i=key(s);h=s['head'];meta,rs=rows[sid];assert (rs[i-1][1],int(rs[i-1][10]),rs[i-1][11])==(s['form'],s['previous_head'],s['previous_deprel'])
  if sid not in cache:
   mapping,misses,_=align_pb(pb[sid],rs);assert not misses
   raw=raw_tree(pb[sid],mapping,len(rs));ht=tree_from_rows(harm[sid]) if sid in harm else None;aa={int(r[0]):{'lemma':r[2],'xpos':r[4],'upos':r[3]} for r in rs}
   lex,aux,ds=lexical_inventory(aa,{'original':raw},D);cache[sid]=raw,ht,aa,ds
  raw,ht,aa,ds=cache[sid]
  def lookup(j):return [d for d in summarize_lookup(ds.get(j,[])) if not (d['lemma']=='이다' and 'CO' in aa[j]['xpos'].split('+'))]
  chain=[];j=h;seen=set()
  while j and j not in seen:
   seen.add(j);chain.append({'token_id':j,'form':rs[j-1][1],'lookups':lookup(j)})
   if lookup(j) and any(d.get('candidate_frame_ids') for d in lookup(j)):break
   j=new[sid][j]
  governing=next((x['lookups'] for x in chain if x['lookups']),[]);inner=lookup(i);direct=lookup(h)
  queries={d['lemma'] for d in inner+direct+governing if d.get('lemma')}|extra.get(s['kind'],set());restored=[]
  if '가능하어지다' in queries:queries|={'가능해지다','가능하다','지다'};restored=summarize_lookup([D.lookup(w) for w in ['가능해지다','가능하다','지다']])
  terms|=queries;missing|=queries-set(std['terms']);cc=context(i,h,raw,new[sid],aa);hc=context(i,h,ht,new[sid],aa) if ht else None
  node=raw[2][i]
  while node.parent and h not in node.parent.ids:node=node.parent
  par=node.parent or node;roles=[p for p in features[sid]['source_evidence']['propbank_roles'] if i in p.get('argument_tokens',[]) or p.get('argument_head')==i or p.get('lexical_predicate') in {i,h}]
  possible=[]
  for d in inner+direct+governing+restored:
   if d not in possible:possible.append(d)
  status='possible_frames_checked_source_scope_selected' if any(d.get('candidate_frame_ids') for d in possible) else 'entry_present_without_frames' if any(d.get('status')=='entry_without_frames' for d in possible) else 'no_lexical_selector_applicable' if not possible else 'entry_absent_source_based_prediction'
  out.append({**s,**{k:meta[k] for k in ['sent_id','split','text']},'source_file':meta['source_file'],'proposed_deprel':s['label'],'status':'supported','rule':'open_head_'+s['kind']+'__'+s['label'].replace(':','_'),'group':NAMES[s['kind']],
   'dictionary_first':True,'governing_dictionary':governing,'governing_predicate_chain':chain,'governing_predicate_token':next((x['token_id'] for x in chain if x['lookups']),None),'direct_head_dictionary':direct,'inner_dictionary':inner,'restored_dictionary_candidates':restored,'all_dictionary_candidates':possible,'dictionary_frame_status':status,'unique_dictionary_sense_claimed':False,
   'lookup_normalizations':[{'native_citation':'가능하어지다','lookup_lemma':'가능해지다','component_lookups':['가능하다','지다'],'native_annotation_changed':False}] if restored else [],
   'stdict_evidence':stdict_evidence(std,queries) if not (queries-set(std['terms'])) else [],'original_context':cc,'harmonised_context':hc,'original_span':list(node.ids),'original_category':node.label,'original_local_projection':source_projection(par),'existing_PropBank':roles,
   'HEAD_changed':h!=s['previous_head'],'new_empty_nodes':0,'new_PropBank_roles':0,'native_tokens_changed':False,'original_10_fields_changed':False,'head_native_analysis':aa[h]})
 if queries_only:
  write_json(work/'stdict-terms.json',sorted(terms));print(json.dumps({'actual_queries':len(terms),'not_in_snapshot':len(missing)},ensure_ascii=False));return
 if missing:write_json(work/'missing-dictionary-terms.json',sorted(missing));raise ValueError(('actual_dictionary_queries_required',sorted(missing)))
 assert len(out)==147 and sum(p['target'] for p in out)==113 and len({key(p) for p in out})==147
 stats=collections.Counter();verify_raw_constituency(penn,propbank,stats)
 for sid,hd in new.items():
  assert sum(h==0 for h in hd.values())==1
  for j in hd:
   seen=set()
   while j:assert j not in seen,(sid,j);seen.add(j);j=hd[j]
 summary={'targets':113,'supported':113,'remaining':0,'target_HEAD_changes':sum(p['HEAD_changed'] for p in out if p['target']),'companion_repairs':sum(not p['target'] for p in out),'companion_HEAD_changes':sum(p['HEAD_changed'] for p in out if not p['target']),'HEAD_changes':sum(p['HEAD_changed'] for p in out),'affected_sentences':len(features),'target_by_type':dict(collections.Counter(p['kind'] for p in out if p['target'])),'target_by_relation':dict(collections.Counter(p['label'] for p in out if p['target'])),'all_repairs_by_relation':dict(collections.Counter(p['label'] for p in out)),'type_names':NAMES,'raw_Penn_constituency_verification':dict(stats),'stdict_queries':len(terms),'all_dictionary_queries_retrieved':True,'original_10_fields_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0,'protected_Penn_source_analyses_preserved':True,'existing_public_k_ud_guideline_modified':False}
 write_jsonl(work/'plan.jsonl',out);write_json(work/'plan-summary.json',summary);print(json.dumps(summary,ensure_ascii=False,indent=2))

def rewrite_corpus(text,ps,restore=False):
 out=[]
 for block in text.split('\n\n'):
  if not block.strip():out.append(block);continue
  lines=block.splitlines(keepends=True);sid=next(l.strip().split(' = ',1)[1] for l in lines if l.startswith('# source_sent_id = '));changed=False;count=0
  for n,line in enumerate(lines):
   if not line.strip() or line.startswith('#'):continue
   r=line.rstrip('\n').split('\t');k=sid,int(r[0]);assert len(r) in {11,12}
   if k in ps:
    p=ps[k];r[10]=str(p['previous_head'] if restore else p['head'])
    if len(r)==12:r[11]=p['previous_deprel'] if restore else p['label']
    lines[n]='\t'.join(r)+ ('\n' if line.endswith('\n') else '');changed=True
   count+=r[6]!=r[10]
  if changed:lines=[re.sub(r'(# head_changes = )\d+',lambda m:m[1]+str(count),l) if l.startswith('# head_changes = ') else l for l in lines]
  out.append(''.join(lines))
 return '\n\n'.join(out)

def apply(result,heads,work):
 if (result/'open-head-rejudgment-summary.json').exists():return validate(result,heads)
 ps={key(e):e for e in read(work/'plan.jsonl')};report=json.loads((work/'plan-summary.json').read_text());assert len(ps)==147
 before=json.loads((result/'summary.json').read_text());assert before['counts']['context_review']==113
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
   e.update({f:p[f] for f in ['head','head_form','head_native_analysis','proposed_deprel','status','rule','group','reason']});e.update(predicate_lookup_status='available' if any(d.get('entry_ids') for d in (p['direct_head_dictionary'] or p['governing_dictionary'])) else 'predicate_absent_source_based_prediction' if (p['direct_head_dictionary'] or p['governing_dictionary']) else 'no_lexical_selector_applicable_to_this_relation',candidates=[p['label']],dictionary=p['all_dictionary_candidates'],dictionary_case_bindings=[],constituency={'original_penn':p['original_context'],'harmonised':p['harmonised_context']},open_head_rejudgment=p);adopted[k]=e;seen.add(k);line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
  handles['token-decisions.jsonl'].write(line);handles['proposals.jsonl' if e['status']=='supported' else 'review.jsonl'].write(line)
  counts['tokens']+=1;counts[e['status']]+=1;rules[e['rule']]+=1;labels[e['proposed_deprel']]+=1;oldlabels[e['original_deprel']]+=1;diffs['label_retained' if e['original_deprel']==e['proposed_deprel'] else 'label_changed']+=1
  pool=examples.setdefault(e['rule'],[]);pool.append(e);pool.sort(key=lambda e:(len(e['text']),key(e)));del pool[2:]
 assert seen==set(ps);linked=set();linkpre=[]
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in ps:
   linkpre.append({'source_sent_id':k[0],'token_id':k[1],'line':line});p=ps[k];a=adopted[k];e.update({f:a[f] for f in ['head','proposed_deprel','status','candidates','reason','dictionary']});e.update(open_head_rejudgment=p,argument_span=p['original_span'],direct_head_dictionary=p['direct_head_dictionary'],governing_dictionary=p['governing_dictionary'],governing_predicate_token=p.get('governing_predicate_token'),dictionary_case_bindings=[]);line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n';linked.add(k)
  handles['dictionary-example-links.jsonl'].write(line)
 for k in sorted(set(ps)-linked):
  a=adopted[k];p=ps[k];e={f:a[f] for f in ['source_sent_id','sent_id','source_file','split','token_id','form','head','status','proposed_deprel','candidates','reason','dictionary','text']};e.update(open_head_rejudgment=p,argument_span=p['original_span'],example_usage='dependency_relation_evidence_not_new_PropBank_annotation');handles['dictionary-example-links.jsonl'].write(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n')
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
    p=ps[k];edits.append({'sent_id':sid,'public_sent_id':meta['sent_id'],'source_file':meta['source_file'],'split':meta['split'],'token_id':i,'form':r[1],'original_head':int(r[6]),'revised_head':int(r[10]),'original_deprel':r[7],'basis':{'rule':'source_reviewed_head_and_deprel_repair','kind':p['kind'],'reason':p['reason'],'dictionary':p['all_dictionary_candidates'],'constituency':{'original_penn':p['original_context'],'harmonised':p['harmonised_context']}},'governor_dictionary_evidence':[]})
   sentence_changes[sid]=n;actual_changes+=n
 write_jsonl(work/'before-head-edit-records.jsonl',[{'source_sent_id':k[0],'token_id':k[1],'record':e} for k,e in oldedits.items() if k in ps]);write_jsonl(stage/'head-changes.jsonl',edits);report['current_original_to_revised_HEAD_differences']=actual_changes;report['current_changed_sentences']=sum(n>0 for n in sentence_changes.values())
 evidence_pre=[]
 for name in ['sentence-evidence.jsonl','dictionary-examples.jsonl']:
  with (stage/name).open('w') as f:
   for line in (heads/name).open():
    e=json.loads(line);sid=e.get('source_sent_id',e.get('sent_id'));which=[p for (s,i),p in ps.items() if s==sid]
    if which:
     evidence_pre.append({'file':name,'source_sent_id':sid,'annotation_id':e.get('annotation_id'),'line':line})
     if name=='sentence-evidence.jsonl':e['head_changes']=sentence_changes[sid];e['open_head_rejudgment']=[{'token_id':p['token_id'],'head':p['head'],'label':p['label'],'kind':p['kind'],'reason':p['reason']} for p in which]
     for a in e.get('propbank_roles',e.get('arguments',[])):
      k=sid,a.get('argument_head')
      if k in ps:a['final_basic_head']=ps[k]['head'];a['final_basic_arc_realised']=ps[k]['head']==a.get('syntactic_predicate_head');a['head_deprel_repair_reference']=[sid,k[1]]
     line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
    f.write(line)
 write_jsonl(work/'before-head-evidence-records.jsonl',evidence_pre)
 counts.update(files=112,sentences=5010,context_review=0,policy_review=0);assert counts['supported']==132041 and labels['_']==0
 summary=dict(before);summary.update(counts=dict(counts),supported_labels=dict(labels),original_labels=dict(oldlabels),supported_vs_original=dict(diffs),sentence_status={'fully_supported':5010,'has_review':0})
 for r in summary['rules']:r['tokens']=rules[r['id']]
 for p in ps.values():rule_specs[p['rule']]={'id':p['rule'],'status':'supported','label':p['label'],'group':p['group'],'reason':p['reason'],'tokens':rules[p['rule']]}
 summary['rules']+=list(rule_specs.values());summary['open_head_rejudgment']={k:v for k,v in report.items() if not k.startswith('before_')};write_json(stage/'summary.json',summary);write_json(stage/'examples.json',examples)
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
 write_jsonl(result/'open-head-rejudgment.jsonl',ps.values());write_json(result/'open-head-rejudgment-summary.json',report)
 backup=result/'open-head-preimages';backup.mkdir(exist_ok=True)
 for p in work.glob('before-*'):shutil.copy2(p,backup/p.name)
 hs=json.loads((heads/'summary.json').read_text());hs['counts'].update(changed_heads=actual_changes,changed_sentences=report['current_changed_sentences']);hs['open_head_rejudgment']=summary['open_head_rejudgment'];write_json(heads/'summary.json',hs)
 export_review_tables(result,summary);dictionary_links(heads,result,ps);return validate(result,heads)

def dictionary_links(heads,result,ps):
 db=sqlite3.connect(heads/'sejong-valency-with-penn-dependency-examples.sqlite');counts={n:db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0] for (n,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
 db.execute('CREATE TABLE IF NOT EXISTS head_deprel_repair_examples(source_sent_id TEXT,token_id INTEGER,sent_id TEXT,split TEXT,head INTEGER,deprel TEXT,source_span_json TEXT,dictionary_candidates_json TEXT,evidence_json TEXT,PRIMARY KEY(source_sent_id,token_id))')
 for p in ps.values():
  db.execute('INSERT OR REPLACE INTO head_deprel_repair_examples VALUES(?,?,?,?,?,?,?,?,?)',(p['source_sent_id'],p['token_id'],p['sent_id'],p['split'],p['head'],p['label'],json.dumps(p['original_span']),json.dumps(p['all_dictionary_candidates'],ensure_ascii=False),json.dumps(p,ensure_ascii=False)))
  for d in p['all_dictionary_candidates']:
   if not d.get('entry_ids'):continue
   eid=hashlib.sha256((p['source_sent_id']+':'+str(p['token_id'])+':'+d['lemma']+':head_deprel_repair').encode()).hexdigest()[:24];payload={'source_sent_id':p['source_sent_id'],'token_id':p['token_id'],'argument_span':p['original_span'],'lemma':d['lemma'],'candidate_frame_ids':d.get('candidate_frame_ids',[]),'sense_status':'candidate_not_uniquely_assigned','open_head_rejudgment':p}
   db.execute('INSERT OR REPLACE INTO dependency_examples VALUES(?,?,?,?,?,?,?,?)',(eid,d['lemma'],p['source_sent_id'],p['sent_id'],p['split'],p['head'],p['text'],json.dumps(payload,ensure_ascii=False)))
 db.commit();assert db.execute('SELECT count(*) FROM head_deprel_repair_examples').fetchone()[0]==147
 for n,c in counts.items():
  if n not in {'dependency_examples','head_deprel_repair_examples'}:assert db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0]==c
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok';db.close();write_json(result/'open-head-dictionary-validation.json',{'passed':True,'repairs_linked':147,'original_tables_preserved':True,'source_dictionary_unchanged':True,'original_table_counts':counts})

def validate(result,heads=None):
 if (result/'separated-marker-rejudgment-summary.json').exists():
  from revise_separated_markers import validate as validate_current
  return validate_current(result,heads)
 report=json.loads((result/'open-head-rejudgment-summary.json').read_text());heads=heads or result/report['head_output_relative_to_deprel'];ps={key(p):p for p in read(result/'open-head-rejudgment.jsonl')};backup=result/'open-head-preimages';assert len(ps)==147
 pre={key(x):x['line'] for x in read(backup/'before-token-records.jsonl')};back=hashlib.sha256();decisions={};states=collections.Counter();allowed={r['label'] for r in json.loads((result/'summary.json').read_text())['guide_inventory']}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);k=key(e);states[e['status']]+=1;assert e['proposed_deprel'] in allowed and e['status']=='supported'
  if k in ps:assert e['open_head_rejudgment']==ps[k] and (e['head'],e['proposed_deprel'])==(ps[k]['head'],ps[k]['label']);line=pre[k]
  back.update(line.encode());decisions[k]=(e['head'],e['proposed_deprel'])
 assert back.hexdigest()==report['before_records']['token-decisions.jsonl']
 linkpre={key(x):x['line'] for x in read(backup/'before-dictionary-links.jsonl')};newkeys={tuple(k) for k in report['new_dictionary_link_keys']};b=hashlib.sha256();linked=set()
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);k=key(e);assert (e['head'],e['proposed_deprel'])==decisions[k]
  if k in ps:
   assert e['open_head_rejudgment']==ps[k];linked.add(k)
   if k in newkeys:continue
   line=linkpre[k]
  b.update(line.encode())
 assert b.hexdigest()==report['before_records']['dictionary-example-links.jsonl'] and linked==set(ps)
 labels=collections.Counter();sentences=files=changes=0;changed_sids=set()
 for path in sorted((result/'data').glob('*.conllu')):
  hp=heads/'data'/path.name;files+=1
  for p,snapshot in [(path,'before_deprel_data'),(hp,'before_head_data')]:assert hashlib.sha256(rewrite_corpus(p.read_text(),ps,restore=True).encode()).hexdigest()==report[snapshot][p.name],('corpus_preimage_mismatch',p)
  current=list(blocks(path));hr=list(blocks(hp));assert len(current)==len(hr)
  for (h,rs),(hh,rr) in zip(current,hr):
   sid=h['source_sent_id'];assert sid==hh['source_sent_id'] and [r[:11] for r in rs]==rr;sentences+=1
   assert {k:v for k,v in h.items() if k in hh and k!='columns'}=={k:v for k,v in hh.items() if k!='columns'};hd={int(r[0]):int(r[10]) for r in rs};assert sum(h==0 for h in hd.values())==1
   for r in rs:
    i=int(r[0]);assert len(r)==12 and decisions[sid,i]==(hd[i],r[11]);labels[r[11]]+=1;assert (r[11]=='root')==(hd[i]==0)
    if r[6]!=r[10]:changes+=1;changed_sids.add(sid)
    j=i;visited=set()
    while j:assert j not in visited;visited.add(j);j=hd[j]
   assert int(h['head_changes'])==sum(r[6]!=r[10] for r in rs)
 assert len(decisions)==132041 and (files,sentences)==(112,5010) and labels['_']==0 and not (result/'review.jsonl').read_text().strip()
 edits=read(heads/'head-changes.jsonl');assert len(edits)==changes==report['current_original_to_revised_HEAD_differences'];actual={(h['source_sent_id'],int(r[0])):(int(r[6]),int(r[10])) for p in (heads/'data').glob('*.conllu') for h,rs in blocks(p) for r in rs if r[6]!=r[10]}
 assert actual=={(e['sent_id'],e['token_id']):(e['original_head'],e['revised_head']) for e in edits}
 old={(e['file'],e['source_sent_id'],e['annotation_id']):e['line'] for e in read(backup/'before-head-evidence-records.jsonl')}
 for name in ['sentence-evidence.jsonl','dictionary-examples.jsonl']:
  b=hashlib.sha256()
  for line in (heads/name).open():
   e=json.loads(line);sid=e.get('source_sent_id',e.get('sent_id'));k=name,sid,e.get('annotation_id')
   if k in old:
    before=json.loads(old[k]);a=e.get('propbank_roles',e.get('arguments',[]));z=before.get('propbank_roles',before.get('arguments',[]));assert len(a)==len(z)
    for x,y in zip(a,z):assert {k:v for k,v in x.items() if k not in {'final_basic_head','final_basic_arc_realised','head_deprel_repair_reference'}}=={k:v for k,v in y.items() if k not in {'final_basic_head','final_basic_arc_realised','head_deprel_repair_reference'}}
    line=old[k]
   b.update(line.encode())
  assert b.hexdigest()==report['before_head_records'][name]
 proof={'passed':True,'targets':113,'newly_attached':113,'remaining':0,'current_unassigned':0,'companion_repairs':34,'target_HEAD_changes':report['target_HEAD_changes'],'companion_HEAD_changes':report['companion_HEAD_changes'],'counts':{'files':files,'sentences':sentences,'tokens':sum(labels.values())},'all_graphs_single_root_acyclic':True,'two_layers_share_current_HEADs':True,'original_10_fields_and_non_target_annotations_preserved':True,'pre_stage_corpus_and_token_records_exactly_reconstructed':True,'current_labels_match_all_token_records':True,'all_147_dictionary_links_match_final_decisions':True,'existing_PropBank_roles_and_constituency_preserved':True,'protected_original_Penn_analyses_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0,'current_original_to_revised_HEAD_differences':changes,'current_changed_sentences':len(changed_sids)}
 write_json(result/'open-head-validation.json',proof);v=json.loads((result/'validation.json').read_text());v.setdefault('states_before_open_head_rejudgment',v['states']);v.update(states=dict(states),current_unassigned=0,current_remaining=0,open_head_rejudgment=proof,passed=True,legacy_checks_stage='Earlier frozen-HEAD checks refer to their respective stages; open_head_rejudgment verifies current authorized repairs.')
 if v.get('residual_rejudgment'):v['residual_rejudgment']['stage']='historical_frozen_HEAD_stage_before_authorized_repairs'
 write_json(result/'validation.json',v);v=json.loads((heads/'validation.json').read_text());v['counts'].update(changed_heads=changes,changed_sentences=len(changed_sids));v['open_head_rejudgment']=proof;v['passed']=True;v['legacy_checks_stage']='Earlier scope-specific checks are retained as stage witnesses; open_head_rejudgment is the current full-corpus repair validation.';write_json(heads/'validation.json',v);print(json.dumps(proof,ensure_ascii=False,indent=2));return proof

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['result','heads','work','dictionary','propbank','harmonised','penn']:p.add_argument('--'+n,type=Path,required=n in {'result','heads'})
 for n in ['prepare','queries','plan','apply','validate']:p.add_argument('--'+n,action='store_true')
 a=p.parse_args()
 if a.prepare:prepare(a.result,a.heads,a.work,a.propbank,a.harmonised,a.dictionary)
 if a.queries:plan(a.result,a.heads,a.work,a.dictionary,a.propbank,a.harmonised,a.penn,queries_only=True)
 if a.plan:plan(a.result,a.heads,a.work,a.dictionary,a.propbank,a.harmonised,a.penn)
 if a.apply:apply(a.result,a.heads,a.work)
 if a.validate:validate(a.result,a.heads)
