#!/usr/bin/env python3
"""Publish compact documentation of the approved auxiliary ccomp application."""
import argparse
import csv
import json
from pathlib import Path
from propose_auxiliary_policy import render
ROOT=Path(__file__).resolve().parents[1]

def build(result,work,site):
    report=json.loads((result/'auxiliary-policy-adoption-summary.json').read_text())
    validation=json.loads((result/'auxiliary-policy-adoption-validation.json').read_text());assert validation['passed'] and validation['applied_edges']==2774
    dictionary=json.loads((result/'dictionary-validation.json').read_text());assert dictionary['adopted_auxiliary_ccomp_examples']==2774
    public={k:v for k,v in report.items() if k not in ['before_data_fingerprints','non_target_decision_digest']}
    public['validation']=validation
    public['dictionary_examples_linked']=dictionary['adopted_auxiliary_ccomp_examples']
    (site/'reports/auxiliary-policy-adoption.json').write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
    p=site/'reports/auxiliary-policy-proposals.json';r=json.loads(p.read_text())
    r.setdefault('initial_proposal_title',r['title']);r['title']='보조용언 2,774건의 ccomp 확장과 적용';r.setdefault('initial_proposal_status',r['status']);r.setdefault('proposal_creation_validation',r['validation']);r['validation']=validation;r['status']='user_adopted_and_applied';r['adoption']=public
    p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');render(r,site)
    p=site/'reports/auxiliary-rejudgment.json';r=json.loads(p.read_text());r['subsequent_adoption']=public;p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    records=list(map(json.loads,(result/'auxiliary-policy-adoption.jsonl').open()));assert len(records)==2774
    fields=['source_sent_id','sent_id','split','token_id','form','head','head_form','semantic_name','previous_deprel','proposed_deprel','user_adopted','applied','reason','text']
    with (work/'applied.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for e in records:w.writerow({k:e[k] for k in fields})
    print(json.dumps({'applied_edges':2774,'dictionary_examples_linked':2774,'remaining':json.loads((result/'summary.json').read_text())['counts']['context_review']+json.loads((result/'summary.json').read_text())['counts']['policy_review'],'documentation_updated':True},ensure_ascii=False))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--result',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--site',type=Path,default=ROOT)
    a=p.parse_args();build(a.result,a.work,a.site)
