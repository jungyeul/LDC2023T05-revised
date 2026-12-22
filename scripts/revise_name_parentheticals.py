#!/usr/bin/env python3
"""Apply first-component entity heads and preceding-antecedent parentheticals.

Guarded changes retain native tokens, source constituency and semantic roles.
Proper-name scope excludes affiliation and title modifiers; parenthesized real
arguments and clauses preserve their external syntactic relations.
"""
from __future__ import annotations
import argparse,collections,hashlib,json,os,re,sqlite3,shutil
from pathlib import Path
from corpus_io import blocks
from assess_deprels import context,summarize_lookup,export_review_tables,write_json
from revise_penn_dependency_heads import Dictionary,align_pb,raw_tree,tree_from_rows,lexical_inventory
from rejudge_auxiliary_deprels import source_projection
from rejudge_residual_deprels import stdict_evidence,sha,write_jsonl
from rejudge_open_heads import rewrite_corpus
ROOT=Path(__file__).resolve().parents[1]
NAMES={'entity_representative':'개체명의 첫 성분 대표','entity_internal':'개체명 내부 flat','entity_dependent':'개체명 전체의 의존소','parenthetical_content':'선행 표현의 괄호 설명','parenthetical_antecedent':'선행 표현의 외부 기능','parenthetical_punctuation':'괄호 부호의 내부 범위','parenthetical_external':'설명 구성을 감싼 외부 연결'}
def key(e):return e['source_sent_id'],e['token_id']
def read(p):return list(map(json.loads,p.open()))
def plan(result,heads,work,dictionary,propbank,harmonised):
 specs=json.loads((ROOT/'resources/name-parenthetical-adjudications.json').read_text());ps=specs['changes'];wanted={e['source_sent_id'] for e in ps};D=Dictionary(dictionary)
 rows={h['source_sent_id']:(h,r) for p in (result/'data').glob('*.conllu') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 pb={h['source_sent_id']:r for p in (propbank/'annotations/penn').glob('*.utf8') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 hr={h['source_sent_id']:r for p in harmonised.glob('*.conll9') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 evid={e['source_sent_id']:e for e in read(heads/'sentence-evidence.jsonl') if e['source_sent_id'] in wanted}
 std=json.loads((work/'stdict/entries.json').read_text());assert not std['errors'];master=json.loads((work.parent/'penn-separated-marker-revision/stdict/entries.json').read_text());std['terms']={**master['terms'],**std['terms']}
 cache={};out=[];missing=set()
 for s in ps:
  sid,i=key(s);h=s['head'];meta,rs=rows[sid];assert (rs[i-1][1],int(rs[i-1][10]),rs[i-1][11])==(s['form'],s['previous_head'],s['previous_deprel'])
  if sid not in cache:
   mp,miss,_=align_pb(pb[sid],rs);assert not miss
   raw=raw_tree(pb[sid],mp,len(rs));ht=tree_from_rows(hr[sid]) if sid in hr else None;aa={int(r[0]):{'lemma':r[2],'xpos':r[4],'upos':r[3]} for r in rs};lex,aux,ds=lexical_inventory(aa,{'original':raw},D);cache[sid]=raw,ht,aa,ds
  raw,ht,aa,ds=cache[sid];norm=[]
  def lookup(j):
   if not j:return []
   if sid=='308009.fid.utf8-s00013' and j==20:
    norm.append({'native_form':'차지/NNC','lookup_lemma':'차지하다','basis':'원본 서술 영역과 실제 타동 서술','native_annotation_changed':False});return summarize_lookup([D.lookup('차지하다')])
   if sid=='320001.fid.utf8-s00018' and j==25:
    norm.append({'native_citation':'두껍어지다','surface_citation':'두꺼워지다','lookup_components':['두껍다','지다'],'native_annotation_changed':False});return summarize_lookup([D.lookup(w) for w in ['두꺼워지다','두껍다','지다']])
   return summarize_lookup(ds.get(j,[]))
  inner=lookup(i);direct=lookup(h);governing=direct
  if s.get('governing_predicate_token'):governing=lookup(s['governing_predicate_token'])

  possible=[]
  for d in inner+direct+governing:
   if d not in possible:possible.append(d)
  qs={d['lemma'] for d in possible if d.get('lemma')}|set(s.get('grammar_terms',[]));missing|=qs-set(std['terms'])
  oldhd={int(r[0]):int(r[10]) for r in rs};newhd=oldhd|{p['token_id']:p['head'] for p in ps if p['source_sent_id']==sid}
  cc=context(i,h,raw,newhd,aa) if h else {};hc=context(i,h,ht,newhd,aa) if h and ht else {}
  node=raw[2][i]
  while node.parent and h and h not in node.parent.ids:node=node.parent
  original_span=list(node.ids);roles=[p for p in evid[sid]['propbank_roles'] if p.get('argument_head')==i or p.get('lexical_predicate') in {i,h,s.get('governing_predicate_token')}]
  out.append({**s,**{k:meta[k] for k in ['sent_id','split','text','source_file']},'proposed_deprel':s['label'],'status':'supported','rule':'name_parenthetical_'+s['kind']+'__'+s['label'].replace(':','_'),'group':NAMES[s['kind']],'dictionary_first':True,'direct_head_dictionary':direct,'inner_dictionary':inner,'governing_dictionary':governing,'governing_predicate_token':s.get('governing_predicate_token',h),'all_dictionary_candidates':possible,'dictionary_frame_status':'possible_frames_checked_source_scope_selected' if any(d.get('candidate_frame_ids') for d in possible) else 'entry_present_without_frames' if any(d.get('entry_ids') for d in possible) else 'entry_absent_source_based_prediction' if possible else 'no_lexical_selector_applicable','unique_dictionary_sense_claimed':False,'lookup_normalizations':norm,'stdict_evidence':stdict_evidence(std,qs) if qs<=set(std['terms']) else [],'original_context':cc,'harmonised_context':hc,'original_span':original_span,'original_category':node.label,'original_local_projection':source_projection(node.parent or node),'existing_PropBank':roles,'HEAD_changed':s['head']!=s['previous_head'],'new_empty_nodes':0,'new_PropBank_roles':0,'native_tokens_changed':False,'head_form':rs[h-1][1] if h else 'ROOT','head_native_analysis':aa[h] if h else {}})
 if missing:write_json(work/'missing-dictionary-terms.json',sorted(missing));raise ValueError(('actual_dictionary_query_required',sorted(missing)))
 assert len(out)==len(ps) and len({key(e) for e in out})==len(ps)
 write_jsonl(work/'plan.jsonl',out);write_jsonl(work/'reviews.jsonl',specs['reviews'])
 report={'changed_rows':len(out),'HEAD_cells_changed':sum(e['HEAD_changed'] for e in out),'DEPREL_cells_changed':sum(e['label']!=e['previous_deprel'] for e in out),'affected_sentences':len(wanted),'by_type':dict(collections.Counter(e['kind'] for e in out)),'scope':'source-checked entity cores and nominal parenthetical explanations; affiliations, titles, clause roles and original constituency preserved','protected_original_constituency_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0}
 write_json(work/'plan-summary.json',report);print(json.dumps(report,ensure_ascii=False,indent=2))

def apply(result,heads,work):
 if (result/'name-parenthetical-rejudgment-summary.json').exists():return validate(result,heads)
 ps={key(e):e for e in read(work/'plan.jsonl')};report=json.loads((work/'plan-summary.json').read_text());assert len(ps)==report['changed_rows'] and len({sid for sid,i in ps})==report['affected_sentences']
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
   e.update({f:p[f] for f in ['head','head_form','head_native_analysis','proposed_deprel','status','rule','group','reason']});e.update(predicate_lookup_status='available' if any(d.get('entry_ids') for d in (p['direct_head_dictionary'] or p['governing_dictionary'])) else 'predicate_absent_source_based_prediction' if (p['direct_head_dictionary'] or p['governing_dictionary']) else 'no_lexical_selector_applicable_to_this_relation',candidates=[p['label']],dictionary=p['all_dictionary_candidates'],dictionary_case_bindings=[],constituency={'original_penn':p['original_context'],'harmonised':p['harmonised_context']},name_parenthetical_revision=p);adopted[k]=e;seen.add(k);line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
  handles['token-decisions.jsonl'].write(line);handles['proposals.jsonl' if e['status']=='supported' else 'review.jsonl'].write(line)
  counts['tokens']+=1;counts[e['status']]+=1;rules[e['rule']]+=1;labels[e['proposed_deprel']]+=1;oldlabels[e['original_deprel']]+=1;diffs['label_retained' if e['original_deprel']==e['proposed_deprel'] else 'label_changed']+=1
  pool=examples.setdefault(e['rule'],[]);pool.append(e);pool.sort(key=lambda e:(len(e['text']),key(e)));del pool[2:]
 assert seen==set(ps);linked=set();linkpre=[]
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in ps:
   linkpre.append({'source_sent_id':k[0],'token_id':k[1],'line':line});p=ps[k];a=adopted[k];e.update({f:a[f] for f in ['head','proposed_deprel','status','candidates','reason','dictionary']});e.update(name_parenthetical_revision=p,argument_span=p['original_span'],direct_head_dictionary=p['direct_head_dictionary'],governing_dictionary=p['governing_dictionary'],governing_predicate_token=p.get('governing_predicate_token'),dictionary_case_bindings=[]);line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n';linked.add(k)
  handles['dictionary-example-links.jsonl'].write(line)
 for k in sorted(set(ps)-linked):
  a=adopted[k];p=ps[k];e={f:a[f] for f in ['source_sent_id','sent_id','source_file','split','token_id','form','head','status','proposed_deprel','candidates','reason','dictionary','text']};e.update(name_parenthetical_revision=p,argument_span=p['original_span'],example_usage='dependency_relation_evidence_not_new_PropBank_annotation');handles['dictionary-example-links.jsonl'].write(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n')
 for h in handles.values():h.close()
 report['new_dictionary_link_keys']=[list(k) for k in sorted(set(ps)-linked)];write_jsonl(work/'before-token-records.jsonl',prior);write_jsonl(work/'before-dictionary-links.jsonl',linkpre)
 oldedits={(e['sent_id'],e['token_id']):e for e in read(heads/'head-changes.jsonl')};edits=[];sentence_changes={};actual_changes=0;all_final_heads={}
 for path in (stage/'head-data').glob('*.conllu'):
  for meta,rs in blocks(path):
   sid=meta['source_sent_id'];n=0;all_final_heads[sid]={int(x[0]):int(x[10]) for x in rs}
   for r in rs:
    i=int(r[0]);k=sid,i
    if r[6]==r[10]:continue
    n+=1
    if k not in ps:edits.append(oldedits[k]);continue
    p=ps[k];edits.append({'sent_id':sid,'public_sent_id':meta['sent_id'],'source_file':meta['source_file'],'split':meta['split'],'token_id':i,'form':r[1],'original_head':int(r[6]),'revised_head':int(r[10]),'original_deprel':r[7],'basis':{'rule':'source_reviewed_name_parenthetical','kind':p['kind'],'reason':p['reason'],'dictionary':p['all_dictionary_candidates'],'constituency':{'original_penn':p['original_context'],'harmonised':p['harmonised_context']}},'governor_dictionary_evidence':[]})
   sentence_changes[sid]=n;actual_changes+=n
 write_jsonl(work/'before-head-edit-records.jsonl',[{'source_sent_id':k[0],'token_id':k[1],'record':e} for k,e in oldedits.items() if k in ps]);write_jsonl(stage/'head-changes.jsonl',edits);report['current_original_to_revised_HEAD_differences']=actual_changes;report['current_changed_sentences']=sum(n>0 for n in sentence_changes.values())
 evidence_pre=[]
 for name in ['sentence-evidence.jsonl','dictionary-examples.jsonl']:
  with (stage/name).open('w') as f:
   for line in (heads/name).open():
    e=json.loads(line);sid=e.get('source_sent_id',e.get('sent_id'));which=[p for (s,i),p in ps.items() if s==sid]
    if which:
     evidence_pre.append({'file':name,'source_sent_id':sid,'annotation_id':e.get('annotation_id'),'line':line})
     if name=='sentence-evidence.jsonl':e['head_changes']=sentence_changes[sid];e['name_parenthetical_decisions']=[{k:p[k] for k in ['token_id','head','label','kind','reason','name_members','entity_representative','parenthesis_pair','parenthetical_core','antecedent'] if k in p} for p in which]
     for a in e.get('propbank_roles',e.get('arguments',[])):
      k=sid,a.get('argument_head')
      if k not in ps:continue
      a['final_basic_head']=ps[k]['head'];a['final_basic_arc_realised']=ps[k]['head']==a.get('syntactic_predicate_head');a['name_parenthetical_repair_reference']=[sid,k[1]];path=[k[1]];seen_path={k[1]};j=all_final_heads[sid][k[1]]
      while j and j not in seen_path:
       path.append(j);seen_path.add(j)
       if j==a.get('syntactic_predicate_head'):break
       j=all_final_heads[sid][j]
      a['name_parenthetical_path']=path
     line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
    f.write(line)
 write_jsonl(work/'before-head-evidence-records.jsonl',evidence_pre)
 counts.update(files=112,sentences=5010,context_review=0,policy_review=0);assert counts['supported']==132041 and labels['_']==0
 summary=dict(before);summary.update(counts=dict(counts),supported_labels=dict(labels),original_labels=dict(oldlabels),supported_vs_original=dict(diffs),sentence_status={'fully_supported':5010,'has_review':0})
 for r in summary['rules']:r['tokens']=rules[r['id']]
 for p in ps.values():rule_specs[p['rule']]={'id':p['rule'],'status':'supported','label':p['label'],'group':p['group'],'reason':p['reason'],'tokens':rules[p['rule']]}
 summary['rules']+=list(rule_specs.values());summary['name_parenthetical_revision']={k:v for k,v in report.items() if not k.startswith('before_')};write_json(stage/'summary.json',summary);write_json(stage/'examples.json',examples)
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
 write_jsonl(result/'name-parenthetical-rejudgment.jsonl',ps.values());shutil.copy2(work/'reviews.jsonl',result/'name-parenthetical-reviews.jsonl');write_json(result/'name-parenthetical-rejudgment-summary.json',report)
 backup=result/'name-parenthetical-preimages';backup.mkdir(exist_ok=True)
 for p in work.glob('before-*'):shutil.copy2(p,backup/p.name)
 hs=json.loads((heads/'summary.json').read_text());hs['counts'].update(changed_heads=actual_changes,changed_sentences=report['current_changed_sentences']);hs['name_parenthetical_revision']=summary['name_parenthetical_revision'];write_json(heads/'summary.json',hs)
 export_review_tables(result,summary);dictionary_links(heads,result,ps);return validate(result,heads)

def dictionary_links(heads,result,ps):
 db=sqlite3.connect(heads/'sejong-valency-with-penn-dependency-examples.sqlite');counts={n:db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0] for (n,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
 db.execute('CREATE TABLE IF NOT EXISTS name_parenthetical_examples(source_sent_id TEXT,token_id INTEGER,sent_id TEXT,split TEXT,head INTEGER,deprel TEXT,source_span_json TEXT,dictionary_candidates_json TEXT,evidence_json TEXT,PRIMARY KEY(source_sent_id,token_id))')
 for p in ps.values():
  db.execute('INSERT OR REPLACE INTO name_parenthetical_examples VALUES(?,?,?,?,?,?,?,?,?)',(p['source_sent_id'],p['token_id'],p['sent_id'],p['split'],p['head'],p['label'],json.dumps(p['original_span']),json.dumps(p['all_dictionary_candidates'],ensure_ascii=False),json.dumps(p,ensure_ascii=False)))
  for d in p['all_dictionary_candidates']:
   if not d.get('entry_ids'):continue
   eid=hashlib.sha256((p['source_sent_id']+':'+str(p['token_id'])+':'+d['lemma']+':name_parenthetical').encode()).hexdigest()[:24];payload={'source_sent_id':p['source_sent_id'],'token_id':p['token_id'],'argument_span':p['original_span'],'lemma':d['lemma'],'candidate_frame_ids':d.get('candidate_frame_ids',[]),'sense_status':'candidate_not_uniquely_assigned','name_parenthetical':p}
   db.execute('INSERT OR REPLACE INTO dependency_examples VALUES(?,?,?,?,?,?,?,?)',(eid,d['lemma'],p['source_sent_id'],p['sent_id'],p['split'],p['governing_predicate_token'],p['text'],json.dumps(payload,ensure_ascii=False)))
 db.execute('CREATE TABLE IF NOT EXISTS name_parenthetical_reviews(review_id TEXT PRIMARY KEY,source_sent_id TEXT,evidence_json TEXT)')
 for n,p in enumerate(read(result/'name-parenthetical-reviews.jsonl')):db.execute('INSERT OR REPLACE INTO name_parenthetical_reviews VALUES(?,?,?)',(str(n),p['source_sent_id'],json.dumps(p,ensure_ascii=False)))
 db.commit();assert db.execute('SELECT count(*) FROM name_parenthetical_examples').fetchone()[0]==len(ps)
 for n,c in counts.items():
  if n not in {'dependency_examples','name_parenthetical_examples','name_parenthetical_reviews'}:assert db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0]==c
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok';db.close();write_json(result/'name-parenthetical-dictionary-validation.json',{'passed':True,'changed_rows_linked':len(ps),'all_adjudications_linked':True,'original_tables_preserved':True,'source_dictionary_unchanged':True,'original_table_counts':counts})

def validate(result,heads=None):
 report=json.loads((result/'name-parenthetical-rejudgment-summary.json').read_text());heads=heads or result/report['head_output_relative_to_deprel']
 ps={key(p):p for p in read(result/'name-parenthetical-rejudgment.jsonl')};reviews=read(result/'name-parenthetical-reviews.jsonl');backup=result/'name-parenthetical-preimages';assert len(ps)==report['changed_rows'] and len({sid for sid,i in ps})==report['affected_sentences']
 pre={key(x):x['line'] for x in read(backup/'before-token-records.jsonl')};back=hashlib.sha256();decisions={};states=collections.Counter();allowed={r['label'] for r in json.loads((result/'summary.json').read_text())['guide_inventory']}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);k=key(e);states[e['status']]+=1;assert e['proposed_deprel'] in allowed and e['status']=='supported'
  if k in ps:assert e['name_parenthetical_revision']==ps[k] and (e['head'],e['proposed_deprel'])==(ps[k]['head'],ps[k]['label']);line=pre[k]
  back.update(line.encode());decisions[k]=(e['head'],e['proposed_deprel'])
 assert back.hexdigest()==report['before_records']['token-decisions.jsonl']
 linkpre={key(x):x['line'] for x in read(backup/'before-dictionary-links.jsonl')};newkeys={tuple(k) for k in report['new_dictionary_link_keys']};b=hashlib.sha256();linked=set()
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);k=key(e);assert (e['head'],e['proposed_deprel'])==decisions[k]
  if k in ps:
   assert e['name_parenthetical_revision']==ps[k];linked.add(k)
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
 for k,p in ps.items():
  r=rows[k[0]][k[1]];assert (int(r[10]),r[11])==(p['head'],p['label'])
 for rv in reviews:
  rs=rows[rv['source_sent_id']]
  if rv['type']=='entity_scope':
   first=rv['representative'];members=rv['name_members']
   for i in members[1:]:assert (int(rs[i][10]),rs[i][11])==(first,'flat')
  elif rv.get('decision')=='preceding_expression_head':
   i=rv['core'];assert (int(rs[i][10]),rs[i][11])==(rv['antecedent'],rv['label'])
   for j in rv['pair']:assert (int(rs[j][10]),rs[j][11])==(i,'punct')
 protected={'310002.fid.utf8-s00035','320002.fid.utf8-s00042','320005.fid.utf8-s00040'}
 assert all(p['kind'].startswith('entity_') for (sid,i),p in ps.items() if sid in protected)
 sample=rows['302002.fid.utf8-s00029'];assert (int(sample[10][10]),int(sample[8][10]))==(11,10)
 assert int(rows['303001.fid.utf8-s00022'][14][10])==15
 for sid,rs in rows.items():
  for i,r in rs.items():
   if r[11]=='conj':
    j=int(r[10]);assert j>i and rs[j][11]!='conj',(sid,i,j,'nonstar_conj')
 edits=read(heads/'head-changes.jsonl');assert len(edits)==changes==report['current_original_to_revised_HEAD_differences']
 actual={(s,int(r[0])):(int(r[6]),int(r[10])) for s,rs in rows.items() for r in rs.values() if r[6]!=r[10]};assert actual=={(e['sent_id'],e['token_id']):(e['original_head'],e['revised_head']) for e in edits}
 old={(e['file'],e['source_sent_id'],e['annotation_id']):e['line'] for e in read(backup/'before-head-evidence-records.jsonl')}
 for name in ['sentence-evidence.jsonl','dictionary-examples.jsonl']:
  b=hashlib.sha256()
  for line in (heads/name).open():
   e=json.loads(line);sid=e.get('source_sent_id',e.get('sent_id'));k=name,sid,e.get('annotation_id')
   if k in old:
    before=json.loads(old[k]);a=e.get('propbank_roles',e.get('arguments',[]));z=before.get('propbank_roles',before.get('arguments',[]));assert len(a)==len(z)
    for x,y in zip(a,z):assert {k:v for k,v in x.items() if k not in {'final_basic_head','final_basic_arc_realised','name_parenthetical_repair_reference','name_parenthetical_path'}}=={k:v for k,v in y.items() if k not in {'final_basic_head','final_basic_arc_realised','name_parenthetical_repair_reference','name_parenthetical_path'}}
    line=old[k]
   b.update(line.encode())
  assert b.hexdigest()==report['before_head_records'][name]
 proof={'passed':True,'changed_rows':len(ps),'HEAD_cells_changed':sum(p['HEAD_changed'] for p in ps.values()),'DEPREL_cells_changed':sum(p['label']!=p['previous_deprel'] for p in ps.values()),'affected_sentences':report['affected_sentences'],'current_unassigned':0,'counts':{'files':files,'sentences':sentences,'tokens':sum(labels.values())},'all_graphs_single_root_acyclic':True,'two_layers_share_current_HEADs':True,'original_10_fields_and_non_target_annotations_preserved':True,'pre_stage_corpus_and_token_records_exactly_reconstructed':True,'current_labels_match_all_token_records':True,'all_changed_dictionary_links_match_final_decisions':True,'existing_PropBank_roles_and_constituency_preserved':True,'protected_original_Penn_analyses_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0,'proper_name_first_component_policy':True,'nominal_parenthetical_antecedent_policy':True,'current_original_to_revised_HEAD_differences':changes,'current_changed_sentences':len(changed_sids),'remaining_orphan':labels['orphan'],'current_label_counts':dict(labels),'dictionary_frame_status':dict(collections.Counter(p['dictionary_frame_status'] for p in ps.values()))}
 write_json(result/'name-parenthetical-validation.json',proof)
 for base in [result,heads]:
  v=json.loads((base/'validation.json').read_text());v.update(name_parenthetical_revision=proof,passed=True,legacy_checks_stage='Earlier checks are historical stage witnesses; name_parenthetical_revision validates the authorized current pivots and exact prior restoration.')
  if base==heads:v['counts'].update(changed_heads=changes,changed_sentences=len(changed_sids))
  write_json(base/'validation.json',v)
 print(json.dumps(proof,ensure_ascii=False,indent=2));return proof

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['result','heads','work','dictionary','propbank','harmonised']:p.add_argument('--'+n,type=Path,required=n in {'result','heads'})
 for n in ['plan','apply','validate']:p.add_argument('--'+n,action='store_true')
 a=p.parse_args()
 if a.plan:plan(a.result,a.heads,a.work,a.dictionary,a.propbank,a.harmonised)
 if a.apply:apply(a.result,a.heads,a.work)
 if a.validate:validate(a.result,a.heads)
