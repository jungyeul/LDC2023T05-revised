#!/usr/bin/env python3
"""Apply reviewed following-conjunct comma heads to both Penn annotation layers."""
import argparse,collections,copy,hashlib,json,os,sqlite3
from pathlib import Path
from corpus_io import blocks
from revise_penn_dependency_heads import validate as graph_errors, Dictionary
from assess_deprels import summarize_lookup

RULE='enumeration_comma_following_conjunct'

def key(e):return e['source_sent_id'],e['token_id']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def encoded(e):return json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'

def validate(heads,deprel):
    if (deprel/'quotation-rejudgment-summary.json').exists():
        from rejudge_quotation_deprels import validate as validate_quotes
        current=validate_quotes(deprel,heads)
        historic=json.loads((heads/'enumeration-comma-validation.json').read_text())
        assert historic['passed']
        historic=dict(historic)
        historic['proof_scope']='Enumeration stage preserved every DEPREL; later authorized quotation labels are verified separately.'
        historic['subsequent_quotation_rejudgment']=current
        historic['current_unassigned']=current['current_unassigned']
        return historic
    report=json.loads((heads/'enumeration-comma-revision-summary.json').read_text())
    plan={key(e):e for e in map(json.loads,(heads/'enumeration-comma-revision.jsonl').open())}
    changed={k:e for k,e in plan.items() if e['changed']}
    assert len(plan)==1889 and len(changed)==1886
    files=sentences=tokens=0;changed_sentence_count=0;counts=collections.Counter();current={}
    for hp in sorted((heads/'data').glob('*.conllu')):
        dp=deprel/'data'/hp.name
        oldtexts=[]
        for path,which in [(hp,'head'),(dp,'deprel')]:
            lines=[];sid=None
            for line in path.read_text().splitlines(keepends=True):
                if line.startswith('# source_sent_id = '):sid=line.strip().split(' = ',1)[1]
                if line.startswith('# head_changes = '):line='# head_changes = '+report['previous_header_counts'][sid]+'\n'
                elif line.strip() and not line.startswith('#'):
                    r=line.rstrip('\n').split('\t');k=sid,int(r[0]);e=changed.get(k)
                    if e:
                        assert int(r[10])==e['revised_head'];r[10]=str(e['previous_head']);line='\t'.join(r)+'\n'
                lines.append(line)
            assert hashlib.sha256(''.join(lines).encode()).hexdigest()==report['before_'+which+'_fingerprints'][hp.name],('unauthorized_column_or_header_change',which,hp.name)
        hs=list(blocks(hp));ds=list(blocks(dp));assert len(hs)==len(ds)
        for (h,rs),(dh,drs) in zip(hs,ds):
            sid=h['source_sent_id'];sentences+=1
            assert all(dh[k]==(v+' DEPREL_PROPOSED' if k=='columns' else v) for k,v in h.items())
            graph={int(r[0]):int(r[10]) for r in rs};assert not graph_errors(graph,len(rs))
            assert h['coordination_head']=='final_lexical_conjunct_internal_path'
            assert int(h['head_changes'])==sum(r[6]!=r[10] for r in rs)
            changed_sentence_count+=any(r[6]!=r[10] for r in rs)
            for r,d in zip(rs,drs):
                assert len(r)==11 and len(d)==12 and r==d[:11]
                k=sid,int(r[0]);current[k]=(int(r[10]),d[11]);tokens+=1;counts[d[11]]+=1
                if k in plan:
                    assert r[1]==',' and int(r[10])==plan[k]['revised_head']
                if r[6]!=r[10]:counts['changed_heads']+=1
        files+=1
    assert (files,sentences,tokens)==(112,5010,132041)
    reconstructed=hashlib.sha256();seen=set()
    for line in (deprel/'token-decisions.jsonl').open():
        e=json.loads(line);k=key(e);assert current[k]==(e['head'],e['proposed_deprel'])
        if k in changed:
            old=e['before_enumeration_comma_revision'];assert e['enumeration_comma_revision']==changed[k]
            assert e['proposed_deprel']==old['proposed_deprel']=='punct'
            assert e['propbank']==old['propbank'] and e['native_analysis']==old['native_analysis']
            reconstructed.update(encoded(old).encode());seen.add(k)
        else:reconstructed.update(line.encode())
    assert seen==set(changed) and reconstructed.hexdigest()==report['before_decisions_digest']
    # The current dictionary must contain an example link for every revised comma.
    for dbpath in [heads/'sejong-valency-with-penn-dependency-examples.sqlite',deprel/'sejong-valency-with-penn-deprel-examples.sqlite']:
        db=sqlite3.connect('file:'+str(dbpath.resolve())+'?mode=ro',uri=True)
        for k,e in plan.items():
            row=db.execute('SELECT revised_head,evidence_json FROM enumeration_punctuation_examples WHERE source_sent_id=? AND token_id=?',k).fetchone()
            assert row and row[0]==e['revised_head'] and json.loads(row[1])==e
        db.close()
    assert counts['_']==5147
    result={'passed':True,'enumeration_commas':len(plan),'HEAD_changes':len(changed),'already_correct':3,'other_commas_preserved':353,'all_noncomma_HEADs_preserved':True,'all_non_enumeration_comma_HEADs_preserved':True,'final_conjunct_HEAD_paths_preserved':True,'all_DEPREL_values_preserved':True,'original_ten_columns_and_sentence_metadata_preserved_except_HEAD_change_count':True,'both_annotation_layers_aligned':True,'source_constituency_and_PropBank_preserved':True,'dictionary_examples_linked':len(plan),'current_unassigned':counts['_'],'counts':{'files':files,'sentences':sentences,'tokens':tokens,'changed_heads_from_original':counts['changed_heads']},'proof':'Previous full source/dictionary audits plus exact reconstruction of both pre-revision corpora and all pre-revision decision records; current graph and layer checks.'}
    write(heads/'enumeration-comma-validation.json',result);write(deprel/'enumeration-comma-validation.json',result)
    hv=copy.deepcopy(report['prior_HEAD_validation']);hv['counts']['changed_heads']=counts['changed_heads'];hv['counts']['changed_sentences']=changed_sentence_count;hv['enumeration_comma_revision']=result
    dv=copy.deepcopy(report['prior_DEPREL_validation']);dv['enumeration_comma_revision']=result;dv['current_remaining']=counts['_'];dv['all_11_input_fields_preserved']=True
    write(heads/'validation.json',hv);write(deprel/'validation.json',dv)
    return result


