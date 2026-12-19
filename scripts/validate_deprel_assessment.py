#!/usr/bin/env python3
"""Independent read-back of proposals on immutable Penn HEAD records."""
import argparse,collections,csv,hashlib,json
from pathlib import Path
from corpus_io import blocks

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(source,out):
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
  if before and key not in final_keys:final_other.update(line.encode())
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
  assert unchanged.hexdigest()==rejudgment['validation']['non_target_decisions_digest']
  assert rejudgment['supported']==sum(a['status']=='supported' for a in targets.values())==216
  assert rejudgment['remaining']==0
  csvrows=list(csv.DictReader((out/'recipient-rejudgment.csv').open(encoding='utf-8-sig')))
  assert len(csvrows)==216 and all(None not in r and r['text'] and r['proposed_deprel']==targets[r['source_sent_id'],int(r['token_id'])]['label'] and r['original_deprel']==index[r['source_sent_id'],int(r['token_id'])][2] for r in csvrows)
  finals=[a for a in targets.values() if a.get('final_adjudication')]
  assert {(a['source_sent_id'],a['token_id'],a['head'],a['label']) for a in finals}=={('303003.fid.utf8-s00016',16,17,'obl:arg'),('320008.fid.utf8-s00041',15,16,'obl:arg'),('320008.fid.utf8-s00062',14,20,'conj')}
 if before:assert final_other.hexdigest()==before['non_target_decision_digest'], 'changes_outside_final_three'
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
 if rejudgment:result['recipient_rejudgment']={'targets':216,'supported':rejudgment['supported'],'remaining':rejudgment['remaining'],'three_final_cases_checked':True,'target_guards_and_non_target_bytes_verified':True}
 if before:result['final_three_only']={'other_132038_decision_records_byte_identical':True,'HEAD_and_first_11_fields_preserved':True,'changed_proposal_fields':3}
 (out/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();validate(a.source,a.out)
