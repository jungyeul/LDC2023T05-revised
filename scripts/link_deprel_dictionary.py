#!/usr/bin/env python3
"""Add dependency-assessment examples to a copy of the linked dictionary."""
import argparse,hashlib,json,sqlite3
from pathlib import Path

def verify_auxiliary_links(db,result):
 path=result/'auxiliary-rejudgment.jsonl'
 if not path.exists():return 0
 n=0
 for line in path.open():
  a=json.loads(line)
  row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(a['source_sent_id'],a['token_id'])).fetchone();assert row
  linked=json.loads(row[0]);assert linked['auxiliary_rejudgment']==a
  final=linked.get('name_parenthetical_revision',linked.get('coordination_star_revision',linked.get('detached_function_revision',linked.get('klue_policy_transfer_revision',linked.get('separated_marker_revision',linked.get('open_head_rejudgment',linked.get('residual_rejudgment',linked.get('auxiliary_policy_adoption',a))))))))
  assert (linked['head'],linked['proposed_deprel'],linked['status'])==(final['head'],final['proposed_deprel'],final['status']);n+=1
 assert n==2968
 return n

def main(source,result):
 target=result/'sejong-valency-with-penn-deprel-examples.sqlite'
 if target.exists():target.unlink()
 original=sqlite3.connect('file:'+str(source.resolve())+'?mode=ro',uri=True)
 db=sqlite3.connect(target);original.backup(db)
 original_counts={name:original.execute('SELECT count(*) FROM "'+name+'"').fetchone()[0] for (name,) in original.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
 db.execute('''CREATE TABLE dependency_deprel_examples(
 example_id TEXT PRIMARY KEY, source_sent_id TEXT, sent_id TEXT, source_file TEXT,
 split TEXT, token_id INTEGER, form TEXT, head INTEGER, proposed_deprel TEXT,
 status TEXT, dictionary_candidates_json TEXT, evidence_json TEXT)''')
 n=0
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);key=hashlib.sha256((e['source_sent_id']+':'+str(e['token_id'])+':'+str(e['head'])).encode()).hexdigest()[:24]
  db.execute('INSERT INTO dependency_deprel_examples VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
   (key,e['source_sent_id'],e['sent_id'],e['source_file'],e['split'],e['token_id'],e['form'],e['head'],e['proposed_deprel'],e['status'],json.dumps(e['dictionary'],ensure_ascii=False),line.rstrip()))
  n+=1
 db.execute('CREATE INDEX dependency_deprel_source_idx ON dependency_deprel_examples(source_sent_id,token_id)')
 db.commit()
 for name,count in original_counts.items():assert db.execute('SELECT count(*) FROM "'+name+'"').fetchone()[0]==count
 assert db.execute('SELECT count(*) FROM dependency_deprel_examples').fetchone()[0]==n
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
 # Check the copied dictionary against the final corpus decisions, not only
 # against the intermediate link export used to construct this table.
 decisions={}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);decisions[e['source_sent_id'],e['token_id']]=(e['head'],e['proposed_deprel'],e['status'])
 checked=reviewed=0
 for sid,token,head,label,status,evidence in db.execute('SELECT source_sent_id,token_id,head,proposed_deprel,status,evidence_json FROM dependency_deprel_examples'):
  assert (head,label,status)==decisions[sid,token],(sid,token)
  e=json.loads(evidence)
  if e.get('unresolved_reassessment'):
   a=e['unresolved_reassessment']
   if e.get('name_parenthetical_revision'):assert (e['name_parenthetical_revision']['head'],e['name_parenthetical_revision']['proposed_deprel'])==(head,label)
   elif e.get('coordination_star_revision'):assert (e['coordination_star_revision']['head'],e['coordination_star_revision']['proposed_deprel'])==(head,label)
   elif e.get('detached_function_revision'):assert (e['detached_function_revision']['head'],e['detached_function_revision']['proposed_deprel'])==(head,label)
   elif e.get('klue_policy_transfer_revision'):assert (e['klue_policy_transfer_revision']['head'],e['klue_policy_transfer_revision']['proposed_deprel'])==(head,label)
   elif e.get('separated_marker_revision'):assert (e['separated_marker_revision']['head'],e['separated_marker_revision']['proposed_deprel'])==(head,label)
   elif e.get('open_head_rejudgment'):assert (e['open_head_rejudgment']['head'],e['open_head_rejudgment']['proposed_deprel'])==(head,label)
   elif e.get('residual_rejudgment'):assert (e['residual_rejudgment']['head'],e['residual_rejudgment']['proposed_deprel'])==(head,label)
   elif e.get('quotation_rejudgment'):assert (e['quotation_rejudgment']['head'],e['quotation_rejudgment']['proposed_deprel'])==(head,label)
   elif e.get('auxiliary_policy_adoption'):assert (e['auxiliary_policy_adoption']['head'],e['auxiliary_policy_adoption']['proposed_deprel'])==(head,label)
   elif e.get('auxiliary_rejudgment'):assert (e['auxiliary_rejudgment']['head'],e['auxiliary_rejudgment']['proposed_deprel'])==(head,label)
   else:assert (a['head'],a['proposed_deprel'])==(head,label)
   expected_span=e['name_parenthetical_revision']['original_span'] if e.get('name_parenthetical_revision') else e['coordination_star_revision']['original_span'] if e.get('coordination_star_revision') else e['detached_function_revision']['original_span'] if e.get('detached_function_revision') else e['klue_policy_transfer_revision']['original_span'] if e.get('klue_policy_transfer_revision') else e['separated_marker_revision']['original_span'] if e.get('separated_marker_revision') else e['open_head_rejudgment']['original_span'] if e.get('open_head_rejudgment') else e['residual_rejudgment']['original_span'] if e.get('residual_rejudgment') else e['quotation_rejudgment']['original_content_span'] if e.get('quotation_rejudgment') else e['auxiliary_rejudgment']['constituency']['original_penn']['span'] if e.get('auxiliary_rejudgment') else a['facts']['original_span']
   assert e['argument_span']==expected_span;reviewed+=1
  checked+=1
 assert checked==n
 aux_linked=verify_auxiliary_links(db,result)
 quote_linked=0
 if (result/'quotation-rejudgment.jsonl').exists():
  for line in (result/'quotation-rejudgment.jsonl').open():
   q=json.loads(line);row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(q['source_sent_id'],q['token_id'])).fetchone();assert row
   linked=json.loads(row[0]);assert linked['quotation_rejudgment']==q;final=linked.get('name_parenthetical_revision',linked.get('coordination_star_revision',linked.get('detached_function_revision',linked.get('klue_policy_transfer_revision',q))));assert linked['proposed_deprel']==final['proposed_deprel'] and linked['argument_span']==(final['original_span'] if linked.get('name_parenthetical_revision') or linked.get('coordination_star_revision') or linked.get('detached_function_revision') or linked.get('klue_policy_transfer_revision') else q['original_content_span']);quote_linked+=1
  assert quote_linked==1374
 residual_linked=0
 if (result/'residual-rejudgment.jsonl').exists():
  for line in (result/'residual-rejudgment.jsonl').open():
   p=json.loads(line);row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(p['source_sent_id'],p['token_id'])).fetchone();assert row
   linked=json.loads(row[0]);assert linked['residual_rejudgment']==p
   final=linked.get('name_parenthetical_revision',linked.get('coordination_star_revision',linked.get('detached_function_revision',linked.get('klue_policy_transfer_revision',linked.get('separated_marker_revision',linked.get('open_head_rejudgment',p))))));assert (linked['proposed_deprel'],linked['status'],linked['argument_span'])==(final['proposed_deprel'],final['status'],final['original_span']);residual_linked+=1
  assert residual_linked==3773 and db.execute('SELECT count(*) FROM residual_relation_examples').fetchone()[0]==3773
 repair_linked=0
 if (result/'open-head-rejudgment.jsonl').exists():
  for line in (result/'open-head-rejudgment.jsonl').open():
   p=json.loads(line);row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(p['source_sent_id'],p['token_id'])).fetchone();assert row
   linked=json.loads(row[0]);assert linked['open_head_rejudgment']==p;final=linked.get('name_parenthetical_revision',linked.get('coordination_star_revision',linked.get('detached_function_revision',linked.get('klue_policy_transfer_revision',linked.get('separated_marker_revision',p)))));assert (linked['head'],linked['proposed_deprel'],linked['argument_span'])==(final['head'],final['label'],final['original_span']);repair_linked+=1
  assert repair_linked==147 and db.execute('SELECT count(*) FROM head_deprel_repair_examples').fetchone()[0]==147
 marker_linked=0
 if (result/'separated-marker-rejudgment.jsonl').exists():
  for line in (result/'separated-marker-rejudgment.jsonl').open():
   p=json.loads(line);row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(p['source_sent_id'],p['token_id'])).fetchone();assert row
   linked=json.loads(row[0]);assert linked['separated_marker_revision']==p;final=linked.get('name_parenthetical_revision',linked.get('coordination_star_revision',linked.get('detached_function_revision',linked.get('klue_policy_transfer_revision',p))));assert (linked['head'],linked['proposed_deprel'],linked['argument_span'])==(final['head'],final['label'],final['original_span']);marker_linked+=1
  assert marker_linked==80 and db.execute('SELECT count(*) FROM separated_marker_examples').fetchone()[0]==80 and db.execute('SELECT count(*) FROM separated_marker_reviews').fetchone()[0]==66
 transfer_linked=0
 if (result/'klue-policy-transfer-rejudgment.jsonl').exists():
  for line in (result/'klue-policy-transfer-rejudgment.jsonl').open():
   p=json.loads(line);row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(p['source_sent_id'],p['token_id'])).fetchone();assert row
   linked=json.loads(row[0]);assert linked['klue_policy_transfer_revision']==p;final=linked.get('name_parenthetical_revision',linked.get('coordination_star_revision',linked.get('detached_function_revision',p)));assert (linked['head'],linked['proposed_deprel'],linked['argument_span'])==(final['head'],final['label'],final['original_span']);transfer_linked+=1
  assert transfer_linked==sum(1 for _ in (result/'klue-policy-transfer-rejudgment.jsonl').open()) and db.execute('SELECT count(*) FROM klue_policy_transfer_examples').fetchone()[0]==transfer_linked
 detached_linked=0
 if (result/'detached-function-rejudgment.jsonl').exists():
  for line in (result/'detached-function-rejudgment.jsonl').open():
   p=json.loads(line);row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(p['source_sent_id'],p['token_id'])).fetchone();assert row
   e=json.loads(row[0]);final=e.get('name_parenthetical_revision',e.get('coordination_star_revision',p));assert e['detached_function_revision']==p and (e['head'],e['proposed_deprel'],e['argument_span'])==(final['head'],final['label'],final['original_span']);detached_linked+=1
  assert detached_linked==db.execute('SELECT count(*) FROM detached_function_examples').fetchone()[0]
 coordination_linked=0
 if (result/'coordination-star-rejudgment.jsonl').exists():
  for line in (result/'coordination-star-rejudgment.jsonl').open():
   p=json.loads(line);row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(p['source_sent_id'],p['token_id'])).fetchone();assert row
   e=json.loads(row[0]);final=e.get('name_parenthetical_revision',p);assert e['coordination_star_revision']==p and (e['head'],e['proposed_deprel'],e['argument_span'])==(final['head'],final['label'],final['original_span']);coordination_linked+=1
  assert coordination_linked==db.execute('SELECT count(*) FROM coordination_star_examples').fetchone()[0]
 names_linked=0
 if (result/'name-parenthetical-rejudgment.jsonl').exists():
  for line in (result/'name-parenthetical-rejudgment.jsonl').open():
   p=json.loads(line);row=db.execute('SELECT evidence_json FROM dependency_deprel_examples WHERE source_sent_id=? AND token_id=?',(p['source_sent_id'],p['token_id'])).fetchone();assert row
   e=json.loads(row[0]);assert e['name_parenthetical_revision']==p and (e['head'],e['proposed_deprel'],e['argument_span'])==(p['head'],p['label'],p['original_span']);names_linked+=1
  assert names_linked==db.execute('SELECT count(*) FROM name_parenthetical_examples').fetchone()[0]
 db.close();original.close()
 adopted_links=sum(1 for line in (result/'dictionary-example-links.jsonl').open() if json.loads(line).get('auxiliary_policy_adoption'))
 report={'name_parenthetical_rows_linked':names_linked,'coordination_star_rows_linked':coordination_linked,'examples_added':n,'detached_function_rows_linked':detached_linked,'klue_policy_transfer_changed_rows_linked':transfer_linked,'separated_marker_changed_rows_linked':marker_linked,'authorized_HEAD_DEPREL_repairs_linked':repair_linked,'original_tables_and_examples_preserved':True,'original_table_counts':original_counts,'new_table':'dependency_deprel_examples','dictionary_copy':target.name,'sense_status':'candidate_not_uniquely_assigned','includes_review_examples':True,'source_dictionary_unchanged':True,'links_match_final_token_decisions':checked,'reassessed_examples_with_source_scope':reviewed,'auxiliary_examples_match_final_audit':aux_linked,'adopted_auxiliary_ccomp_examples':adopted_links,'quotation_examples_match_final_audit':quote_linked,'residual_examples_match_final_audit':residual_linked}
 (result/'dictionary-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='original_table_counts'},ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--result',type=Path,required=True);a=p.parse_args();main(a.source,a.result)
