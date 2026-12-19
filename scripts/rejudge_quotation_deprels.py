#!/usr/bin/env python3
"""Dictionary/source reassessment of 1,374 Penn quotation-internal relations."""
from __future__ import annotations
import argparse,collections,csv,hashlib,json,os
from pathlib import Path
from corpus_io import blocks
from assess_deprels import export_review_tables,summarize_lookup,write_json
from revise_penn_dependency_heads import Dictionary,align_pb,raw_tree,citations
from rejudge_auxiliary_deprels import source_projection
from validate_penn_dependency_heads import verify_raw_constituency
ROOT=Path(__file__).resolve().parents[1]
NORMAL={'알리어지다':'알려지다','잇어지다':'이어지다','좁히어지다':'좁혀지다','불만스럽어하다':'불만스러워하다','밝히어지다':'밝혀지다','그리어지다':'그려지다','저지르어지다':'저질러지다','좋어하다':'좋아하다'}
RULES={
 'quote_content_ccomp':('ccomp','인용 기능핵의 내용절','세종사전의 가능한 문형, 표준국어대사전의 인용 기능, Penn 원본의 서술 범위를 대조한 내용절이다. 현재 표지가 지배하는 서술 보충부에 채택한 ccomp 확장 기준을 적용한다.'),
 'quote_fragment_ccomp':('ccomp','명사형 인용 발화 단편','원본 NP-COMP를 보존하는 명사형 발화 단편이다. 외부 술어의 내용 인용 용법을 확인하며 필수 통제나 빈 계사를 가정하지 않는다. 인용 발화 단편을 포함하는 ccomp와 현재 기능핵 방향을 함께 적용한다.'),
 'quote_nominal_xcomp':('xcomp','명명·평가의 명사 이차 서술','원본 목적어 또는 원본 관계절의 목적어 공백에 대응하는 대상을 확인한 명사 이차 서술이다. 명사 보어를 독립 절로 바꾸지 않고 현재 중개 표지 아래에서 xcomp로 기록한다.'),
 'quote_name_nmod':('nmod','인용된 이름·제목의 명사 관계','원본은 이름·제목을 포함하는 명사 수식 구성이다. 현재 인용 표지가 명사구를 대표하는 방향을 유지하여 내부 이름 핵을 nmod로 연결한다. 표지를 명사로 재태깅하거나 이름 전체를 절로 만들지 않는다.'),
}
def key(e):return e['source_sent_id'],e['token_id']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def lookup_chain(rows,start,D):
 chain=[];seen=set();j=start
 while j:
  assert j not in seen;seen.add(j);r=rows[j-1];ds=[];norms=[]
  for original in citations(r[2],r[4]):
   w=NORMAL.get(original,original);d=D.lookup(w)
   if w=='이다':
    ds.append({'lemma':w,'status':'grammatical_copula_lexical_homographs_excluded','entry_ids':[x['entry_id'] for x in d['entries']],'candidate_frame_ids':[],'example_frames':[]})
   else:ds+=summarize_lookup([d])
   if original!=w:norms.append({'native_citation':original,'lookup_lemma':w,'native_annotation_changed':False})
  chain.append({'token_id':j,'form':r[1],'lemma':r[2],'xpos':r[4],'lookups':ds,'normalizations':norms});j=int(r[10])
 return chain
def references(snapshot,word,grammatical=False):
 t=snapshot['terms'].get(word);assert t and t['status']!='retrieval_failed',word
 refs=[]
 for ent in t['entries']:
  for idx,s in enumerate(ent['senses']):
   content=s.get('common_frame','')+' '+s['text']
   if grammatical:
    grammatical_entry=any(x in s['pos'] for x in ['조사','어미']) or (ent['headword_label'].startswith('-') and not any(p in s['pos'] for p in ['명사','동사','형용사','관형사','대명사','부사','접두사','접미사']))
    if not grammatical_entry or not any(x in content for x in ['인용','고 하','라 하','다고','라고','다는','라는','다면서','라면서']):continue
   refs.append({'query':word,'word_no':ent['word_no'],'headword':ent['headword_label'],'url':ent['url'],'sense_index_in_snapshot':idx,'sense_example_id':s.get('sense_example_id'),'pos':s['pos'],'common_frame':s.get('common_frame',''),'grammar':s.get('grammar',[]),'definition':s['text'],'context_sense_status':'candidate_read_with_source_not_uniquely_assigned'})
 return refs
