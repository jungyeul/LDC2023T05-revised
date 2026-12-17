#!/usr/bin/env python3
"""Verify every detached quotative candidate and export one actual example per form."""
import argparse,collections,json
from pathlib import Path
from corpus_io import blocks
from revise_penn_dependency_heads import paired_quotations,QUOTATIVE_FORMS

ORDER=['고','라고','이라고','이라고만','이었다고','이라','며','면서','면서도','라며','이라며','라면서','이라면서','는','라는','이라는','이란','란','였다는']


def main(result):
    sentences={h['source_sent_id']:(h,r) for p in (result/'data').glob('*.conllu') for h,r in blocks(p)}
    candidates=list(map(json.loads,(result/'quotative-candidates.jsonl').open()))
    by={(e['source_sent_id'],e['marker']):e for e in candidates};assert len(by)==len(candidates)
    observed=set()
    for sid,(h,r) in sentences.items():
        for left,right in paired_quotations(r):
            i=right+1
            if i<=len(r) and r[i-1][1] in QUOTATIVE_FORMS:observed.add((sid,i))
    assert observed==set(by),'missing_or_duplicate_quotative_candidate'
    evidence={e['source_sent_id']:e for e in map(json.loads,(result/'sentence-evidence.jsonl').open())}
    accepted={};counts=collections.Counter();kinds=collections.Counter();samples=collections.defaultdict(list)
    for sid,e in evidence.items():
        h,r=sentences[sid]
        for q in e['quotation_scopes']:
            for m in q['markers']:
                i=m['token_id'];p=q['final_predicate'];g=m['external_governor'];left,right=q['pair']
                assert int(r[i-1][10])==g and int(r[p-1][10])==i,(sid,'wrong_quotative_direction',i)
                assert int(r[left-1][10])==int(r[right-1][10])==p
                assert m['external_selection'].get('original_penn') and (e['dataset_group']!='harmonised' or m['external_selection'].get('harmonised'))
                c=by[(sid,i)];assert c['status']=='accepted'
                accepted[(sid,i)]=True;counts[m['form']]+=1;kinds[q['predicate_kind']]+=1
                record={'source_sent_id':sid,'sent_id':h['sent_id'],'split':h['split'],'text':h['text'],'marker':m['form'],
                    'external':{'id':g,'form':r[g-1][1],'upos':r[g-1][3]},
                    'marker_token':{'id':i,'form':r[i-1][1],'head':int(r[i-1][10])},
                    'internal':{'id':p,'form':r[p-1][1],'head':int(r[p-1][10]),'upos':r[p-1][3]},
                    'predicate_kind':q['predicate_kind'],'quotation_pair':[left,right],
                    'constituency':m['external_selection'],'dictionary':m['dictionary'],
                    'native_tag_discrepancy_source_clause':c.get('native_tag_discrepancy_source_clause',False),'source_review':m.get('source_review')}
                samples[m['form']].append((len(r),right-left,record))
    assert set(accepted)=={key for key,e in by.items() if e['status']=='accepted'}
    assert all(e['status']=='accepted' or (e['status']=='topic_particle_preserved' and e['marker_tags']=='PAU') for e in candidates),'unreviewed_non_topic_quotative_candidate'
    assert set(counts)<=set(ORDER)
    examples=[]
    for form in ORDER:
        if form not in samples:continue
        options=sorted(samples[form],key=lambda t:(t[0],t[1],t[2]['source_sent_id']))
        preferred={'라고':'307000.fid.utf8-s00013','고':'302002.fid.utf8-s00014','이라는':'317013.fid.utf8-s00007','이라고':'317006.fid.utf8-s00029','라는':'303006.fid.utf8-s00030'}.get(form)
        chosen=next((x for x in options if x[2]['source_sent_id']==preferred),options[0])
        examples.append(chosen[2])
    reviewed=[entry[2] for values in samples.values() for entry in values if entry[2].get('source_review') and entry[2]['source_review']['decision']=='content_quotation_under_nominal_projection']
    reviewed_complements=[entry[2] for values in samples.values() for entry in values if entry[2].get('source_review') and entry[2]['source_review']['decision']=='nominal_label_or_evaluation_complement']
    expected_reviews=json.loads((Path(__file__).resolve().parents[1]/'resources/nominal-content-quotations.json').read_text())
    assert {(e['source_sent_id'],e['marker_token']['id']) for e in reviewed}=={(e['source_sent_id'],e['marker']) for e in expected_reviews}
    complement_reviews=json.loads((Path(__file__).resolve().parents[1]/'resources/nominal-complement-quotations.json').read_text())
    assert {(e['source_sent_id'],e['marker_token']['id']) for e in reviewed_complements}=={(e['source_sent_id'],e['marker']) for e in complement_reviews}
    reviewed_names=[entry[2] for values in samples.values() for entry in values if entry[2].get('source_review') and entry[2]['source_review']['decision']=='name_title_or_quoted_expression']
    name_reviews=json.loads((Path(__file__).resolve().parents[1]/'resources/name-title-quotations.json').read_text())
    assert {(e['source_sent_id'],e['marker_token']['id']) for e in reviewed_names}=={(e['source_sent_id'],e['marker']) for e in name_reviews}
    report={'reviewed_name_title_count':len(reviewed_names),'reviewed_name_examples':reviewed_names,'reviewed_nominal_complement_count':len(reviewed_complements),'reviewed_complement_examples':reviewed_complements,'reviewed_nominal_content_count':len(reviewed),'reviewed_content_examples':reviewed,'passed':True,'candidate_count':len(candidates),'verified_chains':len(accepted),'by_marker':{k:counts[k] for k in ORDER if counts[k]},
        'by_predication':dict(kinds),'preserved_by_status':dict(collections.Counter(e['status'] for e in candidates if e['status']!='accepted')),
        'native_tag_discrepancies_preserved':sum(e.get('native_tag_discrepancy_source_clause',False) for e in candidates),
        'direction':'external head -> detached quotative -> internal predicate, nominal-complement or quoted-name head; paired quotation marks attach to the internal predicate',
        'examples':examples,'interpretation':'All observed detached-marker candidates checked against actual HEADs and original/harmonised source selection. Clause, nominal-complement and name/title constructions are distinguished from topic particles; no DEPREL or POS changes.'}
    (result/'quotative-marker-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in {'examples','reviewed_content_examples','reviewed_complement_examples','reviewed_name_examples'}},ensure_ascii=False,indent=2))
    for x in examples:
        print(x['marker'],x['source_sent_id'], ' -> '.join(f'{x[k]["form"]}_{x[k]["id"]}' for k in ['external','marker_token','internal']),x['text'])
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path,required=True);a=p.parse_args();main(a.result)
