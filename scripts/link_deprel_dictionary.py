#!/usr/bin/env python3
"""Add dependency-assessment examples to a copy of the linked dictionary."""
import argparse,hashlib,json,sqlite3
from pathlib import Path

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
   a=e['unresolved_reassessment'];assert (a['head'],a['proposed_deprel'])==(head,label)
   assert e['argument_span']==a['facts']['original_span'];reviewed+=1
  checked+=1
 assert checked==n
 db.close();original.close()
 report={'examples_added':n,'original_tables_and_examples_preserved':True,'original_table_counts':original_counts,'new_table':'dependency_deprel_examples','dictionary_copy':target.name,'sense_status':'candidate_not_uniquely_assigned','includes_review_examples':True,'source_dictionary_unchanged':True,'links_match_final_token_decisions':checked,'reassessed_examples_with_source_scope':reviewed}
 (result/'dictionary-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='original_table_counts'},ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--result',type=Path,required=True);a=p.parse_args();main(a.source,a.result)
