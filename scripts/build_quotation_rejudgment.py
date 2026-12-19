#!/usr/bin/env python3
"""Link adopted quotation examples to the dictionary and publish compact evidence."""
import argparse,collections,json,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def link(heads,result):
 plans=list(map(json.loads,(result/'quotation-rejudgment.jsonl').open()));assert len(plans)==1374
 path=heads/'sejong-valency-with-penn-dependency-examples.sqlite';db=sqlite3.connect(path)
 names=[n for n, in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='quotation_relation_examples'")]
 before={n:db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0] for n in names}
 db.execute('''CREATE TABLE IF NOT EXISTS quotation_relation_examples(
  source_sent_id TEXT,token_id INTEGER,sent_id TEXT,split TEXT,head INTEGER,
  deprel TEXT,example TEXT,evidence_json TEXT,PRIMARY KEY(source_sent_id,token_id))''')
 for p in plans:
  values=(p['source_sent_id'],p['token_id'],p['sent_id'],p['split'],p['head'],p['proposed_deprel'],p['text'],json.dumps(p,ensure_ascii=False,separators=(',',':')))
  found=db.execute('SELECT * FROM quotation_relation_examples WHERE source_sent_id=? AND token_id=?',values[:2]).fetchone()
  if found:assert found==values
  else:db.execute('INSERT INTO quotation_relation_examples VALUES(?,?,?,?,?,?,?,?)',values)
 db.commit()
 assert {n:db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0] for n in names}==before
 assert db.execute('SELECT count(*) FROM quotation_relation_examples').fetchone()[0]==1374
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok';db.close()
 return {'examples':1374,'original_tables_and_examples_preserved':True}
def public_ref(r):
 return {k:r[k] for k in ['query','word_no','headword','url','sense_index_in_snapshot','sense_example_id','pos']}
def build(result,heads,work,site):
 validation=json.loads((result/'quotation-rejudgment-validation.json').read_text());assert validation['passed']
 dictionary=json.loads((result/'dictionary-validation.json').read_text());assert dictionary['quotation_examples_match_final_audit']==1374
 report=json.loads((result/'quotation-rejudgment-summary.json').read_text())
 plans=list(map(json.loads,(result/'quotation-rejudgment.jsonl').open()));bykey={(e['source_sent_id'],e['token_id']):e for e in plans}
 for dbpath in [heads/'sejong-valency-with-penn-dependency-examples.sqlite',result/'sejong-valency-with-penn-deprel-examples.sqlite']:
  db=sqlite3.connect('file:'+str(dbpath.resolve())+'?mode=ro',uri=True)
  for p in plans:
   found=db.execute('SELECT head,deprel,evidence_json FROM quotation_relation_examples WHERE source_sent_id=? AND token_id=?',(p['source_sent_id'],p['token_id'])).fetchone()
   assert found and (found[0],found[1],json.loads(found[2]))==(p['head'],p['proposed_deprel'],p)
  db.close()
 wanted=[('302002.fid.utf8-s00014',10),('307000.fid.utf8-s00013',27),('310007.fid.utf8-s00017',21),('303006.fid.utf8-s00030',17),('306002.fid.utf8-s00078',33)]
 examples=[]
 for k in wanted:
  p=bykey[k]
  keep={f:p[f] for f in ['source_sent_id','sent_id','split','token_id','form','head','head_form','outer_head','outer_form','source_quotation_kind','semantic_category','proposed_deprel','rule','group','reason','sejong_frame_correspondence','selected_frame_evidence','clausal_frame_candidates','original_content_span','original_content_category','original_quoted_domain','text','controller','prediction_due_to_Sejong_entry_absence']}
  keep['stdict_marker_references']=[public_ref(r) for r in p['stdict_marker_references']]
  keep['stdict_governing_predicate_references']=[public_ref(r) for r in p['stdict_governing_predicate_references']]
  examples.append(keep)
 compact={k:v for k,v in report.items() if k not in ['before_data_fingerprints','before_decisions_fingerprint','frozen_head_layer_fingerprints','private_work_relative','head_output_relative_to_deprel']}
 compact.update(validation=validation,dictionary_examples_linked=1374,examples=examples)
 (site/'reports/quotation-rejudgment.json').write_text(json.dumps(compact,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'applied':compact['by_relation'],'remaining':compact['counts_after']['context_review'],'dictionary_examples_linked':1374},ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['result','heads','work']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--site',type=Path,default=ROOT);p.add_argument('--link',action='store_true');a=p.parse_args()
 if a.link:print(json.dumps(link(a.heads,a.result),ensure_ascii=False))
 else:build(a.result,a.heads,a.work,a.site)

