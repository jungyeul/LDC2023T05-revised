#!/usr/bin/env python3
"""Read-only comparison of Penn surface rows and no-space lexical boundaries."""
import argparse,collections,csv,json,re
from pathlib import Path
from corpus_io import blocks


def audit(harmonised,dependencies,out):
    if out.resolve()==harmonised.resolve() or out.resolve()==dependencies.resolve():
        raise ValueError('Keep audit output separate from corpus input.')
    out.mkdir(parents=True,exist_ok=True)
    hs={};ds={};counts=collections.Counter();differences=[];groups=[]
    splits=collections.defaultdict(collections.Counter)
    pairs=collections.Counter();seen={};origins=collections.Counter()
    for split in ('train','dev','test'):
        for m,rs in blocks(harmonised/(split+'.conll9')):
            sid=m['source_sent_id'];assert sid not in hs;hs[sid]=(m,rs)
            assert m['split']==split and all(len(r)==9 for r in rs)
    for p in sorted(dependencies.glob('*.conllu')):
        for m,rs in blocks(p):
            sid=m['source_sent_id'];assert sid not in ds;ds[sid]=(m,rs)
            if sid not in hs:
                assert m['dataset_group']=='additional';counts['additional_sentences']+=1
                counts['additional_tokens']+=len(rs);continue
            hm,hr=hs[sid];counts['compared_sentences']+=1;counts['compared_tokens']+=len(hr)
            if [r[0:2] for r in rs]!=[r[0:2] for r in hr]:differences.append({'source_sent_id':sid,'issue':'ID_FORM_sequence'})
            if any(m[k]!=hm[k] for k in ('sent_id','split','text','token_spans')):
                differences.append({'source_sent_id':sid,'issue':'header_id_split_text_spans'})
    assert set(hs)<=set(ds)
    for sid,(m,rs) in hs.items():
        text=m['text'];spans=json.loads(m['token_spans']);assert len(spans)==len(rs)
        for idx,(r,(a,b)) in enumerate(zip(rs,spans)):
            assert int(r[0])==idx+1 and text[a:b]==r[1]
            if idx:
                assert a>=spans[idx-1][1]
                assert not text[spans[idx-1][1]:a].strip()
        assert not text[:spans[0][0]].strip() and not text[spans[-1][1]:].strip()
        edges=[]
        for idx in range(1,len(rs)):
            if spans[idx-1][1]!=spans[idx][0]:continue
            if rs[idx-1][4] in {'PUNCT','SYM'} or rs[idx][4] in {'PUNCT','SYM'}:continue
            edges.append(idx);pairs[rs[idx-1][4],rs[idx][4]]+=1
        if not edges:continue
        origins[json.loads(m['text_origin'])['status']]+=1
        splits[m['split']]['affected_sentences']+=1
        clusters=[]
        for idx in edges:
            if clusters and clusters[-1][-1]==idx:clusters[-1].append(idx+1)
            else:clusters.append([idx,idx+1])
        for ids in clusters:
            dep_rows=ds[sid][1];span=[spans[ids[0]-1][0],spans[ids[-1]-1][1]]
            heads={int(r[0]):int(r[10]) for r in dep_rows}
            g={'source_sent_id':sid,'sent_id':m['sent_id'],'split':m['split'],
               'token_ids':ids,'forms':[rs[i-1][1] for i in ids],
               'upos':[rs[i-1][4] for i in ids],
               'surface':text[span[0]:span[1]],'character_span':span,
               'text':text,'source_text':m.get('source_text',text),
               'text_origin':json.loads(m['text_origin']),
               'external_governed_members':[i for i in ids if heads[i] not in ids],
               'dependency_members':[{'id':i,'form':dep_rows[i-1][1],
                   'current_head':heads[i],'proposed_deprel':dep_rows[i-1][11] if len(dep_rows[i-1])>11 else None} for i in ids]}
            assert g['surface']==''.join(g['forms'])
            key=len(groups)
            for i in ids:assert (sid,i) not in seen;seen[sid,i]=key
            groups.append(g)
            splits[m['split']]['surface_groups']+=1
            splits[m['split']]['internal_token_boundaries']+=len(ids)-1
    internal=collections.Counter()
    for sid,(m,rs) in ds.items():
        for r in rs:
            i=int(r[0]);h=int(r[10]);key=seen.get((sid,i))
            if key is not None and seen.get((sid,h))==key:
                internal['total']+=1
                internal['unresolved' if len(r)>11 and r[11]=='_' else 'labelled']+=1
    aux=collections.Counter()
    audit_path=dependencies.parent/'reassessment.jsonl'
    if audit_path.exists():
        for line in audit_path.open():
            e=json.loads(line)
            if e['initial_rule']!='auxiliary_functional_head':continue
            key=seen.get((e['source_sent_id'],e['token_id']))
            same=key is not None and seen.get((e['source_sent_id'],e['head']))==key
            aux[('resolved' if e['resolution_rule'] else 'unresolved')+('_same_surface_group' if same else '_different_surface_groups')]+=1
    lengths=collections.Counter(len(g['token_ids']) for g in groups)
    multiexternal=[g for g in groups if len(g['external_governed_members'])!=1]
    examples={}
    for pair,n in pairs.most_common():
        xs=[g for g in groups if any(tuple(g['upos'][i:i+2])==pair for i in range(len(g['upos'])-1))]
        examples['+'.join(pair)]={'boundaries':n,'examples':sorted(xs,key=lambda g:(len(g['text']),g['source_sent_id']))[:2]}
    report={'scope':'Penn harmonised records; comparison only; no data or HEAD modifications',
        'counts':dict(counts),'dependency_vs_harmonised':{'mismatches':len(differences),'details':differences},
        'surface_boundary_audit':{'affected_sentences':sum(v['affected_sentences'] for v in splits.values()),
        'surface_groups':len(groups),'internal_token_boundaries':sum(pairs.values()),
        'group_size_distribution':dict(lengths),'by_split':dict(splits),'text_origin':dict(origins),
        'excluded_boundary_types':['PUNCT','SYM'],
        'internal_dependency_edges':dict(internal),'auxiliary_reassessment_impact':dict(aux),
        'groups_with_multiple_external_attachments':multiexternal,'by_upos_pair':examples},
        'cause':{'export_source':'ksynt-harmonisation/export_native_9col.py',
        'text_cleanup':'Penn ~ attachment control removes the preceding whitespace',
        'fixed_FORM_policy':'The export preserves the previous FORM rows and bracket fields; it does not merge joined lexical rows.',
        'previous_validation_scope':'Row/offset/tree preservation and inter-dataset agreement; no maximal surface-eojeol boundary test.'},
        'interpretation':'A no-space lexical sequence is a candidate surface-unit mismatch, not a normative spelling judgment. Punctuation/symbol separation is excluded. No automatic head, POS or tree collapse was applied.'}
    (out/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    with (out/'groups.jsonl').open('w') as f:
        for g in groups:f.write(json.dumps(g,ensure_ascii=False,separators=(',',':'))+'\n')
    with (out/'groups.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['source_sent_id','split','surface','token_ids','forms','UPOS','text'])
        for g in groups:w.writerow([g['source_sent_id'],g['split'],g['surface'],','.join(map(str,g['token_ids'])),' | '.join(g['forms']),' | '.join(g['upos']),g['text']])
    md=['# Penn 표면 어절 경계 대조','',
        f'의존구조와 통합 Penn의 {counts["compared_sentences"]:,}문장·{counts["compared_tokens"]:,}토큰을 대조했습니다. ID·FORM 순서와 문장 ID·split·text·token_spans의 차이는 {len(differences):,}건입니다. 추가 보존 {counts["additional_sentences"]}문장은 통합 자료가 없으므로 이 어절 경계 대조에서 제외했습니다.','',
        f'통합 자료에는 {report["surface_boundary_audit"]["affected_sentences"]:,}문장에서 {len(groups):,}개의 공백 없는 비문장부호·비기호 표현이 여러 행으로 나뉘어 있습니다. 내부 경계는 {sum(pairs.values()):,}개이며 3행 표현 하나가 두 경계를 갖습니다. 모든 행의 FORM은 실제 text 문자 범위와 일치합니다. 표준 맞춤법의 적정성을 판정한 수치는 아닙니다.','',
        '| 분할 | 해당 문장 | 표면 표현 | 내부 경계 |','| --- | ---: | ---: | ---: |']
    for split in ('train','dev','test'):
        c=splits[split];md.append(f'| {split} | {c["affected_sentences"]:,} | {c["surface_groups"]:,} | {c["internal_token_boundaries"]:,} |')
    md+=['','## 대표 예문','','| 표면 표현 | 현재 토큰 | 문장 ID |','| --- | --- | --- |']
    chosen=[]
    for pair,d in examples.items():
        g=d['examples'][0]
        if g['source_sent_id'] not in {x['source_sent_id'] for x in chosen}:chosen.append(g)
    for g in chosen:md.append('| '+g['surface']+' | '+' / '.join(g['forms'])+' | `'+g['source_sent_id']+'` |')
    md+=['','## 기존 판정에 미치는 영향','',
        f'현재 미확정 보조용언 2,968건 가운데 {aux.get("unresolved_same_surface_group",0)}건은 위 표면 표현 내부 연결입니다. 나머지 {aux.get("unresolved_different_surface_groups",0):,}건은 서로 다른 표면 표현 사이의 연결입니다. 따라서 보조용언 표기 원칙 문제와 어절 내 토큰 분리 문제를 구별해야 합니다.','',
        '## 원인과 검증 범위','',
        '원본의 `맡아 ~왔다`에서 ~는 앞 공백을 제거하는 붙임 표지로 처리되었습니다. 그러나 형식 내보내기는 기존 FORM 행과 구구조 필드를 보존하므로 text는 맡아왔다가 되고 행은 맡아 / 왔다로 남았습니다. 이전 검증은 두 자료의 행 일치·문자 범위·괄호 보존을 검사했으며, 한 표면 어절의 내용어가 여러 행으로 나뉘지 않았는지는 검사하지 않았습니다.','',
        '현재 자료·HEAD·DEPREL·구구조·사전·PropBank는 이 감사에서 변경하지 않았습니다. 병합 시 형태소/XPOS, UPOS, 구구조 투영과 원래/현재 HEAD의 재인덱싱을 함께 처리해야 합니다.','',
        f'{len(multiexternal)}개 표현은 둘 이상의 구성 토큰이 외부 HEAD를 갖습니다. 원본과 구구조를 보지 않고 일괄 병합해 한 HEAD를 선택할 수 없습니다. 나머지 표현도 단일 외부 연결이라는 사실만으로 구구조·UPOS 변환이 자동 확정되지는 않습니다.','',
        '[전체 표현 목록](groups.csv) · [집계와 예문 근거](summary.json)','']
    (out/'README.md').write_text('\n'.join(md))
    print(json.dumps({'comparison':report['dependency_vs_harmonised'], 'counts':dict(counts), 'boundary_groups':len(groups),'affected_sentences':report['surface_boundary_audit']['affected_sentences'],'internal_boundaries':sum(pairs.values()),'auxiliary_impact':dict(aux),'data_modified':False},ensure_ascii=False,indent=2))
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('harmonised','dependencies','out'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();audit(a.harmonised,a.dependencies,a.out)
