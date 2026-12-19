#!/usr/bin/env python3
"""Independent read-back of proposals on immutable Penn HEAD records."""
import argparse,collections,csv,hashlib,json,sqlite3
from pathlib import Path
from corpus_io import blocks

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(source,out):
 if (out/'enumeration-comma-revision-summary.json').exists():
  from apply_enumeration_commas import validate as validate_comma_revision
  validate_comma_revision(source,out)
  result=json.loads((out/'validation.json').read_text());print(json.dumps(result,ensure_ascii=False,indent=2));return result
 summary=json.loads((out/'summary.json').read_text());allowed={x['label'] for x in summary['guide_inventory']}
 stats=collections.Counter();proposed=collections.Counter();states=collections.Counter();index={}
 for path in sorted((source/'data').glob('*.conllu')):
  assert digest(path)==summary['input_fingerprints'][path.name],('input_HEAD_changed',path.name)
  old=list(blocks(path));new=list(blocks(out/'data'/path.name));assert len(old)==len(new)
  stats['files']+=1
  for (h,rs),(nh,nrs) in zip(old,new):
   sid=h['source_sent_id'];assert h['sent_id']==nh['sent_id'] and len(rs)==len(nrs)
   assert all(nh[k]==(v+' DEPREL_PROPOSED' if k=='columns' else v) for k,v in h.items()),('source_headers_changed',sid)
   assert len(nh['columns'].split())==12
   heads={int(r[0]):int(r[10]) for r in nrs}
   assert sum(v==0 for v in heads.values())==1
   for a,b in zip(rs,nrs):
    assert len(a)==11 and len(b)==12 and b[:11]==a,('original_fields_changed',sid,a[0])
    i=int(b[0]);lab=b[11]
    assert lab=='_' or lab in allowed
    assert (lab=='root')==(heads[i]==0),('root_label',sid,i)
    seen=set();j=i
    while j:
     assert j not in seen and j in heads,('invalid_frozen_tree',sid,i)
     seen.add(j);j=heads[j]
    index[sid,i]=(lab,heads[i],a[7]);stats['tokens']+=1
   stats['sentences']+=1
 assert {p.name for p in (out/'data').glob('*.conllu')}=={p.name for p in (source/'data').glob('*.conllu')}
 broad_path=out/'reassessment-summary.json'
 broad=json.loads(broad_path.read_text()) if broad_path.exists() else None
 aux_path=out/'auxiliary-rejudgment-summary.json'
 aux=json.loads(aux_path.read_text()) if aux_path.exists() else None
 aux_keys={(e['source_sent_id'],e['token_id']) for e in map(json.loads,(out/'auxiliary-rejudgment.jsonl').open())} if aux else set()
 if broad:
  plan={(a['source_sent_id'],a['token_id']):a for a in map(json.loads,(out/'reassessment.jsonl').open())}
  broad_seen=set();previous_confirmed=hashlib.sha256();newly_supported=0;selected_frames={}
 target_path=out/'recipient-rejudgment-summary.json'
 rejudgment=json.loads(target_path.read_text()) if target_path.exists() else None
 if rejudgment:
  ledger=json.loads((Path(__file__).resolve().parents[1]/'resources/recipient-deprel-adjudications.json').read_text())['records']
  targets={(r['source_sent_id'],r['token_id']):r for r in ledger}
  checked=set();unchanged=hashlib.sha256()
 before_path=out/'three-case-finalization-before.json'
 before=json.loads(before_path.read_text()) if before_path.exists() else None
 final_keys={('303003.fid.utf8-s00016',16),('320008.fid.utf8-s00041',15),('320008.fid.utf8-s00062',14)}
 final_other=hashlib.sha256()
 seen=set();rule_counts=collections.Counter();rule_specs={r['id']:r for r in summary['rules']}
 for line in (out/'token-decisions.jsonl').open():
  e=json.loads(line);key=e['source_sent_id'],e['token_id'];assert key not in seen;seen.add(key)
  if before and not broad and key not in final_keys:final_other.update(line.encode())
  if broad:
   if key in plan:
    a=plan[key];broad_seen.add(key);assert e['unresolved_reassessment']==a
    historical_label=e['initial_auxiliary_assessment']['proposed_deprel'] if key in aux_keys else e['proposed_deprel']
    assert (e['head'],e['form'],historical_label)==(a['head'],a['form'],a['proposed_deprel'])
    assert e['initial_deprel_review']['proposed_deprel']=='_'
    if a['resolution_rule']:
     assert e['status']=='supported' and e['rule']==a['resolution_rule'];newly_supported+=1
    elif key in aux_keys:assert e['initial_auxiliary_assessment']['status']==a['initial_status'] and e['initial_auxiliary_assessment']['proposed_deprel']=='_'
    else:assert e['status']==a['initial_status'] and e['proposed_deprel']=='_'
    for f in a['selected_frame_evidence']:selected_frames[f['frame_id']]=f['pattern']
   else:
    assert e['status']=='supported';previous_confirmed.update(line.encode())
  if rejudgment:
   if key in targets:
    a=targets[key];checked.add(key)
    assert (e['head'],e['form'],e['proposed_deprel'],e['status'])==(a['head'],a['form'],a['label'],a['status'])
    assert e['initial_recipient_assessment']['rule']=='recipient_review'
    assert e['recipient_rejudgment']['role_annotations_added']==0 and not e['recipient_rejudgment']['HEAD_changed']
    assert {f['frame_id'] for f in e['recipient_rejudgment']['construction_frames']}==set(a['construction_frame_candidates'])
   else:unchanged.update(line.encode())
  assert index[key]==(e['proposed_deprel'],e['head'],e['original_deprel'])
  assert e['status']==rule_specs[e['rule']]['status'];assert set(e['candidates'])<=allowed
  if e['status']=='supported':
   assert e['proposed_deprel']!='_' and e['candidates']==[e['proposed_deprel']];proposed[e['proposed_deprel']]+=1
   assert e['proposed_deprel']==rule_specs[e['rule']]['label']
  else:assert e['proposed_deprel']=='_'
  if e['rule'] in {'auxiliary_functional_head','quotation_functional_head'}:
   assert not e['candidates'] and e['status']=='policy_review'
  if e['rule']=='clausal_subject':
   c=e['constituency'].get('harmonised') or e['constituency']['original_penn'];assert c['function_category'].startswith('S-')
  if e['rule']=='nominal_subject':
   c=e['constituency'].get('harmonised') or e['constituency']['original_penn'];assert c['function_category'].startswith('NP-')
  if e['rule']=='recipient':assert e['dictionary_case_bindings'] and e['propbank']
  if e['rule']=='relative_clause':assert e['proposed_deprel']=='acl:relcl'
  states[e['status']]+=1;rule_counts[e['rule']]+=1
 if rejudgment:
  assert checked==set(targets) and len(checked)==216
  if not broad:assert unchanged.hexdigest()==rejudgment['validation']['non_target_decisions_digest']
  assert rejudgment['supported']==sum(a['status']=='supported' for a in targets.values())==216
  assert rejudgment['remaining']==0
  csvrows=list(csv.DictReader((out/'recipient-rejudgment.csv').open(encoding='utf-8-sig')))
  assert len(csvrows)==216 and all(None not in r and r['text'] and r['proposed_deprel']==targets[r['source_sent_id'],int(r['token_id'])]['label'] and r['original_deprel']==index[r['source_sent_id'],int(r['token_id'])][2] for r in csvrows)
  finals=[a for a in targets.values() if a.get('final_adjudication')]
  assert {(a['source_sent_id'],a['token_id'],a['head'],a['label']) for a in finals}=={('303003.fid.utf8-s00016',16,17,'obl:arg'),('320008.fid.utf8-s00041',15,16,'obl:arg'),('320008.fid.utf8-s00062',14,20,'conj')}
 if before and not broad:assert final_other.hexdigest()==before['non_target_decision_digest'], 'changes_outside_final_three'
 if broad:
  assert len(broad_seen)==len(plan)==broad['initial_unresolved']
  assert newly_supported==broad['resolved'] and broad['remaining']==len(plan)-newly_supported
  assert previous_confirmed.hexdigest()==broad['validation']['unchanged_confirmed_decision_digest']
  assert stats['tokens']-len(plan)==broad['validation']['unchanged_confirmed_records']
  db=sqlite3.connect('file:'+str((out/'sejong-valency-with-penn-deprel-examples.sqlite').resolve())+'?mode=ro',uri=True)
  for fid,pattern in selected_frames.items():assert db.execute('SELECT pattern FROM frames WHERE frame_id=?',(fid,)).fetchone()==(pattern,)
  db.close()
  csvrows=list(csv.DictReader((out/'reassessment.csv').open(encoding='utf-8-sig')))
  assert len(csvrows)==len(plan) and all(None not in r and r['proposed_deprel']==(plan[r['source_sent_id'],int(r['token_id'])]['proposed_deprel'] if (r['source_sent_id'],int(r['token_id'])) in aux_keys else index[r['source_sent_id'],int(r['token_id'])][0]) and int(r['head'])==index[r['source_sent_id'],int(r['token_id'])][1] for r in csvrows)
 assert len(seen)==stats['tokens'] and dict(proposed)==summary['supported_labels']
 assert all(rule_counts[k]==v['tokens'] for k,v in rule_specs.items())
 assert all(states[k]==summary['counts'][k] for k in states)
 assert all(stats[k]==summary['counts'][k] for k in stats)
 for name,status in [('proposals.jsonl','supported'),('review.jsonl',None)]:
  count=0
  for l in (out/name).open():
   e=json.loads(l);assert (e['status']==status) if status else e['status']!='supported';count+=1
  assert count==(states['supported'] if status else states['context_review']+states['policy_review'])
 # Explicit user-confirmed regression anchors remain untouched.
 for sid,i,h in [('302002.fid.utf8-s00014',12,14),('302002.fid.utf8-s00014',10,12),('302002.fid.utf8-s00014',1,9),('303002.fid.utf8-s00031',7,6),('302005.fid.utf8-s00004',4,3)]:
  assert index[sid,i][1]==h
 result={'passed':True,'counts':dict(stats),'states':dict(states),'all_11_input_fields_preserved':True,'original_headers_preserved_except_columns_extension':True,'frozen_HEAD_single_root_acyclic':True,'all_labels_in_published_inventory':True,'unknowns_explicit_underscore':True,'proposals_match_individual_evidence':True,'policy_conflicts_not_silently_relabelled':True,'user_confirmed_HEAD_cases_preserved':True,'scope':'Penn Korean only; no public guide modifications; no gold accuracy claim.'}
 if rejudgment:result['recipient_rejudgment']={'targets':216,'supported':rejudgment['supported'],'remaining':rejudgment['remaining'],'three_final_cases_checked':True,'target_guards_verified':True,'non_target_byte_check_in_original_stage':True}
 if before and not broad:result['final_three_only']={'other_132038_decision_records_byte_identical':True,'HEAD_and_first_11_fields_preserved':True,'changed_proposal_fields':3}
 if broad:result['unresolved_reassessment']={'reviewed':len(plan),'newly_supported':newly_supported,'remaining':broad['remaining'],'previously_confirmed_byte_identical':broad['validation']['unchanged_confirmed_records'],'selected_dictionary_frame_patterns_verified':len(selected_frames),'all_original_11_fields_and_HEAD_preserved':True,'last_three_recipient_cases_preserved':True}
 if aux:
  result['unresolved_reassessment']['stage']='historical_before_auxiliary_rejudgment'
  av=json.loads((out/'auxiliary-validation.json').read_text());assert av['passed']
  result['auxiliary_rejudgment']=av
  result['current_remaining']=states['context_review']+states['policy_review']
 if summary.get('auxiliary_policy_adoption'):
  policy=json.loads((out/'auxiliary-policy-adoption-validation.json').read_text());assert policy['passed']
  result['auxiliary_policy_adoption']=policy
  result['current_remaining']=states['context_review']+states['policy_review']
 (out/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();validate(a.source,a.out)
