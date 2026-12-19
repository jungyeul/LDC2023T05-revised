#!/usr/bin/env python3
"""Independent preservation, tree and evidence checks for the 11-column export."""
import argparse,collections,hashlib,json,re,sqlite3
from pathlib import Path


def records(path):
    meta={};rows=[]
    for line in path.read_text().splitlines()+['']:
        if line.startswith('# ') and ' = ' in line:
            k,v=line[2:].split(' = ',1);meta[k]=v
        elif line and not line.startswith('#'):rows.append(line.split('\t'))
        elif rows:
            yield meta,rows;meta={};rows=[]


def check_tree(rows):
    heads={int(r[0]):int(r[10]) for r in rows};n=len(rows)
    assert list(heads)==list(range(1,n+1)),'nonconsecutive_or_duplicate_tokens'
    assert sum(h==0 for h in heads.values())==1,'root_count'
    for i,h in heads.items():
        assert 0<=h<=n and i!=h,('head_range_or_self',i,h)
        seen=set();j=i
        while j:
            assert j not in seen,('cycle',i,j)
            seen.add(j);j=heads[j]
    return heads


def raw_intervals(text):
    text=re.sub(r'(?<!\S)\(/([A-Z]+)',r'-LRB-/\1',text)
    text=re.sub(r'(?<!\S)\)/([A-Z]+)',r'-RRB-/\1',text)
    tokens=re.findall(r'\(|\)|[^\s()]+',text);at=0;count=0;spans=[]
    def walk(depth):
        nonlocal at,count
        assert tokens[at]=='(';at+=1;label=tokens[at];at+=1;start=count
        while tokens[at]!=')':
            if tokens[at]=='(':walk(depth+1)
            else:count+=1;at+=1
        at+=1;spans.append((start,count,label,depth))
    walk(0);assert at==len(tokens)
    return sorted(spans),count


def verify_raw_constituency(penn_trees,propbank,stats):
    for pbfile in sorted((propbank/'annotations/penn').glob('*.utf8')):
        rawfile=penn_trees/pbfile.name;assert rawfile.exists(),rawfile.name
        text=rawfile.read_text(encoding='utf-8-sig');headers=list(re.finditer(r'(?m)^;;[^\n]+',text));export=list(records(pbfile))
        assert len(headers)==len(export),(rawfile.name,'sentence_count')
        for num,(header,(h,rows)) in enumerate(zip(headers,export),1):
            body=text[header.end():headers[num].start() if num<len(headers) else len(text)].strip()
            body=re.split(r'(?m)^<\+',body,maxsplit=1)[0].strip()
            spans,n=raw_intervals(body);stack=[];actual=[]
            for i,r in enumerate(rows):
                for label in re.findall(r'\(([^\s()*]+)',r[6]):stack.append((i,label,len(stack)))
                for _ in re.findall(r'\)',r[6]):
                    lo,label,depth=stack.pop();actual.append((lo,i+1,label,depth))
            assert not stack and sorted(actual)==spans and len(rows)==n,(h['source_sent_id'],'raw_Penn_PARSE_disagreement')
            stats['raw_penn_constituency_sentences_verified']+=1
        stats['raw_penn_constituency_files_verified']+=1