def apply(heads,deprel,work):
    if (heads/'enumeration-comma-revision-summary.json').exists():return validate(heads,deprel)
    plan=list(map(json.loads,(work/'enumeration-plan.jsonl').open()));bykey={key(x):x for x in plan};changed={k:x for k,x in bykey.items() if x['changed']}
    assert len(bykey)==1889 and len(changed)==1886
    initial_head=json.loads((heads/'summary.json').read_text());initial_dep=json.loads((deprel/'summary.json').read_text());before_hv=json.loads((heads/'validation.json').read_text());before_dv=json.loads((deprel/'validation.json').read_text());assert before_hv['passed'] and before_dv['passed']
    report={'rule':RULE,'definition':'열거·대등접속을 구분하는 쉼표는 뒤 접속항의 현재 핵에 punct로 연결한다. 마지막 접속항 대표 핵과 내부 내용어 연결은 유지한다.','all_commas':2242,'enumeration':1889,'HEAD_changes':1886,'already_correct':3,'other_commas_preserved':353,'before_head_fingerprints':{p.name:sha(p) for p in (heads/'data').glob('*.conllu')},'before_deprel_fingerprints':{p.name:sha(p) for p in (deprel/'data').glob('*.conllu')},'before_decisions_digest':sha(deprel/'token-decisions.jsonl'),'previous_header_counts':{},'prior_HEAD_validation':before_hv,'prior_DEPREL_validation':before_dv,'prior_HEAD_counts':initial_head['counts'],'prior_deprel_input_fingerprints':initial_dep['input_fingerprints']}
    write(work/'before-head-summary.json',initial_head);write(work/'before-deprel-summary.json',initial_dep)
    allrows={};current_headers={};new_sent_counts={};changed_sentences=set()
    for p in sorted((heads/'data').glob('*.conllu')):
        for h,rs in blocks(p):
            sid=h['source_sent_id'];report['previous_header_counts'][sid]=h['head_changes'];current_headers[sid]=h
            for r in rs:
                k=sid,int(r[0]);allrows[k]=r
                if k in changed:
                    e=changed[k];assert r[1]==',' and int(r[10])==e['previous_head'] and int(r[6])==e['original_head'];changed_sentences.add(sid)
            new_sent_counts[sid]=sum(int(r[6])!=(changed[sid,int(r[0])]['revised_head'] if (sid,int(r[0])) in changed else int(r[10])) for r in rs)
    write(work/'before-enumeration-state.json',report)
    # Write staged corpus files, changing only column 11 and the derived count.
    for root in [heads,deprel]:
        for p in sorted((root/'data').glob('*.conllu')):
            out=[];sid=None
            for line in p.read_text().splitlines(keepends=True):
                if line.startswith('# source_sent_id = '):sid=line.strip().split(' = ',1)[1]
                if line.startswith('# head_changes = '):line='# head_changes = '+str(new_sent_counts[sid])+'\n'
                elif line.strip() and not line.startswith('#'):
                    r=line.rstrip('\n').split('\t');e=changed.get((sid,int(r[0])))
                    if e:assert int(r[10])==e['previous_head'];r[10]=str(e['revised_head']);line='\t'.join(r)+'\n'
                out.append(line)
            temp=p.with_name(p.name+'.enum-stage');temp.write_text(''.join(out));os.replace(temp,p)
    D=Dictionary(Path(initial_head['input_sources']['dictionary']));updated={}
    def lookup_evidence(e):
        result=[]
        for trace in e['dictionary']:
            for x in trace['lookups']:
                if x['lemma']:result+=summarize_lookup([D.lookup(x['lemma'])])
        return result
    staged=deprel/'token-decisions.enum-stage'
    with staged.open('w') as f:
        for line in (deprel/'token-decisions.jsonl').open():
            e=json.loads(line);k=key(e)
            if k in changed:
                a=changed[k];assert encoded(e)==line and e['proposed_deprel']=='punct'
                old=e;e=dict(e);e['before_enumeration_comma_revision']=old;e['enumeration_comma_revision']=a
                e['head']=a['revised_head'];e['head_form']=a['following_head_form'];e['reason']=a['reason'];e['dictionary']=lookup_evidence(a)
                hr=allrows[k[0],a['revised_head']];e['head_native_analysis']={'lemma':hr[2],'upos':hr[3],'xpos':hr[4]}
                line=encoded(e);updated[k]=e
            f.write(line)
    os.replace(staged,deprel/'token-decisions.jsonl')
    # Refresh the status exports without changing any relation label.
    with (deprel/'proposals.jsonl').open('w') as supported,(deprel/'review.jsonl').open('w') as review:
        for line in (deprel/'token-decisions.jsonl').open():
            e=json.loads(line);(supported if e['status']=='supported' else review).write(line)
    links=deprel/'dictionary-example-links.jsonl';temp=links.with_name(links.name+'.enum-stage');seen=set()
    def revise_link(old,e):
        x=dict(old);x['before_enumeration_comma_link']=old;x['head']=e['head'];x['head_form']=e['head_form'];x['reason']=e['reason'];x['dictionary']=e['dictionary'];x['enumeration_comma_revision']=changed[key(e)];x['example_usage']='punctuation_scope_not_new_argument_annotation'
        return x
    with temp.open('w') as f:
        for line in links.open():
            x=json.loads(line);k=key(x)
            if k in updated:x=revise_link(x,updated[k]);line=encoded(x);seen.add(k)
            f.write(line)
        for k in sorted(set(updated)-seen):
            e=updated[k];x={field:e[field] for field in ['source_sent_id','sent_id','source_file','split','token_id','form','head','status','proposed_deprel','candidates','dictionary','dictionary_case_bindings','propbank','text','reason']};x['argument_span']=e['constituency']['original_penn']['span'];f.write(encoded(revise_link(x,e)))
    os.replace(temp,links)
    examples=json.loads((deprel/'examples.json').read_text())
    for group,items in examples.items():
        for n,e in enumerate(items):
            if key(e) in updated:items[n]={**e,**{k:v for k,v in updated[key(e)].items() if k in e},'enumeration_comma_revision':changed[key(e)]}
    write(deprel/'examples.json',examples)
    edits={ (e['sent_id'],e['token_id']):e for e in map(json.loads,(heads/'head-changes.jsonl').open())}
    for k,a in changed.items():
        if a['original_head']==a['revised_head']:edits.pop(k,None);continue
        h=current_headers[k[0]];scopes={}
        if a.get('evidence'):
            scopes={name:{'domain':v['parent'],'span':v['parent_span']} for name,v in a['evidence']['constituency'].items()}
        else:scopes={'original_penn':{'domain':a['source_review']['parent'],'span':a['source_review']['parent_span']}}
        edits[k]={'sent_id':k[0],'public_sent_id':h['sent_id'],'source_file':h['source_file'],'split':h['split'],'token_id':k[1],'form':',','original_head':a['original_head'],'revised_head':a['revised_head'],'original_deprel':allrows[k][7],'basis':{'rule':RULE,'reason':a['reason'],'constituency':scopes,'enumeration_comma_revision':a},'governor_dictionary_evidence':a['dictionary']}
    with (heads/'head-changes.jsonl').open('w') as f:
        for k,e in sorted(edits.items()):f.write(encoded(e))
    temp=heads/'sentence-evidence.enum-stage'
    with temp.open('w') as f:
        for line in (heads/'sentence-evidence.jsonl').open():
            e=json.loads(line);sid=e['source_sent_id'];e['head_changes']=new_sent_counts[sid]
            if sid in changed_sentences:e['enumeration_comma_revisions']=[a for k,a in bykey.items() if k[0]==sid]
            f.write(encoded(e))
    os.replace(temp,heads/'sentence-evidence.jsonl')
    for root in [heads,deprel]:
        with (root/'enumeration-comma-revision.jsonl').open('w') as f:
            for e in plan:f.write(encoded(e))
        write(root/'enumeration-comma-revision-summary.json',report)
    brief={k:report[k] for k in ['rule','definition','all_commas','enumeration','HEAD_changes','already_correct','other_commas_preserved']}
    brief['head_output_relative_to_deprel']=os.path.relpath(heads,deprel);brief['deprel_output_relative_to_heads']=os.path.relpath(deprel,heads)
    initial_head['counts']['changed_heads']=len(edits);initial_head['counts']['changed_sentences']=sum(v>0 for v in new_sent_counts.values());initial_head['counts']['enumeration_commas_verified']=1889;initial_head['counts']['enumeration_comma_HEADs_revised']=1886;initial_head['enumeration_comma_revision']=brief;initial_head['head_revision_rules']=dict(collections.Counter(e['basis']['rule'] for e in edits.values()));write(heads/'summary.json',initial_head)
    initial_dep['input_fingerprints']={p.name:sha(p) for p in (heads/'data').glob('*.conllu')};initial_dep['enumeration_comma_revision']=brief;write(deprel/'summary.json',initial_dep)
    # Add a dedicated source-linked example table; original dictionary tables stay intact.
    db=sqlite3.connect(heads/'sejong-valency-with-penn-dependency-examples.sqlite')
    db.execute('CREATE TABLE enumeration_punctuation_examples(source_sent_id TEXT,token_id INTEGER,sent_id TEXT,split TEXT,revised_head INTEGER,example TEXT,evidence_json TEXT,PRIMARY KEY(source_sent_id,token_id))')
    db.executemany('INSERT INTO enumeration_punctuation_examples VALUES(?,?,?,?,?,?,?)',[(e['source_sent_id'],e['token_id'],e['sent_id'],e['split'],e['revised_head'],e['text'],json.dumps(e,ensure_ascii=False)) for e in plan]);db.commit();assert db.execute('pragma integrity_check').fetchone()[0]=='ok';db.close()
    print(json.dumps({'applied_HEAD_changes':1886,'enumeration_commas':1889,'content_HEAD_changes':0,'next_step':'Rebuild the DEPREL dictionary copy, then run validate.'},ensure_ascii=False))
    return brief

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--heads',type=Path,required=True);p.add_argument('--deprel',type=Path,required=True);p.add_argument('--work',type=Path);p.add_argument('--validate',action='store_true');a=p.parse_args()
    if a.validate:print(json.dumps(validate(a.heads,a.deprel),ensure_ascii=False,indent=2))
    else:assert a.work;apply(a.heads,a.deprel,a.work)
