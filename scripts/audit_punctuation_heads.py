#!/usr/bin/env python3
"""Read-only full punctuation scope audit against original and harmonised Penn trees."""
import argparse,collections,json
from pathlib import Path
from corpus_io import blocks
from revise_penn_dependency_heads import (Dictionary,align_pb,raw_tree,tree_from_rows,
    lexical_inventory,PHRASES,category,depth,interval,unique_span_head,nonquoting_apostrophes)

PAIRS={'(':')','[':']','{':'}','“':'”','‘':'’','「':'」','『':'』','〈':'〉','《':'》','"':'"',"'":"'",'`':"'",'``':"''",'-LRB-':'-RRB-'}


def local_scope(i,w,analysis,heads):
    v=w[2].get(i)
    while v and (category(v) not in PHRASES or not any(analysis[j]['upos'] not in {'PUNCT','SYM'} for j in v.ids)):v=v.parent
    if not v:return None
    content=[j for j in v.ids if analysis[j]['upos'] not in {'PUNCT','SYM'}]
    return {'domain':v.label,'span':interval(v),'content_head':unique_span_head(content,heads,analysis)}


def main(result):
    s=json.loads((result/'summary.json').read_text());paths=s['input_sources']
    harm={h['source_sent_id']:r for split in ['train','dev','test'] for h,r in blocks(Path(paths['harmonised'])/(split+'.conll9'))}
    pb={h['source_sent_id']:r for p in (Path(paths['propbank'])/'annotations/penn').glob('*.utf8') for h,r in blocks(p)}
    decisions={(e['source_sent_id'],e['token_id']):e for e in map(json.loads,(result/'punctuation-scope-decisions.jsonl').open())}
    enum_path=result/'enumeration-comma-revision.jsonl'
    enumerations={(e['source_sent_id'],e['token_id']):e for e in map(json.loads,enum_path.open())} if enum_path.exists() else {}
    dictionary=Dictionary(Path(paths['dictionary']));counts=collections.Counter();records=[];conflicts=[]
    for p in sorted((result/'data').glob('*.conllu')):
        for h,rows in blocks(p):
            sid=h['source_sent_id'];counts['sentences']+=1
            analysis={int(r[0]):{'lemma':r[2],'xpos':r[4],'upos':r[3]} for r in rows}
            if sid in harm:analysis={int(r[0]):{'lemma':r[2],'xpos':r[3],'upos':r[4]} for r in harm[sid]}
            mp,miss,_=align_pb(pb[sid],rows);assert not miss
            ws={'original_penn':raw_tree(pb[sid],mp,len(rows))}
            if sid in harm:ws['harmonised']=tree_from_rows(harm[sid])
            _,_,lookups=lexical_inventory(analysis,ws,dictionary)
            heads={int(r[0]):int(r[10]) for r in rows};stack=[];paired={};nonquotes=nonquoting_apostrophes(rows)
            for r in rows:
                i=int(r[0]);f=r[1]
                if i in nonquotes:continue
                if stack and f==stack[-1][1]:
                    left,_=stack.pop();paired[left]=paired[i]=(left,i);counts['paired_spans']+=1
                elif f in PAIRS:stack.append((i,PAIRS[f]))
            assert not stack,(sid,'unmatched_mark')
            for r in rows:
                i=int(r[0]);a=analysis[i]
                if r[3] not in {'PUNCT','SYM'} and a['upos'] not in {'PUNCT','SYM'}:continue
                counts['punctuation_tokens']+=1;head=heads[i]
                scopes={key:local_scope(i,w,analysis,heads) for key,w in ws.items()}
                record={'source_sent_id':sid,'sent_id':h['sent_id'],'split':h['split'],'token_id':i,'form':r[1],
                        'original_head':int(r[6]),'head':head,'constituency':scopes,'status':'scope_checked'}
                item=decisions.get((sid,i));kind='symbol_or_local_mark'
                if i in paired:
                    left,right=paired[i];inside=[j for j in range(left+1,right) if analysis[j]['upos'] not in {'PUNCT','SYM'}]
                    kind='parenthesis' if rows[left-1][1] in {'(','[','{','-LRB-'} else 'quotation'
                    record['pair']=[left,right];record['inside_tokens']=inside
                    same=heads[left]==heads[right] and head in inside
                    pairscopes={key:next(({'domain':v.label,'span':interval(v)} for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v))) if left in v.ids and right in v.ids and head in v.ids and category(v) in PHRASES),None) for key,w in ws.items()}
                    record['paired_constituency']=pairscopes
                    if not same or not all(pairscopes.values()):record['status']='scope_conflict'
                elif i in nonquotes:
                    kind='year_abbreviation'
                    if head!=i+1:record['status']='scope_conflict'
                else:
                    if r[1]==',':kind='comma'
                    elif r[1]=='.':
                        kind='terminal_period' if set(a['xpos'].split('+'))&{'SF','SFN'} else 'internal_dot_or_separator'
                    elif r[1]==':':kind='colon'
                    elif r[1]=='-':kind='hyphen_or_range'
                    inside=all(scope and scope['span'][0]<=head<=scope['span'][1] for scope in scopes.values())
                    if not inside and not item:record['status']='scope_conflict'
                enumeration=enumerations.get((sid,i))
                if enumeration:
                    assert head==enumeration['revised_head']
                    record['status']='scope_checked';record['enumeration_comma_revision']=enumeration;record['dictionary']=enumeration['dictionary'];counts['enumeration_commas_verified']+=1
                elif item:
                    record['source_review']={'decision':item['decision'],'kind':item['kind'],'reason':item['reason'],'constituency':item['constituency']}
                    assert head==item['revised_head']
                    record['dictionary']=item['dictionary']
                else:
                    record['dictionary']=[{'predicate_token':v,'lemma':e['lemma'],'status':e['status'],'candidate_frame_ids':[f['frame_id'] for f in e['frames']]} for v in {head,heads.get(head,0)} if v in lookups for e in lookups[v]]
                record['kind']=kind;counts['kind_'+kind]+=1
                if record['status']=='scope_conflict':conflicts.append(record)
                records.append(record)
    with (result/'punctuation-audit.jsonl').open('w') as f:
        for e in records:f.write(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n')
    counts['scope_conflicts']=len(conflicts)
    report={'passed':not conflicts,'counts':dict(counts),'reviewed_tokens':len(decisions),'punctuation_decisions_satisfied_upstream':sum(bool(e.get('satisfied_upstream')) for e in decisions.values()),
            'repair_types':dict(collections.Counter(e['kind'] for e in decisions.values() if e['decision']=='repair')),
            'retained_types':dict(collections.Counter(e['kind'] for e in decisions.values() if e['decision']=='retain')),
            'interpretation':'Full token coverage and source/harmonised punctuation-scope checks, not independent linguistic gold accuracy. Original HEAD and DEPREL remain unchanged.'}
    (result/'punctuation-audit-summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if conflicts:
        print(json.dumps(conflicts[:4],ensure_ascii=False,indent=2));raise SystemExit(1)
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path,required=True);a=p.parse_args();main(a.result)
