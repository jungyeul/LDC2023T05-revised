#!/usr/bin/env python3
"""Apply 216 guarded, dictionary-first Penn recipient/oblique adjudications.

The input assessment is updated in place. All eleven frozen input fields and
all non-target token decisions are preserved. No new PropBank role is created.
"""
from __future__ import annotations
import argparse,collections,csv,hashlib,json,shutil
from pathlib import Path
from assess_deprels import RULES,summarize_lookup,export_review_tables,write_json
from corpus_io import blocks
from revise_penn_dependency_heads import Dictionary,align_pb,raw_tree

ROOT=Path(__file__).resolve().parents[1]
RECIPIENT_RULES={
 'recipient_rechecked':('supported','iobj','수신자 재판정','사전 수여·소통 문형을 먼저 조회한 뒤 원본의 수신자와 별도 대상·내용 논항을 확인했다. 사전 미기재 확장·관계 선행사·공유 논항은 개별 근거에 구별해 기록한다.'),
 'recipient_selected_oblique':('supported','obl:arg','선택된 사격 논항 재판정','출처·목표·경험자·경쟁 상대·피해 대상·피사동자 또는 별도 목적어가 없는 청자를 선택된 사격 논항으로 구별한다. 의미역 번호나 에게만으로 판정하지 않는다.'),
 'recipient_passive_agent':('supported','obl:agent','피동 행위자 재판정','파생 피동 형태와 사전 문형, 원본 및 기존 의미역이 피동 사건의 사격 행위자를 지지한다.'),
 'recipient_base_oblique':('supported','obl','복합 술어 범위의 사격 성분','현재 계사·본용언 HEAD를 유지하면서 사격 성분이라는 관계를 확인했다. 어휘 술어의 직접 선택이나 iobj를 강제하지 않고 기본 obl을 제안한다.'),
 'recipient_ellipsis':('supported','orphan','생략 잔여 성분 재판정','원본의 빈 술어가 제거되어 현재 명사 HEAD와 함께 남은 성분이다. 생략된 술어를 추가하지 않고 실제 간선에 orphan을 부착한다.'),
 'recipient_coordinated_arguments':('supported','conj','병렬 수신자 대응 간선','원본의 병렬절에서 같은 수신자 자리에 대응하는 성분들을 현재 마지막 수신자 HEAD에 연결한 간선이다. 절 내부 생략 잔여 성분의 orphan과 구별한다.'),
 'recipient_remaining':('context_review',None,'재판정 후 남은 범위·역할 충돌','사전·원본·기존 의미역의 실질적 충돌 또는 동결 HEAD의 간선 범위 때문에 하나의 표지를 확정할 수 없다. 개별 예문과 후보를 기록한다.'),
}

def frame_definitions(path):
 result=collections.defaultdict(list)
 with path.open() as f:
  for r in csv.DictReader(f,delimiter='\t'):
   result[r['ROLESET']].extend(json.loads(r['ROLES']))
 return result