def marker_queries(form,kind):
 if kind=='nominal_name':return ['라는']
 if '면서' in form:return ['라면서' if form.startswith(('이','라')) else '다면서']
 if '며' in form:return ['라며' if form.startswith(('이','라')) else '다며','라면서' if form.startswith(('이','라')) else '다면서']
 if form=='는' or form.endswith(('라는','란','다는')):return ['다는' if kind in {'verbal_finite','source_supported_predication'} else '라는']
 return ['라고'] if kind in {'copular_nominal','nominal_complement'} else ['고']
def ensure_quotative_go(work,markers):
 # The default ten-result search page for 고 contains only nominal homographs.
 # Request the complete result page before selecting its quotative particle.
 if any(e['word_no']==22665 for e in markers['terms']['고']['entries']):return markers
 from snapshot_stdict_entries import fetch,parse_search,parse_entry,BASE
 from urllib.parse import urlencode
 out=work/'stdict-markers';url=BASE+'/search/searchResult.do?'+urlencode({'searchKeyword':'고','pageUnit':100,'pageSize':100})
 html=fetch(url,out/'search/go-full-search.html');items=[]
 for e in parse_search(html,'고'):
  n=e['word_no'];content=fetch(BASE+'/search/contentViewOne.do',out/'entries'/(str(n)+'.html'),{'wordNo':n})
  items.append({**e,'url':BASE+'/search/searchView.do?'+urlencode({'wordNo':n,'searchKeywordTo':3}),'senses':parse_entry(content)})
 assert any(e['word_no']==22665 for e in items)
 markers['terms']['고']={'status':'verified_entries','query':'고','search_url':url,'entries':items}
 write_json(out/'entries.json',markers);return markers

