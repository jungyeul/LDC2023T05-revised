#!/usr/bin/env python3
"""Audit coordination commas and apply the following-conjunct-head convention."""
import argparse,collections,hashlib,json
from pathlib import Path
from corpus_io import blocks
from revise_penn_dependency_heads import (Dictionary,align_pb,raw_tree,tree_from_rows,category,depth,interval,unique_span_head,lexical_inventory)


def boundary(a,b,comma,witness,analysis,heads):
    common=[v for v in witness[1] if a in v.ids and b in v.ids]
    if not common:return None
    parent=min(common,key=lambda v:(len(v.ids),-depth(v)))
    left=next((c for c in parent.children if a in c.ids),None)
    right=next((c for c in parent.children if b in c.ids),None)
    if left is None or right is None or left is right:return None
    content=lambda node:[j for j in node.ids if analysis[j]['upos'] not in {'PUNCT','SYM'}]
    li,ri=content(left),content(right)
    comma_branch=next((c for c in parent.children if comma in c.ids),None)
    if comma_branch is None:return None
    if comma_branch is not left and comma_branch is not right and content(comma_branch):return None
    if not li or not ri or not max(li)<comma<min(ri):return None
    head=b;seen=set()
    while heads[head] in right.ids:
        assert head not in seen;seen.add(head);head=heads[head]
    if analysis[head]['upos'] in {'PUNCT','SYM'}:return None
    return {'parent':parent.label,'parent_span':interval(parent),'left_branch':left.label,'left_span':interval(left),'right_branch':right.label,'right_span':interval(right),'following_head':head,'unique_following_head':unique_span_head(ri,heads,analysis),'member_anchors':[a,b]}