def main(source,result,dictionary,propbank,adjudications):
 ledger=json.loads(adjudications.read_text());entries=ledger['records'];assert len(entries)==216
 specs={(e['source_sent_id'],e['token_id']):e for e in entries};assert len(specs)==216
 rules={**RULES,**RECIPIENT_RULES};D=Dictionary(dictionary)
 # Look up all requested lexical entries before reading a role or choosing a label.
 lookups={l:D.lookup(l) for e in entries for l in e['dictionary_lemmas']}
 pbdefs=frame_definitions(propbank/'frame-definitions.tsv')
 wanted={e['source_sent_id'] for e in entries}
 source_rows={m['source_sent_id']:rs for path in (source/'data').glob('*.conllu') for m,rs in blocks(path) if m['source_sent_id'] in wanted}
 pb_rows={m['source_sent_id']:rs for path in (propbank/'annotations/penn').glob('*.utf8') for m,rs in blocks(path) if m['source_sent_id'] in wanted}
 source_evidence={e['source_sent_id']:e for e in map(json.loads,(source/'sentence-evidence.jsonl').open()) if e['source_sent_id'] in wanted}
 raw_witness={}
 for sid,rs in source_rows.items():
  mapping,miss,_=align_pb(pb_rows[sid],rs);assert not miss
  raw_witness[sid]=raw_tree(pb_rows[sid],mapping,len(rs))
 def additional_source_evidence(e):
  sid=e['source_sent_id'];rs=source_rows[sid];v=raw_witness[sid][2][e['token_id']]
  while v.parent and not(e['head'] in v.ids and len(v.ids)>2):v=v.parent
  def bracket(n):
   if n.label.startswith('@'):return {'tokens':list(n.ids)} if n.ids else {'original_empty_terminal':True}
   return {'label':n.label,'children':[bracket(c) for c in n.children]}
  roles=[]
  for role in source_evidence[sid]['propbank_roles']:
   if role['lexical_predicate']!=e['head'] or role['label'] in {'V','AUX'}:continue
   roles.append({**role,'surface':' '.join(rs[i-1][1] for i in role['argument_tokens'])})
  return {'original_local_projection':bracket(v),'existing_roles_of_current_predicate':roles,'token_forms':{str(i):rs[i-1][1] for i in v.ids}}

 preserved_examples=json.loads((result/'examples.json').read_text())
 initial=json.loads((result/'summary.json').read_text())
 first=result/'recipient-initial-summary.json'
 if not first.exists():write_json(first,initial)
 else:initial=json.loads(first.read_text())
 assert next(r['tokens'] for r in initial['rules'] if r['id']=='recipient_review')==216
 stage=result/'.recipient-rejudge-tmp'
 if stage.exists():shutil.rmtree(stage)
 stage.mkdir();(stage/'data').mkdir()
 handles={name:(stage/name).open('w') for name in ['token-decisions.jsonl','proposals.jsonl','review.jsonl','dictionary-example-links.jsonl','recipient-rejudgment.jsonl']}
 stats=collections.Counter();labels=collections.Counter();oldlabels=collections.Counter();changes=collections.Counter();rc=collections.Counter();examples=collections.defaultdict(list);sentence_ok={};seen=set();decisions=[];non_target_hash=hashlib.sha256()
 fieldnames=['source_sent_id','sent_id','token_id','form','head','head_form','original_deprel','proposed_deprel','status','rule','reason','candidates','constituency','dictionary','dictionary_case_bindings','propbank','text']
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);key=e['source_sent_id'],e['token_id']
  if key in specs:
   a=specs[key];seen.add(key);was_initial=e['rule']=='recipient_review'
   assert e['form']==a['form'] and e['head']==a['head'] and e['head_form']==a['head_form'] and e['original_deprel']==a['expected_original_deprel'],('stale_adjudication',key)
   assert e['rule'] in {'recipient_review',a['rule'],*a.get('previous_rules',[])},('not_initial_target',key,e['rule'])
   if 'initial_recipient_assessment' not in e:e['initial_recipient_assessment']={k:e[k] for k in ['rule','status','proposed_deprel','candidates','reason','dictionary','dictionary_case_bindings']}
   xs=[lookups[l] for l in a['dictionary_lemmas']]
   frames={f['frame_id']:f for d in xs for f in d.get('frames',[])}
   assert all(i in frames for i in a['construction_frame_candidates']),('dictionary_frame_missing',key)
   selected=[frames[i] for i in a['construction_frame_candidates']]
   roledefs=[]
   for p in e['propbank']:
    arg=p['role'].removeprefix('C-').removeprefix('R-').removeprefix('A')
    meanings=list(dict.fromkeys(r['argrole'] for r in pbdefs.get(p['roleset'],[]) if r['argnum']==arg))
    roledefs.append({**p,'published_role_descriptions':meanings,'definition_present':bool(meanings)})
   e.update({'rule':a['rule'],'status':a['status'],'proposed_deprel':a['label'],'candidates':a['candidates'],'group':rules[a['rule']][2],'reason':a['reason'],'dictionary':summarize_lookup(xs)})
   e['recipient_rejudgment']={'case_index':a['case_index'],'initial_rule':'recipient_review','dictionary_first':True,'dictionary_statuses':{d['lemma']:d['status'] for d in xs},'construction_frames':selected,'sense_status':a['sense_status'],'frame_correspondence':a['frame_correspondence'],'original_scope':e['constituency']['original_penn'],'current_scope':e['constituency'].get('harmonised'),'existing_propbank_role_definitions':roledefs,'role_annotations_added':0,'HEAD_changed':False,**additional_source_evidence(e)}
   if a.get('final_adjudication'):
    e['recipient_rejudgment']['final_adjudication']=a['final_adjudication']
    related=[]
    for r in source_evidence[e['source_sent_id']]['propbank_roles']:
     if r['lexical_predicate'] not in a['final_adjudication']['evidence_predicates'] or r['label'] in {'V','AUX'}:continue
     num=r['label'].removeprefix('C-').removeprefix('R-').removeprefix('A')
     related.append({**r,'surface':' '.join(source_rows[e['source_sent_id']][i-1][1] for i in r['argument_tokens']), 'published_role_descriptions':list(dict.fromkeys(z['argrole'] for z in pbdefs.get(r['roleset'],[]) if z['argnum']==num))})
    e['recipient_rejudgment']['related_predicate_role_evidence']=related
   decisions.append(e);encoded=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
   if not was_initial and not a.get('final_adjudication'):assert encoded==line,('other_recipient_decision_changed',key)
   handles['recipient-rejudgment.jsonl'].write(encoded)
  else:encoded=line;non_target_hash.update(line.encode())
  handles['token-decisions.jsonl'].write(encoded)
  handles['proposals.jsonl' if e['status']=='supported' else 'review.jsonl'].write(encoded)
  if e['dictionary']:
   link={k:e[k] for k in ['source_sent_id','sent_id','source_file','split','token_id','form','head','status','proposed_deprel','candidates','dictionary','dictionary_case_bindings','propbank']}
   if key in specs:link.update({'reason':e['reason'],'argument_span':(e['constituency'].get('harmonised') or e['constituency']['original_penn'])['function_span'],'recipient_rejudgment':e['recipient_rejudgment'],'text':e['text']})
   handles['dictionary-example-links.jsonl'].write(json.dumps(link,ensure_ascii=False,separators=(',',':'))+'\n')
  stats['tokens']+=1;stats[e['status']]+=1;rc[e['rule']]+=1;oldlabels[e['original_deprel']]+=1
  if e['status']=='supported':labels[e['proposed_deprel']]+=1;changes['label_retained' if e['proposed_deprel']==e['original_deprel'] else 'label_changed']+=1
  sentence_ok[e['source_sent_id']]=sentence_ok.get(e['source_sent_id'],True) and e['status']=='supported'
  x={k:e[k] for k in fieldnames};x['tokens_in_sentence']=len(e['text'].split());pool=examples[e['rule']];pool.append(x);pool.sort(key=lambda t:(t['tokens_in_sentence'],t['source_sent_id'],t['token_id']));del pool[5:]
 for f in handles.values():f.close()
 assert seen==set(specs)
 changes_by_key={(e['source_sent_id'],e['token_id']):e for e in decisions}
 actual=collections.Counter()
 for path in sorted((source/'data').glob('*.conllu')):
  out=[];old=list(blocks(result/'data'/path.name));original=list(blocks(path));assert len(old)==len(original)
  for (m,rows),(om,ors) in zip(old,original):
   sid=m['source_sent_id'];assert sid==om['source_sent_id']
   out.extend('# '+k+' = '+v for k,v in m.items())
   for r,orr in zip(rows,ors):
    assert r[:11]==orr and len(r)==12
    key=sid,int(r[0]);a=changes_by_key.get(key)
    if a:
     oldlabel=r[11];r=r[:11]+[a['proposed_deprel']]
     if oldlabel!=r[11]:actual['changed_proposal_fields']+=1
    out.append('\t'.join(r))
   out.append('');stats['sentences']+=1
  (stage/'data'/path.name).write_text('\n'.join(out)+'\n');stats['files']+=1
 summary={**initial,'counts':dict(stats),'supported_labels':dict(labels),'supported_vs_original':dict(changes),'original_labels':dict(oldlabels),'sentence_status':dict(collections.Counter('fully_supported' if v else 'has_review' for v in sentence_ok.values())),'rules':[{'id':k,'status':v[0],'label':v[1],'group':v[2],'reason':v[3],'tokens':rc[k]} for k,v in rules.items()]}
 summary['recipient_rejudgment']={'targets':216,'supported':sum(e['status']=='supported' for e in decisions),'remaining':sum(e['status']!='supported' for e in decisions),'labels':dict(collections.Counter(e['proposed_deprel'] for e in decisions)),'HEAD_unchanged':True,'non_target_decisions_unchanged':True}
 for name in handles:(stage/name).replace(result/name)
 for path in (stage/'data').glob('*.conllu'):path.replace(result/'data'/path.name)
 for k,v in preserved_examples.items():
  if k not in RECIPIENT_RULES and k!='recipient_review':examples[k]=v
 write_json(result/'summary.json',summary);write_json(result/'examples.json',dict(examples));export_review_tables(result,summary)
 after=hashlib.sha256()
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line)
  if (e['source_sent_id'],e['token_id']) not in specs:after.update(line.encode())
 assert non_target_hash.hexdigest()==after.hexdigest()
 decisions.sort(key=lambda e:e['recipient_rejudgment']['case_index'])
 def portable(e):return {k:e[k] for k in fieldnames+['recipient_rejudgment']}
 representatives=[portable(e) for e in decisions if e['recipient_rejudgment']['case_index'] in {1,2,12,18,39,45,124,155,179,189,207}]
 report={**summary['recipient_rejudgment'],'status':'dictionary_first_evidence_based_proposals_not_independent_gold','guideline_policy':ledger['policy'],'by_rule':dict(collections.Counter(e['rule'] for e in decisions)),'representatives':representatives,'remaining_cases':[portable(e) for e in decisions if e['status']!='supported'],'finalized_cases':[portable(e) for e in decisions if e['recipient_rejudgment'].get('final_adjudication')],'validation':{'all_216_guarded_cases_found':True,'all_selected_dictionary_frame_ids_exist':True,'non_target_decision_bytes_preserved':True,'non_target_decisions_digest':after.hexdigest(),'original_propbank_annotations_untouched':True,'original_dictionary_untouched':True,'original_11_fields_preserved':True,'HEAD_unchanged':True,'proposal_fields_changed_from_initial_assessment':sum(e['status']=='supported' for e in decisions)}}
 write_json(result/'recipient-rejudgment-summary.json',report)
 with (result/'recipient-rejudgment.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['source_sent_id','split','token_id','form','head','head_form','original_deprel','proposed_deprel','status','frame_candidates','reason','text'])
  for e in decisions:w.writerow([e['source_sent_id'],e['split'],e['token_id'],e['form'],e['head'],e['head_form'],e['original_deprel'],e['proposed_deprel'],e['status'],' | '.join(f['frame_id'] for f in e['recipient_rejudgment']['construction_frames']),e['reason'],e['text']])
 shutil.rmtree(stage)
 print(json.dumps({k:report[k] for k in ['targets','supported','remaining','labels','HEAD_unchanged']},ensure_ascii=False,indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['source','result','dictionary','propbank']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--adjudications',type=Path,default=ROOT/'resources/recipient-deprel-adjudications.json')
 a=p.parse_args();main(a.source,a.result,a.dictionary,a.propbank,a.adjudications)
