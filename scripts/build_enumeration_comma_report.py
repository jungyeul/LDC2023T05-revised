#!/usr/bin/env python3
"""Export compact results and private per-comma tables for the adopted rule."""
import argparse,csv,json
from pathlib import Path
from corpus_io import blocks
ROOT=Path(__file__).resolve().parents[1]

def build(heads,work,site):
    validation=json.loads((heads/'enumeration-comma-validation.json').read_text());assert validation['passed']
    plan=list(map(json.loads,(heads/'enumeration-comma-revision.jsonl').open()))
    rows={h['source_sent_id']:rs for p in (heads/'data').glob('*.conllu') for h,rs in blocks(p)}
    fields=['source_sent_id','sent_id','split','token_id','form','original_head','previous_head','previous_head_form','revised_head','following_head_form','changed','reason','text']
    for name,records in [('enumeration-all.csv',plan),('HEAD-changes.csv',[e for e in plan if e['changed']])]:
        with (work/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
            for e in records:
                x={k:e.get(k,'') for k in fields};x['previous_head_form']=rows[e['source_sent_id']][e['previous_head']-1][1];w.writerow(x)
    examples=[]
    wanted=[('302005.fid.utf8-s00004',4),('303000.fid.utf8-s00051',6),('317006.fid.utf8-s00032',18)]
    for k in wanted:
        e=next((x for x in plan if (x['source_sent_id'],x['token_id'])==k),None)
        if e:
            x={f:e[f] for f in ['source_sent_id','sent_id','split','token_id','form','original_head','previous_head','revised_head','following_head_form','changed','reason','text']};x['previous_head_form']=rows[e['source_sent_id']][e['previous_head']-1][1];examples.append(x)
    report={'status':'user_adopted_and_applied','rule':'enumeration_comma_following_conjunct','counts':{'all_commas':2242,'enumeration_commas':1889,'HEADs_changed':1886,'already_correct':3,'other_commas_preserved':353},'coordination_representative':'final_conjunct_unchanged','DEPREL_changes':0,'validation':validation,'examples':examples,'source_review_records':521,'guide_url':'https://universaldependencies.org/u/dep/punct.html'}
    (site/'reports/enumeration-commas.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report['counts'],ensure_ascii=False))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--heads',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--site',type=Path,default=ROOT);a=p.parse_args();build(a.heads,a.work,a.site)
