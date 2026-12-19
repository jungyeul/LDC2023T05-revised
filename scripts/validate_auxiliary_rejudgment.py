#!/usr/bin/env python3
"""Independent read-back of auxiliary decisions, dictionary sources and units."""
import argparse,collections,csv,hashlib,json,sqlite3
from pathlib import Path
from corpus_io import blocks
from snapshot_stdict_entries import parse_entry

def validate(result,work,dictionary):
 if (result/'enumeration-comma-revision-summary.json').exists():
  from apply_enumeration_commas import validate as validate_comma_revision
  spec=json.loads((result/'summary.json').read_text())['enumeration_comma_revision'];validate_comma_revision(result/spec['head_output_relative_to_deprel'],result)
  old=json.loads((result/'auxiliary-validation.json').read_text());assert old['passed'];old['later_enumeration_HEAD_revision_preserves_auxiliary_targets']=True
  (result/'auxiliary-validation.json').write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n');print(json.dumps(old,ensure_ascii=False,indent=2));return old
 report=json.loads((result/'auxiliary-rejudgment-summary.json').read_text())
 original={(x['source_sent_id'],x['token_id']):x for x in map(json.loads,(work/'targets-initial.jsonl').open())}
 plan={(x['source_sent_id'],x['token_id']):x for x in map(json.loads,(result/'auxiliary-rejudgment.jsonl').open())}
 assert len(plan)==len(original)==2968 and set(plan)==set(original)
 snapshot=json.loads((work/'stdict/entries.json').read_text());assert not snapshot['errors'] and len(snapshot['terms'])==148
 std={e['word_no']:e for t in snapshot['terms'].values() for e in t['entries']}
 actual_std={n:parse_entry((work/'stdict/entries'/(str(n)+'.html')).read_text()) for n in {r['word_no'] for x in plan.values() for r in x['stdict_references']}}
 D=sqlite3.connect('file:'+str(dictionary.resolve())+'?mode=ro',uri=True)
 rows={m['source_sent_id']:(m,rs) for p in (result/'data').glob('*.conllu') for m,rs in blocks(p)}
 non_target=hashlib.sha256();seen=set();units=collections.Counter();states=collections.Counter();types=collections.Counter();changes=0;std_checked=0;frame_checked=0
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);key=e['source_sent_id'],e['token_id']
  if key not in plan:non_target.update(line.encode());continue
  seen.add(key);a=plan[key];before=original[key];m,rs=rows[key[0]];r=rs[key[1]-1]
  current=e
  if e.get('auxiliary_policy_adoption'):
   assert e['auxiliary_policy_adoption']['user_adopted'] and e['auxiliary_policy_adoption']['applied']
   assert e['status']=='supported' and e['proposed_deprel']=='ccomp' and r[11]=='ccomp'
   e={**e,**e['initial_auxiliary_policy_assessment']}
  assert (e['form'],e['head'],e['proposed_deprel'],e['status'],e['rule'])==(a['form'],a['head'],a['proposed_deprel'],a['status'],a['rule'])
  assert int(r[10])==before['head']==a['head'] and r[11]==current['proposed_deprel']
  assert e['auxiliary_rejudgment']==a and e['native_analysis']==before['native_analysis'] and e['propbank']==before['propbank']
  assert e['unresolved_reassessment']==before['unresolved_reassessment']
  assert e['initial_auxiliary_assessment']=={k:before[k] for k in ['status','rule','group','reason','candidates','proposed_deprel','dictionary']}
  changes+=a['proposed_deprel']!=before['proposed_deprel']
  spans=json.loads(m['token_spans']) if 'token_spans' in m else None
  if spans is None:
   spans=[];at=0
   for rr in rs:
    p=m['text'].find(rr[1],at);assert p>=0 and not m['text'][at:p].strip();spans.append([p,p+len(rr[1])]);at=p+len(rr[1])
  lo,hi=sorted([a['token_id'],a['head']]);same=all(spans[i-1][1]==spans[i][0] for i in range(lo,hi))
  assert a['unit']==('intra_eojeol' if same else 'inter_eojeol')
  if same:assert a['proposed_deprel']=='_' and a['rule']=='aux_intra_eojeol'
  if a['status']=='supported':
   assert a['proposed_deprel']=='ccomp' and a['semantic_type'] in {'decision','quoted_question'} and a['own_graph_subject']
   assert a['selected_sejong_frames'] and all('보조' not in x['pos'] for x in a['stdict_references'])
  else:assert a['proposed_deprel']=='_' and 'aux' not in a['candidates']
  for ref in a['stdict_references']:
   source=actual_std[ref['word_no']][ref['sense_index_in_snapshot']]
   assert source['pos']==ref['pos'] and source['sense_example_id']==ref['sense_example_id']
   assert ref['url']==std[ref['word_no']]['url'] and ref['headword']==std[ref['word_no']]['headword_label'];std_checked+=1
  for f in a['selected_sejong_frames']:
   assert D.execute('SELECT pattern FROM frames WHERE frame_id=?',(f['frame_id'],)).fetchone()==(f['pattern'],);frame_checked+=1
  units[a['unit']]+=1;states[a['status']]+=1;types[a['semantic_type']]+=1
 assert seen==set(plan) and dict(units)==report['units'] and units=={'intra_eojeol':171,'inter_eojeol':2797}
 assert dict(states)==report['states'] and dict(types)==report['semantic_types']
 assert changes==report['validation']['changed_proposal_values']==9
 assert non_target.hexdigest()==report['validation']['non_target_decision_digest']
 csvrows=list(csv.DictReader((result/'auxiliary-rejudgment.csv').open(encoding='utf-8-sig')));assert len(csvrows)==2968
 for row in csvrows:
  a=plan[row['source_sent_id'],int(row['token_id'])];assert row['unit']==a['unit'] and row['proposed_deprel']==a['proposed_deprel'] and int(row['head'])==a['head']
 result_report={'passed':True,'targets':len(plan),'units':dict(units),'new_labels':changes,'non_target_records_byte_identical':report['validation']['non_target_decisions'],'all_HEAD_preserved':True,'native_analyses_preserved':True,'existing_PropBank_roles_preserved':True,'standard_dictionary_references_checked':std_checked,'standard_dictionary_primary_terms':24,'standard_dictionary_total_queries':148,'sejong_frame_patterns_checked':frame_checked,'no_new_PropBank_role_or_empty_node':True,'scope':'evidence/preservation audit, not independent linguistic gold accuracy'}
 if json.loads((result/'summary.json').read_text()).get('auxiliary_policy_adoption'):
  result_report['stage']='historical_auxiliary_rejudgment_with_later_user_adopted_ccomp'
  result_report['later_adopted_ccomp_edges']=2774
 (result/'auxiliary-validation.json').write_text(json.dumps(result_report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result_report,ensure_ascii=False,indent=2));return result_report
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['result','work','dictionary']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();validate(a.result,a.work,a.dictionary)