def prepare_inputs(result,dictionary,work):
 work.mkdir(parents=True,exist_ok=True);target=work/'targets-initial.jsonl'
 if not target.exists():
  xs=[e for e in map(json.loads,(result/'token-decisions.jsonl').open()) if e['rule']=='quotation_functional_head'];assert len(xs)==1374
  target.write_text(''.join(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n' for e in xs))
 xs=list(map(json.loads,target.open()));D=Dictionary(dictionary)
 rows={h['source_sent_id']:rs for p in (result/'data').glob('*.conllu') for h,rs in blocks(p)}
 terms={'고','라고','라는','이란','란','며','면서','는','라','라며','라면서','이다','다는','다고','다며','다면서','알리다','오다','평하다','주시하다'}
 for e in xs:
  rs=rows[e['source_sent_id']];outer=int(rs[e['head']-1][10])
  for c in lookup_chain(rs,outer,D):
   for w in citations(c['lemma'],c['xpos']):terms.add(w);terms.add(NORMAL.get(w,w))
 write_json(work/'stdict-terms.json',sorted(terms));write_json(work/'stdict-marker-terms.json',sorted({'고','라고','라는','이란','란','며','면서','는','라','라며','라면서','이다','다는','다고','다며','다면서'}))
 print(json.dumps({'targets':len(xs),'dictionary_terms':len(terms)},ensure_ascii=False))
 return xs

def make_plan(result,source,propbank,penn,dictionary,work):
 if not (work/'targets-initial.jsonl').exists():prepare_inputs(result,dictionary,work)
 xs=list(map(json.loads,(work/'targets-initial.jsonl').open()));assert len(xs)==1374
 std=json.loads((work/'stdict/entries.json').read_text());markers=json.loads((work/'stdict-markers/entries.json').read_text())
 assert not std['errors'] and not markers['errors'];markers=ensure_quotative_go(work,markers)
 rows={h['source_sent_id']:(h,r) for p in (result/'data').glob('*.conllu') for h,r in blocks(p)}
 wanted={e['source_sent_id'] for e in xs}
 pb={h['source_sent_id']:r for p in (propbank/'annotations/penn').glob('*.utf8') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 raw_stats=collections.Counter();verify_raw_constituency(penn,propbank,raw_stats)
 D=Dictionary(dictionary);trees={}
 evidence={e['source_sent_id']:e for e in map(json.loads,(source/'sentence-evidence.jsonl').open()) if e['source_sent_id'] in wanted}
 manual={key(e):e for e in json.loads((ROOT/'resources/quotation-nominal-deprel-reviews.json').read_text())};assert len(manual)==9
 plan=[]
 for e in xs:
  sid,i=key(e);h,rs=rows[sid];marker=e['head'];outer=int(rs[marker-1][10]);assert rs[i-1][11]=='_' and int(rs[i-1][10])==marker
  kind=e['unresolved_reassessment']['facts']['quotation_kind']
  if sid not in trees:
   mapping,misses,_=align_pb(pb[sid],rs);assert not misses;trees[sid]=raw_tree(pb[sid],mapping,len(rs))
  tree=trees[sid];node=tree[2][i]
  while node.parent and marker not in node.parent.ids:node=node.parent
  parent=node.parent or node;local=parent
  while local.parent and outer not in local.ids:local=local.parent
  q=next(q for q in evidence[sid]['quotation_scopes'] if q['final_predicate']==i and any(m['token_id']==marker for m in q['markers']))
  qm=next(m for m in q['markers'] if m['token_id']==marker);assert qm['external_governor']==outer
  chain=lookup_chain(rs,outer,D);selector=next((c for c in chain if any(d['lemma']!='이다' for d in c['lookups'])),None)
  ds=selector['lookups'] if selector else []
  mrefs=[r for w in marker_queries(rs[marker-1][1],kind) for r in references(markers,w,True)];assert mrefs,(sid,i,marker_queries(rs[marker-1][1],kind))
  grefs=[];frames=[]
  for d in ds:
   if d['lemma']=='이다':continue
   grefs+=references(std,d['lemma']);frames+=D.lookup(d['lemma'])['frames']
  cframes=[f for f in frames if '=S' in f['pattern'] or '=Q' in f['pattern']]
  components=[];component_std=[]
  for d in ds:
   for component in {'알려오다':['알리다','오다'],'예의주시하다':['주시하다'],'자평하다':['평하다']}.get(d['lemma'],[]):
    components+=summarize_lookup([D.lookup(component)]);component_std+=references(std,component)
  # Component frames are evidence for the construction, never fabricated entries
  # for the absent compound or a claim of exact sense identity.

  review=manual.get((sid,i));direct=[];controller=None
  if review:
   assert kind=='nominal_complement' and parent.label.startswith('NP-COMP')
   rule='quote_nominal_xcomp' if review['label']=='xcomp' else 'quote_fragment_ccomp';why=review['reason'];semantic=review['category']
   for fid in review.get('frame_ids',[]):
    f=D.db.execute('SELECT frame_id,pattern FROM frames WHERE frame_id=?',(fid,)).fetchone();assert f;direct.append(dict(f))
   if review.get('controller_token'):
    j=review['controller_token'];controller={'token_id':j,'form':rs[j-1][1],'kind':review['controller_kind']}
    if review['controller_kind']=='source_relative_object_gap':
     a=local
     while a.parent and j not in a.ids:a=a.parent
     projection=source_projection(a);serialized=json.dumps(projection);assert 'NP-OBJ' in serialized and 'original_empty_terminal' in serialized
     controller['source_relative_projection']=projection
    else:
     vs=[v for v in tree[1] if v.label.startswith('NP-OBJ') and j in v.ids and outer not in v.ids]
     assert vs and int(rs[j-1][10])==outer and rs[j-1][11]=='obj',(sid,j)
     controller['source_object_span']=list(min(vs,key=lambda v:len(v.ids)).ids)
  elif kind=='nominal_name':
   rule='quote_name_nmod';why=RULES[rule][2];semantic='nominal_name_modifier';assert parent.label.startswith('NP'),(sid,i,parent.label)
  else:
   rule='quote_content_ccomp';why=RULES[rule][2];semantic='quoted_predication'
   if kind=='verbal_finite':assert any(t.startswith('EF') for t in rs[i-1][4].split('+')),(sid,i)
   elif kind=='copular_nominal':assert 'CO' in rs[marker-1][4].split('+') or rs[marker-1][1].startswith(('이','라','였')),(sid,i)
   else:assert kind=='source_supported_predication'
  label,group,_=RULES[rule]
  fstatus='clausal_frame_candidates_present' if cframes else 'entry_present_but_specific_clausal_frame_not_listed' if frames else 'no_lexical_frame_on_local_external_predicate'
  if direct:fstatus='nominal_frame_source_correspondence'
  if rule=='quote_name_nmod':fstatus='nominal_scope_not_a_predicate_selected_clause'
  if rule=='quote_nominal_xcomp' and not direct:fstatus='source_predicative_slot_not_separately_listed_in_dictionary'
  lookup_states=[d['status'] for d in ds];predicted=bool(ds) and all(t=='predicate_absent' for t in lookup_states)
  p={'source_sent_id':sid,'sent_id':h['sent_id'],'source_file':e['source_file'],'split':h['split'],'token_id':i,'form':rs[i-1][1],'head':marker,'head_form':rs[marker-1][1],'outer_head':outer,'outer_form':rs[outer-1][1],'source_quotation_kind':kind,'semantic_category':semantic,'status':'supported','proposed_deprel':label,'rule':rule,'group':group,'reason':why,'dictionary_first':True,'prediction_due_to_Sejong_entry_absence':predicted,'governing_dictionary_statuses':lookup_states,'construction_component_dictionary':components,'stdict_construction_component_references':component_std,'governing_dictionary':ds,'external_predicate_chain':chain,'sejong_frame_correspondence':fstatus,'selected_frame_evidence':direct,'clausal_frame_candidates':[{'frame_id':f['frame_id'],'pattern':f['pattern']} for f in cframes],'stdict_marker_references':mrefs,'stdict_governing_predicate_references':grefs,'stdict_governing_lookup_terms':[d['lemma'] for d in ds if d['lemma']!='이다'],'stdict_governing_lookup_statuses':{d['lemma']:std['terms'][d['lemma']]['status'] for d in ds if d['lemma']!='이다'},'original_content_span':list(node.ids),'original_content_category':node.label,'original_quoted_domain':parent.label,'original_local_projection':source_projection(local),'existing_quotation_scope':qm.get('constituency',q.get('constituency')),'controller':controller,'existing_PropBank':e['propbank'],'text':h['text'],'new_empty_nodes':0,'new_PropBank_roles':0,'HEAD_changed':False,'unique_dictionary_sense_claimed':False,'standard_UD_functional_HEAD_extension':True}
  plan.append(p)
 assert collections.Counter(p['proposed_deprel'] for p in plan)=={'ccomp':1315,'xcomp':6,'nmod':53}
 (work/'plan.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n' for p in plan))
 summary={'targets':len(plan),'by_relation':dict(collections.Counter(p['proposed_deprel'] for p in plan)),'by_rule':dict(collections.Counter(p['rule'] for p in plan)),'source_types':dict(collections.Counter(p['source_quotation_kind'] for p in plan)),'frame_correspondence':dict(collections.Counter(p['sejong_frame_correspondence'] for p in plan)),'raw_Penn_constituency_verification':dict(raw_stats),'all_targets_have_stdict_marker_evidence':all(p['stdict_marker_references'] for p in plan),'all_HEADs_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0}
 write_json(work/'plan-summary.json',summary)
 with (work/'decisions.csv').open('w',encoding='utf-8-sig',newline='') as f:
  fields=['source_sent_id','sent_id','split','token_id','form','head','head_form','outer_head','outer_form','source_quotation_kind','proposed_deprel','semantic_category','sejong_frame_correspondence','reason','text'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(plan)
 print(json.dumps(summary,ensure_ascii=False,indent=2));return plan
def apply(result,source,work):
 if (result/'quotation-rejudgment-summary.json').exists():return validate(result,source)
 plan={key(e):e for e in map(json.loads,(work/'plan.jsonl').open())};assert len(plan)==1374
 before=json.loads((result/'summary.json').read_text());assert before['counts']['policy_review']==1374
 fingerprints={p.name:sha(p) for p in (result/'data').glob('*.conllu')};decision_hash=sha(result/'token-decisions.jsonl');heads={p.name:sha(p) for p in (source/'data').glob('*.conllu')}
 write_json(work/'before-summary.json',before);write_json(work/'before-validation.json',json.loads((result/'validation.json').read_text()))
 stage=work/'apply-stage';stage.mkdir();(stage/'data').mkdir()
 names=['token-decisions.jsonl','proposals.jsonl','review.jsonl','dictionary-example-links.jsonl']
 handles={n:(stage/n).open('w') for n in names}
 counts=collections.Counter();labels=collections.Counter();rules=collections.Counter();oldlabels=collections.Counter();differences=collections.Counter();sok={};adopted={}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in plan:
   p=plan[k];assert (e['form'],e['head'],e['proposed_deprel'],e['status'],e['rule'])==(p['form'],p['head'],'_','policy_review','quotation_functional_head')
   fields=['status','rule','group','reason','candidates','proposed_deprel','dictionary'];e['initial_quotation_assessment']={f:e[f] for f in fields}
   e.update({f:p[f] for f in ['status','rule','group','reason','proposed_deprel']});e.update(candidates=[p['proposed_deprel']],dictionary=p['governing_dictionary'],quotation_rejudgment=p);adopted[k]=e
   line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
  handles['token-decisions.jsonl'].write(line);handles['proposals.jsonl' if e['status']=='supported' else 'review.jsonl'].write(line)
  counts['tokens']+=1;counts[e['status']]+=1;rules[e['rule']]+=1;oldlabels[e['original_deprel']]+=1
  if e['status']=='supported':
   labels[e['proposed_deprel']]+=1;differences['label_retained' if e['original_deprel']==e['proposed_deprel'] else 'label_changed']+=1
  sok[e['source_sent_id']]=sok.get(e['source_sent_id'],True) and e['status']=='supported'
 assert set(adopted)==set(plan);linked=set()
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in adopted:
   a=adopted[k];e['before_quotation_rejudgment_link']=dict(e);e.update({f:a[f] for f in ['status','proposed_deprel','candidates','reason','dictionary']})
   e.update(quotation_rejudgment=plan[k],argument_span=plan[k]['original_content_span']);linked.add(k);line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
  handles['dictionary-example-links.jsonl'].write(line)
 for k in sorted(set(plan)-linked):
  a=adopted[k];p=plan[k];e={f:a[f] for f in ['source_sent_id','sent_id','source_file','split','token_id','form','head','proposed_deprel','status','dictionary','candidates','reason','text']}
  e.update(quotation_rejudgment=p,argument_span=p['original_content_span'],example_usage='quotation_content_relation_not_new_SRL_annotation')
  handles['dictionary-example-links.jsonl'].write(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n')
 for h in handles.values():h.close()
 changes=0
 for path in sorted((result/'data').glob('*.conllu')):
  sid=None;out=[]
  for line in path.read_text().splitlines(keepends=True):
   if line.startswith('# source_sent_id = '):sid=line.strip().split(' = ',1)[1]
   if line.strip() and not line.startswith('#'):
    r=line.rstrip('\n').split('\t');k=sid,int(r[0]);assert len(r)==12
    if k in plan:assert r[11]=='_' and int(r[10])==plan[k]['head'];r[11]=plan[k]['proposed_deprel'];line='\t'.join(r)+'\n';changes+=1
   out.append(line)
  (stage/'data'/path.name).write_text(''.join(out));counts['files']+=1
 counts['sentences']=len(sok)
 for state in ['supported','context_review','policy_review']:counts[state]+=0
 assert changes==1374 and counts['supported']==128268 and counts['context_review']==3773 and counts['policy_review']==0
 summary=dict(before);summary.update(counts=dict(counts),supported_labels=dict(labels),original_labels=dict(oldlabels),supported_vs_original=dict(differences),sentence_status={'fully_supported':sum(sok.values()),'has_review':sum(not x for x in sok.values())})
 for r in summary['rules']:r['tokens']=rules[r['id']]
 for rule,(label,group,why) in RULES.items():summary['rules'].append({'id':rule,'status':'supported','label':label,'group':group,'reason':why,'tokens':rules[rule]})
 report=json.loads((work/'plan-summary.json').read_text());report.update(status='user_authorized_and_applied',counts_before=before['counts'],counts_after=dict(counts),before_data_fingerprints=fingerprints,before_decisions_fingerprint=decision_hash,frozen_head_layer_fingerprints=heads,private_work_relative='../'+work.name,head_output_relative_to_deprel='../'+source.name)
 summary['quotation_rejudgment']={k:v for k,v in report.items() if not k.endswith('fingerprints') and k!='before_decisions_fingerprint'}
 write_json(stage/'summary.json',summary);write_json(stage/'quotation-rejudgment-summary.json',report)
 (stage/'quotation-rejudgment.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n' for p in plan.values()))
 examples=json.loads((result/'examples.json').read_text());examples.pop('quotation_functional_head',None)
 for rule in RULES:examples[rule]=sorted((e for e in adopted.values() if e['rule']==rule),key=lambda e:(len(e['text']),key(e)))[:3]
 write_json(stage/'examples.json',examples)
 for n in names+['summary.json','quotation-rejudgment-summary.json','quotation-rejudgment.jsonl','examples.json']:os.replace(stage/n,result/n)
 for p in (stage/'data').iterdir():os.replace(p,result/'data'/p.name)
 (stage/'data').rmdir();stage.rmdir();export_review_tables(result,summary);return validate(result,source)
def validate(result,source=None):
 if (result/'residual-rejudgment-summary.json').exists():
  from rejudge_residual_deprels import validate as validate_residual
  later=validate_residual(result,source)
  v=json.loads((result/'quotation-rejudgment-validation.json').read_text());v.update(stage='quotation_application_before_residual_rejudgment',subsequent_residual_rejudgment=later,current_unassigned=later['current_unassigned']);write_json(result/'quotation-rejudgment-validation.json',v);return v
 report=json.loads((result/'quotation-rejudgment-summary.json').read_text());source=source or result/report['head_output_relative_to_deprel']
 plan={key(e):e for e in map(json.loads,(result/'quotation-rejudgment.jsonl').open())};assert len(plan)==1374
 back=hashlib.sha256();decisions={};changed=0;labels=collections.Counter()
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in plan:
   p=plan[k];assert e['quotation_rejudgment']==p and (e['head'],e['proposed_deprel'],e['status'])==(p['head'],p['proposed_deprel'],'supported')
   old=dict(e);old.pop('quotation_rejudgment');old.update(old.pop('initial_quotation_assessment'));line=json.dumps(old,ensure_ascii=False,separators=(',',':'))+'\n'
  back.update(line.encode());decisions[k]=(e['head'],e['proposed_deprel'])
 assert back.hexdigest()==report['before_decisions_fingerprint'],'decision_preimage_mismatch'
 for path in (result/'data').glob('*.conllu'):
  assert sha(source/'data'/path.name)==report['frozen_head_layer_fingerprints'][path.name]
  sid=None;oldlines=[];current=list(blocks(path));hrows=list(blocks(source/'data'/path.name))
  assert len(current)==len(hrows)
  for (h,rs),(hh,rr) in zip(current,hrows):
   assert {k:v for k,v in h.items() if k in hh and k!='columns'}=={k:v for k,v in hh.items() if k!='columns'}
   assert set(h)-set(hh)=={'deprel_assessment','assessment_column_12'}
   assert h['columns']==hh['columns']+' DEPREL_PROPOSED'
   assert [r[:11] for r in rs]==rr
  for line in path.read_text().splitlines(keepends=True):
   if line.startswith('# source_sent_id = '):sid=line.strip().split(' = ',1)[1]
   if line.strip() and not line.startswith('#'):
    r=line.rstrip('\n').split('\t');assert len(r)==12;k=sid,int(r[0]);assert (int(r[10]),r[11])==decisions[k];labels[r[11]]+=1
    if k in plan:r[11]='_';line='\t'.join(r)+'\n';changed+=1
   oldlines.append(line)
  assert hashlib.sha256(''.join(oldlines).encode()).hexdigest()==report['before_data_fingerprints'][path.name]
 assert changed==1374 and labels['_']==3773
 v={'passed':True,'targets':1374,'relations_applied':report['by_relation'],'all_HEADs_and_original_11_fields_preserved':True,'all_headers_and_non_target_labels_preserved':True,'pre_application_data_and_decision_records_exactly_reconstructed':True,'raw_Penn_source_verified':report['raw_Penn_constituency_verification'],'all_targets_have_actual_stdict_marker_evidence':True,'existing_PropBank_and_constituency_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0,'current_unassigned':labels['_']}
 write_json(result/'quotation-rejudgment-validation.json',v)
 prior=json.loads((result/'validation.json').read_text());prior.setdefault('states_before_quotation_rejudgment',dict(prior['states']));prior['states']={k:report['counts_after'][k] for k in ['supported','context_review','policy_review']};prior['quotation_rejudgment']=v;prior['passed']=True;prior['current_unassigned']=labels['_'];prior['current_remaining']=labels['_'];prior['enumeration_comma_revision']['stage']='enumeration_HEAD_revision_before_quotation_DEPREL_rejudgment';write_json(result/'validation.json',prior)
 return v
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['result','source','work','propbank','penn','dictionary']:p.add_argument('--'+name,type=Path,required=name in ['result','source'])
 p.add_argument('--apply',action='store_true');p.add_argument('--validate',action='store_true');p.add_argument('--prepare',action='store_true');a=p.parse_args()
 if a.prepare:assert a.work and a.dictionary;prepare_inputs(a.result,a.dictionary,a.work)
 elif a.validate:print(json.dumps(validate(a.result,a.source),ensure_ascii=False,indent=2))
 elif a.apply:assert a.work;print(json.dumps(apply(a.result,a.source,a.work),ensure_ascii=False,indent=2))
 else:assert all([a.work,a.propbank,a.penn,a.dictionary]);make_plan(a.result,a.source,a.propbank,a.penn,a.dictionary,a.work)