def plan(result,work):
    if (result/'enumeration-comma-revision-summary.json').exists():
        print(json.dumps(json.loads((work/'plan-summary.json').read_text()),ensure_ascii=False,indent=2));return
    summary=json.loads((result/'summary.json').read_text());paths=summary['input_sources']
    harm={h['source_sent_id']:r for split in ['train','dev','test'] for h,r in blocks(Path(paths['harmonised'])/(split+'.conll9'))}
    pb={h['source_sent_id']:r for p in (Path(paths['propbank'])/'annotations/penn').glob('*.utf8') for h,r in blocks(p)}
    evidence={e['source_sent_id']:e for e in map(json.loads,(result/'sentence-evidence.jsonl').open())}
    dictionary=Dictionary(Path(paths['dictionary']));all_commas=[];target=[];ambiguous=[]
    reviews=json.loads((Path(__file__).resolve().parents[1]/'resources/enumeration-comma-source-reviews.json').read_text())['records']
    reviewed={(x['source_sent_id'],x['token_id']):x for x in reviews};used=set()
    for path in sorted((result/'data').glob('*.conllu')):
        for h,rows in blocks(path):
            commas=[int(r[0]) for r in rows if r[1] in {',','，','、'}]
            if not commas:continue
            sid=h['source_sent_id'];ev=evidence[sid];analysis={int(r[0]):{'lemma':r[2],'xpos':r[4],'upos':r[3]} for r in rows};heads={int(r[0]):int(r[10]) for r in rows}
            if sid in harm:analysis={int(r[0]):{'lemma':r[2],'xpos':r[3],'upos':r[4]} for r in harm[sid]}
            mapping,missing,_=align_pb(pb[sid],rows);assert not missing
            witnesses={'original_penn':raw_tree(pb[sid],mapping,len(rows))}
            if sid in harm:witnesses['harmonised']=tree_from_rows(harm[sid])
            _,_,lookups=lexical_inventory(analysis,witnesses,dictionary)
            for i in commas:
                choices=[]
                for g in ev['conjunction_groups']:
                    for a,b in zip(g,g[1:]):
                        if not a<i<b:continue
                        support={name:boundary(a,b,i,w,analysis,heads) for name,w in witnesses.items()}
                        if all(support.values()):
                            proposed={x['following_head'] for x in support.values()}
                            if len(proposed)==1:choices.append({'group':g,'following_head':proposed.pop(),'constituency':support})
                entry={'source_sent_id':sid,'sent_id':h['sent_id'],'split':h['split'],'token_id':i,'form':rows[i-1][1],'original_head':int(rows[i-1][6]),'previous_head':heads[i],'text':h['text'],'conjunction_groups':ev['conjunction_groups']}
                if choices:
                    destinations={x['following_head'] for x in choices}
                    if len(destinations)==1:
                        best=min(choices,key=lambda x:x['constituency']['original_penn']['parent_span'][1]-x['constituency']['original_penn']['parent_span'][0]);head=next(iter(destinations))
                        entry.update(status='enumeration',revised_head=head,following_head_form=rows[head-1][1],evidence=best,changed=head!=heads[i],dictionary=[{'predicate_token':v,'lookups':[{'lemma':x['lemma'],'status':x['status'],'entry_ids':[e['entry_id'] for e in x.get('entries',[])],'candidate_frame_ids':[f['frame_id'] for f in x.get('frames',[])]} for x in lookups[v]]} for v in {head,heads.get(head,0)} if v in lookups])
                        target.append(entry)
                    else:entry.update(status='competing_coordination_scopes',choices=choices);ambiguous.append(entry)
                else:
                    # Retain a diagnostic source view for separators not licensed
                    # by the previously validated coordination inventory.
                    local={}
                    for name,w in witnesses.items():
                        leaf=w[2][i];node=leaf.parent
                        while node and (len([j for j in node.ids if analysis[j]['upos'] not in {'PUNCT','SYM'}])<2 or category(node) not in {'NP','VP','S','ADJP','ADVP','PP','PRN'}):node=node.parent
                        local[name]={'label':node.label,'span':interval(node),'children':[{'label':c.label,'span':interval(c)} for c in node.children]} if node else None
                    entry.update(status='other_comma_scope',local=local)
                review=reviewed.get((sid,i))
                if review:
                    assert heads[i]==review['expected_previous_head'],('stale_comma_review',sid,i)
                    used.add((sid,i))
                    if review['decision']=='enumeration':
                        assert entry['status']=='other_comma_scope'
                        head=review['revised_head'];assert head>i and analysis[head]['upos'] not in {'PUNCT','SYM'}
                        entry.update(status='enumeration',revised_head=head,following_head_form=rows[head-1][1],source_review=review['source_review'],changed=head!=heads[i])
                        target.append(entry)
                    else:
                        assert entry['status']=='other_comma_scope';entry['source_review']=review
                if entry['status']=='enumeration':
                    trace=[];j=entry['revised_head'];seen=set()
                    while j and j not in seen:
                        seen.add(j)
                        if j in lookups:trace.append({'predicate_token':j,'lookups':[{'lemma':x['lemma'],'status':x['status'],'entry_ids':[e['entry_id'] for e in x.get('entries',[])],'candidate_frame_ids':[f['frame_id'] for f in x.get('frames',[])]} for x in lookups[j]]})
                        j=heads[j]
                    entry['dictionary']=trace
                    entry['reason']='UD의 접속 구분 문장부호 원칙에 따라 쉼표를 뒤 접속항의 현재 핵에 연결한다. 마지막 접속항 대표 핵과 모든 내용어 간선은 보존한다.'
                    entry['tag_preserved']=rows[i-1][3]
                all_commas.append(entry)
    assert used==set(reviewed)
    assert len(ambiguous)==0
    work.mkdir(parents=True,exist_ok=True)
    for name,xs in [('comma-audit.jsonl',all_commas),('enumeration-plan.jsonl',target),('ambiguous.jsonl',ambiguous)]:
        with (work/name).open('w') as f:
            for x in xs:f.write(json.dumps(x,ensure_ascii=False)+'\n')
    report={'all_commas':len(all_commas),'enumeration':len(target),'HEAD_changes':sum(x['changed'] for x in target),'already_following_head':sum(not x['changed'] for x in target),'competing_scopes':len(ambiguous),'other_comma_scope':sum(x['status']=='other_comma_scope' for x in all_commas)}
    (work/'plan-summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    a=p.parse_args();plan(a.result,a.work)