def validate(source,harmonised,propbank,dictionary,output,penn_trees=None):
    if (output/'enumeration-comma-revision-summary.json').exists():
        from apply_enumeration_commas import validate as validate_comma_revision
        spec=json.loads((output/'summary.json').read_text())['enumeration_comma_revision']
        validate_comma_revision(output,output/spec['deprel_output_relative_to_heads'])
        result=json.loads((output/'validation.json').read_text());print(json.dumps(result,ensure_ascii=False,indent=2));return result
    stats=collections.Counter();public=set();index={};harm={};targets=set();source_fingerprints={}
    for split in ['train','dev','test']:
        for h,r in records(harmonised/(split+'.conll9')):
            assert h['source_sent_id'] not in harm
            harm[h['source_sent_id']]=(h,r,split)
    sourcefiles=sorted(source.glob('*.conllu'))
    assert {p.name for p in sourcefiles}=={p.name for p in (output/'data').glob('*.conllu')}
    for path in sourcefiles:
        source_fingerprints[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        original=list(records(path));revised=list(records(output/'data'/path.name))
        assert len(original)==len(revised),(path.name,'sentence_count')
        stats['files']+=1
        for num,((oh,orr),(h,rr)) in enumerate(zip(original,revised),1):
            sid=path.stem+'.utf8-s'+f'{num:05d}'
            assert h['source_sent_id']==sid
            assert h['original_ud_sent_id']==oh['sent_id']
            assert h['sent_id'] not in public;public.add(h['sent_id'])
            assert len(orr)==len(rr)
            assert sid not in index;index[sid]=(h,rr)
            for a,b in zip(orr,rr):
                assert len(a)==10 and len(b)==11
                assert a[0]==b[0] and a[2:10]==b[2:10],(sid,b[0],'source_annotation_changed')
                if a[1]!=b[1]:stats['surface_alias_tokens']+=1
                if a[6]!=b[10]:stats['changed_heads']+=1
            try:check_tree([a+[a[6]] for a in orr])
            except AssertionError:stats['original_graph_error_sentences']+=1
            heads=check_tree(rr)
            assert 'original_penn' in json.loads(h['constituency_witnesses'])
            stats['original_constituency_sentences']+=1
            stats['sentences']+=1;stats['tokens']+=len(rr)
            if any(a[6]!=b[10] for a,b in zip(orr,rr)):stats['changed_sentences']+=1
            assert h['deprel_status']=='original_unchanged_not_revised_for_new_heads'
            assert all(r[4]!='-NONE-' for r in rr),'new_empty_node'
            if sid in harm:
                hh,hr,split=harm[sid]
                assert h['dataset_group']=='harmonised' and h['split']==split
                assert h['sent_id']==hh['sent_id']
                assert [r[1] for r in rr]==[r[1] for r in hr],(sid,'harmonised_token_yield')
                stats['harmonised']+=1;stats['harmonised_tokens']+=len(rr);stats['split_'+split]+=1
            else:
                assert h['dataset_group']=='additional' and h['split']=='_'
                assert [r[1] for r in rr]==[r[1] for r in orr]
                stats['additional']+=1;stats['additional_tokens']+=len(rr)
            nonquotes=set()
            for k in range(len(rr)-4):
                if rr[k][1]==rr[k+3][1]=="'" and rr[k+2][1]=='-' and re.fullmatch(r'\d{2}',rr[k+1][1]) and re.fullmatch(r'\d{2}',rr[k+4][1]):nonquotes.update([int(rr[k][0]),int(rr[k+3][0])])
            marks={'(':')','[':']','{':'}','“':'”','‘':'’','「':'」','『':'』','〈':'〉','《':'》','"':'"',"'":"'",'`':"'",'``':"''",'-LRB-':'-RRB-'};stack=[]
            for r in rr:
                i=int(r[0]);f=r[1]
                if i in nonquotes:continue
                if stack and f==stack[-1][1]:
                    left,_=stack.pop();stats['paired_marks']+=1
                    assert heads[left]==heads[i],(sid,'paired_mark_heads',left,i)
                elif f in marks:stack.append((i,marks[f]))
            targets.update(json.loads(h['propbank_annotations']))
    assert set(harm)<=set(index),'missing_harmonised_sentence'
    stats['missing_harmonised_sentences']=len(set(harm)-set(index))
    evidence={}
    for line in (output/'sentence-evidence.jsonl').open():
        e=json.loads(line);sid=e['source_sent_id'];evidence[sid]=e
        h,rows=index[sid];heads={int(r[0]):int(r[10]) for r in rows}
        for key,last in [('auxiliary_groups',True),('conjunction_groups',True),('flat_groups',False)]:
            for g in e[key]:
                rep=max(g) if last else min(g)
                if key=='auxiliary_groups':
                    assert heads[g[0]]==g[1],(sid,key,g)
                elif key=='conjunction_groups':
                    allowed=set(g)
                    for _ in range(len(e['auxiliary_groups'])):
                        for inner,aux in e['auxiliary_groups']:
                            if inner in allowed:allowed.add(aux)
                    # A licensed detached quotative is now an explicit node
                    # on a previously verified predicate/conjunct path.
                    for _ in range(len(e.get('quotation_scopes',[]))+1):
                        for q in e.get('quotation_scopes',[]):
                            for m in q['markers']:
                                if q['final_predicate'] in allowed and m['external_governor'] in allowed:allowed.add(m['token_id'])
                    for i in g:

                        j=i;seen=set()
                        while j!=rep:
                            assert j in allowed and j not in seen,(sid,key,g,j)
                            seen.add(j);j=heads[j]
                stats[key]+=1
        assert 'original_penn' in e['constituency_witnesses']
        if e['dataset_group']=='harmonised':assert 'harmonised' in e['constituency_witnesses'] and 'source_aligned' in e['constituency_witnesses']
        quotative_markers={m['token_id'] for q in e.get('quotation_scopes',[]) for m in q['markers']}
        quoted_predicates={q['final_predicate'] for q in e.get('quotation_scopes',[]) if q['markers']}
        native=harm[sid][1] if sid in harm else None
        def native_info(i):return (native[i-1][3],native[i-1][4]) if native else (rows[i-1][4],rows[i-1][3])
        for q in e.get('quotation_scopes',[]):
            left,right=q['pair'];pred=q['final_predicate']
            content=[i for i in range(left+1,right) if native_info(i)[1] not in {'PUNCT','SYM'}]
            kind=q.get('predicate_kind','verbal_finite')
            assert content and pred in content,(sid,'missing_quote_head')
            if kind=='nominal_name':
                roots=[i for i in content if int(rows[i-1][6]) not in content]
                assert roots==[pred],(sid,'name_quotation_original_head_not_preserved')
            else:assert pred==content[-1],(sid,'not_final_quote_predicate')
            if kind=='verbal_finite':assert any(t.startswith('EF') for t in native_info(pred)[0].split('+'))
            elif kind=='copular_nominal':
                assert q['markers']
                assert all('CO' in native_info(m['token_id'])[0].split('+') or rows[m['token_id']-1][1].startswith(('이라','라','이란','란')) for m in q['markers'])
            elif kind=='nominal_name':
                assert q['markers'] and all(m.get('source_review',{}).get('decision')=='name_title_or_quoted_expression' for m in q['markers'])
                assert native_info(pred)[1] not in {'PUNCT','SYM'}
            elif kind=='nominal_complement':
                assert q['markers'] and all(m.get('source_review',{}).get('decision')=='nominal_label_or_evaluation_complement' for m in q['markers'])
                assert native_info(pred)[1] in {'NOUN','PROPN','PRON','NUM'}
            else:assert kind=='source_supported_predication' and q['markers']
            stats['quotation_kind_'+kind]+=1
            assert heads[left]==heads[right]==pred,(sid,'clausal_quote_head')
            assert q['constituency'].get('original_penn') and (sid not in harm or q['constituency'].get('harmonised'))
            stats['clausal_quotation_pairs_verified']+=1
            for m in q['markers']:
                i=m['token_id'];governor=m['governor']
                assert i==right+1 and rows[i-1][1] in {'고','라고','이라고','며','면서','면서도','라며','라면서','이라며','이라면서','는','라는','이라는','이란','란','이라','이라고만','였다는','이었다고'}
                assert governor==m['external_governor'] and heads[i]==governor and heads[pred]==i,(sid,'quotative_head_chain')
                assert not left<=m['external_governor']<=right,(sid,'quote_external_selection_context')
                assert left<=m['source_marker_head']<=right or (int(rows[pred-1][6])==i and int(rows[i-1][6])==governor),(sid,'quote_marker_not_source_bound')
                assert m['constituency'].get('original_penn') and (sid not in harm or m['constituency'].get('harmonised'))
                stats['quotative_marker_heads_verified']+=1
        terminal_events={q['token_id']:q for q in e.get('terminal_punctuation_scopes',[])}
        assert len(terminal_events)==len(e.get('terminal_punctuation_scopes',[]))
        auxiliary_edges=dict(e['auxiliary_groups']);auxiliaries=set(auxiliary_edges.values())
        # Independently enumerate SFN + finite-AUX candidates from the original
        # token annotations and source HEADs, rather than only trusting a log.
        expected_terminal=set()
        for row in rows:
            i=int(row[0]);tags,pos=native_info(i)
            if pos!='PUNCT' or not set(tags.split('+'))&{'SFN','SF'}:continue
            pred=i-1
            while pred>0 and native_info(pred)[1] in {'PUNCT','SYM'}:pred-=1
            if pred not in auxiliaries or not any(t.startswith('EF') for t in native_info(pred)[0].split('+')):continue
            j=int(row[6]);seen=set()
            while j!=pred and j in auxiliary_edges and j not in seen:
                seen.add(j);j=auxiliary_edges[j]
            if j!=pred:continue
            expected_terminal.add(i)
            assert i in terminal_events and heads[i]==pred,(sid,'finite_aux_terminal_not_repaired',i,pred)
            q=terminal_events[i];chain=q['auxiliary_chain']
            assert q['final_predicate']==pred and chain[-1]==pred
            assert all(auxiliary_edges[a]==b for a,b in zip(chain,chain[1:]))
            assert q['constituency'].get('original_penn') and (sid not in harm or q['constituency'].get('harmonised'))
            for scope in q['constituency'].values():
                if scope:assert scope['span'][0]<=min(chain+[i]) and max(chain+[i])<=scope['span'][1]
            stats['terminal_punctuation_final_auxiliary_verified']+=1
        assert expected_terminal==set(terminal_events),(sid,'terminal_event_coverage')
        for role in e['propbank_roles']:
            if role['decision']=='original_head_licensed_by_predication_scope' and role['argument_head']==role['original_argument_head']:
                dep=role['argument_head']
                # An internal lexical/AUX convention edge is distinct from an
                # incoming argument. Check all non-predicate incoming heads.
                if dep in quoted_predicates:
                    bridge=[m for q in e['quotation_scopes'] if q['final_predicate']==dep for m in q['markers'] if heads[dep]==m['token_id']]
                    assert bridge and heads[bridge[0]['token_id']]==bridge[0]['external_governor']
                    stats['licensed_clausal_arguments_via_quotative']+=1
                if dep not in quoted_predicates and rows[dep-1][3] not in {'VERB','ADJ','AUX','PUNCT','SYM'} and dep not in {i for g in e['auxiliary_groups'] for i in g} and dep not in quotative_markers and dep not in terminal_events:
                    assert heads[dep]==int(rows[dep-1][6]),(sid,'licensed_argument_moved',dep)
                    stats['licensed_argument_links_preserved']+=1
    assert set(evidence)==set(index)
    pbtargets=set()
    for p in (propbank/'annotations/penn').glob('*.utf8'):
        for h,r in records(p):pbtargets.update(t['annotation_id'] for t in json.loads(h.get('targets','[]')))
    assert targets==pbtargets,'missing_or_added_PropBank_target'
    stats['PropBank_targets_projected']=len(targets)
    db=sqlite3.connect('file:'+str(output/'sejong-valency-with-penn-dependency-examples.sqlite')+'?mode=ro',uri=True)
    db.execute('ATTACH DATABASE ? AS original',(str(dictionary),))
    for table in ['entries','frames','arguments','examples']:
        for a,b in [('main','original'),('original','main')]:
            assert db.execute(f'SELECT 1 FROM (SELECT * FROM {a}.{table} EXCEPT SELECT * FROM {b}.{table}) LIMIT 1').fetchone() is None,('dictionary_changed',table)
        stats['original_dictionary_'+table]=db.execute('SELECT count(*) FROM '+table).fetchone()[0]
    stats['dictionary_context_examples']=db.execute('SELECT count(*) FROM dependency_examples').fetchone()[0]
    nominal_items=json.loads((Path(__file__).resolve().parents[1]/'resources/nominal-content-quotations.json').read_text())
    complement_items=json.loads((Path(__file__).resolve().parents[1]/'resources/nominal-complement-quotations.json').read_text())
    name_items=json.loads((Path(__file__).resolve().parents[1]/'resources/name-title-quotations.json').read_text())
    linked_nominal=set()
    for sid,raw in db.execute("SELECT source_sent_id,evidence_json FROM dependency_examples WHERE evidence_json LIKE '%reviewed_nominal_quotations%'"):
        usage=json.loads(raw)
        if usage.get('reviewed_nominal_quotations'):linked_nominal.add(sid)
    assert linked_nominal=={item['source_sent_id'] for item in nominal_items+complement_items+name_items},'nominal_quotation_dictionary_usage_missing'
    stats['reviewed_nominal_content_dictionary_sentences_verified']=len(linked_nominal & {item['source_sent_id'] for item in nominal_items})
    stats['reviewed_nominal_complement_dictionary_sentences_verified']=len(linked_nominal & {item['source_sent_id'] for item in complement_items})
    stats['reviewed_name_title_dictionary_sentences_verified']=len(linked_nominal & {item['source_sent_id'] for item in name_items})
    db.close()
    stored=json.loads((output/'summary.json').read_text())
    assert source_fingerprints==stored['input_fingerprints'],'source_changed_since_generation'
    for key in ['files','sentences','tokens','changed_heads','changed_sentences','harmonised','additional']:
        assert stats[key]==stored['counts'][key],('summary_mismatch',key)
    # Check every reported edit against the actual final HEAD, with one reason
    # per changed token (intermediate rule applications are not counted).
    unique=set()
    for line in (output/'head-changes.jsonl').open():
        e=json.loads(line);sid=e['sent_id'];i=e['token_id'];r=index[sid][1][i-1]
        assert (sid,i) not in unique;unique.add((sid,i))
        assert int(r[6])==e['original_head'] and int(r[10])==e['revised_head']
        assert r[7]==e['original_deprel'] and e['basis']['rule']
    assert len(unique)==stats['changed_heads']
    regressions={'302000.fid.utf8-s00003':{2:7,4:7,6:7},'302005.fid.utf8-s00004':{1:3,2:3,3:5,4:3},'302002.fid.utf8-s00021':{2:15,7:15,8:11,10:11,11:15,14:15},'302002.fid.utf8-s00014':{1:9,3:9,4:3,8:9}}
    for sid,expected in regressions.items():
        for i,head in expected.items():
            r=index[sid][1][i-1];assert int(r[6])==head and int(r[10])==head,(sid,'user_confirmed_link',i)
            stats['user_confirmed_links_preserved']+=1
    north=index['302002.fid.utf8-s00014'][1]
    for i,head in {5:10,11:10,10:12,12:14}.items():
        assert int(north[i-1][10])==head,('user_requested_quotation_link',i,head)
        stats['user_requested_quotation_links_verified']+=1
    terminal_example=index['303002.fid.utf8-s00031'][1]
    assert terminal_example[6][1]=='.' and terminal_example[6][6]=='5' and terminal_example[6][10]=='6','mata_watda_period_regression'
    assert stats['terminal_punctuation_final_auxiliary_verified']==stored['counts']['terminal_punctuation_scopes']
    terminal_edits=list(map(json.loads,(output/'terminal-punctuation-head-changes.jsonl').open()))
    for e in terminal_edits:
        row=index[e['source_sent_id']][1][e['token_id']-1]
        assert int(row[10])==e['revised_head'] and int(row[6])!=e['revised_head']
    assert len(terminal_edits)==stored['counts']['terminal_punctuation_tokens_updated']
    stats['terminal_punctuation_revision_tokens_verified']=len(terminal_edits)
    candidates=list(map(json.loads,(output/'quotative-candidates.jsonl').open()))
    accepted={(e['source_sent_id'],e['marker']) for e in candidates if e['status']=='accepted'}
    recorded={(sid,m['token_id']) for sid,e in evidence.items() for q in e['quotation_scopes'] for m in q['markers']}
    assert accepted==recorded
    assert len({(e['source_sent_id'],e['marker']) for e in candidates})==len(candidates)
    stats['detached_quotative_candidates_checked']=len(candidates)
    stats['nonclausal_or_topic_markers_preserved']=len(candidates)-len(accepted)
    assert stats['clausal_quotation_pairs_verified']==stored['counts']['clausal_quotation_pairs']
    assert stats['quotative_marker_heads_verified']==stored['counts']['quotative_markers_supported']
    quoted_edits=list(map(json.loads,(output/'quotation-head-changes.jsonl').open()))
    for e in quoted_edits:
        row=index[e['source_sent_id']][1][e['token_id']-1]
        assert int(row[10])==e['revised_head']
    stats['quotation_revision_tokens_verified']=len(quoted_edits)
    resource=Path(__file__).resolve().parents[1]/'resources/argument-head-adjudications.json'
    for adjudication in json.loads(resource.read_text()):
        sid=adjudication['source_sent_id'];i=adjudication['token_id'];r=index[sid][1][i-1]
        expected=adjudication['proposed_head'] if adjudication['decision']=='repair' else adjudication['expected_original_head']
        if int(r[10])!=expected:
            bridged=[m for q in evidence[sid]['quotation_scopes'] if q['final_predicate']==i for m in q['markers'] if m['token_id']==int(r[10]) and m['external_governor']==expected]
            assert bridged and int(index[sid][1][int(r[10])-1][10])==expected,(sid,'source_review_adjudication',i)
            stats['reviewed_lexical_governor_realized_via_quotative']+=1
        stats['argument_proposals_individually_reviewed']+=1
    nominal_reviews=json.loads((resource.parent/'nominal-content-quotations.json').read_text())+json.loads((resource.parent/'nominal-complement-quotations.json').read_text())+json.loads((resource.parent/'name-title-quotations.json').read_text())
    actual_reviewed={(sid,m['token_id']) for sid,e in evidence.items() for q in e['quotation_scopes'] for m in q['markers'] if m.get('source_review')}
    assert actual_reviewed=={(e['source_sent_id'],e['marker']) for e in nominal_reviews},'reviewed_nominal_content_coverage'
    for item in nominal_reviews:
        sid=item['source_sent_id'];rows=index[sid][1];p=item['internal_predicate'];m=item['marker'];g=item['external_governor']
        assert rows[p-1][1]==item['predicate_form'] and rows[m-1][1]==item['form'] and rows[g-1][1]==item['external_form']
        assert int(rows[p-1][6])==item['expected_original_predicate_head'] and int(rows[m-1][6])==item['expected_original_marker_head']
        assert int(rows[p-1][10])==m and int(rows[m-1][10])==g,(sid,'reviewed_nominal_content_chain')
        stats['reviewed_name_title_quotations_verified' if item['decision']=='name_title_or_quoted_expression' else 'reviewed_nominal_complement_quotations_verified' if item['decision']=='nominal_label_or_evaluation_complement' else 'reviewed_nominal_content_quotations_verified']+=1
    punct_resource=json.loads((resource.parent/'punctuation-scope-adjudications.json').read_text())
    for item in punct_resource:
        sid=item['source_sent_id'];row=index[sid][1][item['token_id']-1]
        assert row[1]==item['form'] and int(row[6])==item['expected_original_head'] and int(row[10])==item['revised_head']
        stats['punctuation_scope_adjudications_verified']+=1
    audit=list(map(json.loads,(output/'punctuation-audit.jsonl').open()))
    keys={(e['source_sent_id'],e['token_id']) for e in audit}
    expected={(sid,int(r[0])) for sid,(h,rows) in index.items() for r in rows
              if r[3] in {'PUNCT','SYM'} or (sid in harm and harm[sid][1][int(r[0])-1][4] in {'PUNCT','SYM'})}
    assert len(audit)==len(keys) and keys==expected,'punctuation_audit_not_full_coverage'
    for e in audit:
        row=index[e['source_sent_id']][1][e['token_id']-1]
        assert e['head']==int(row[10]) and e['status']!='scope_conflict'
    stats['all_punctuation_tokens_scope_checked']=len(audit)
    assert stats['original_graph_error_sentences']==stored['counts']['original_graph_error_sentences']
    assert stats['original_constituency_sentences']==stats['sentences']
    assert stored['counts']['review_records']==0,'unreviewed_candidates_remain'
    if penn_trees:verify_raw_constituency(penn_trees,propbank,stats)
    result={'passed':True,'counts':dict(stats),'interpretation':'Preservation, projection and graph invariants; not an independent linguistic gold accuracy estimate.'}
    (output/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['source','harmonised','propbank','dictionary','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--penn-trees',type=Path)
    a=p.parse_args();validate(a.source,a.harmonised,a.propbank,a.dictionary,a.output,a.penn_trees)
