#!/usr/bin/env python3
"""Dictionary/source reassessment of the frozen 2,968 Penn auxiliary candidates.

Use --apply only after examining the evidence-only plan. All first eleven
columns and all non-target token decisions remain immutable.
"""
from __future__ import annotations
import argparse,collections,csv,hashlib,json,re,shutil
from pathlib import Path
from urllib.parse import unquote
from corpus_io import blocks
from assess_deprels import summarize_lookup,export_review_tables,write_json
from revise_penn_dependency_heads import Dictionary,align_pb,raw_tree,tree_from_rows,category

RULES={
 'aux_rechecked_ccomp':('supported','ccomp','사전으로 확인한 본동사의 선택절','하다의 결정·인용 본동사 어의, 선택된 명사화·질문절과 현재 하위 주어 연결을 확인했다. 단순 보조용언 전체를 ccomp로 바꾼 것이 아니다.'),
 'aux_intra_eojeol':('context_review',None,'한 표면 어절 내부의 보존 토큰','문법 구성은 재확인했으며 현재 둘 이상의 행이 한 표면 어절에 들어간다. HEAD·행을 보존하므로 외부 어절 DEPREL로 강제하지 않고 내부 분석으로 구별한다.'),
 'aux_confirmed_policy':('policy_review',None,'확인된 보조 구성의 내부 표지','두 사전과 원본에서 보조 구성을 확인했다. 현재 기능핵 방향과 본용언 논항을 보존할 때 aux를 역방향으로 붙이거나 ccomp/xcomp를 강제할 수 없다.'),
 'aux_nominal_modal_policy':('policy_review',None,'의존명사·형용사 복합 구성의 내부 표지','표준국어대사전은 가능·추정의 해당 용법을 형용사로 기술한다. 실제 수·것 등의 성분과 현재 술어 HEAD를 보존하며 보조용언·관형절의 표지를 일괄 강제하지 않는다.'),
 'aux_selected_control_review':('context_review',None,'선택절의 주어·통제 대응','선택 문형은 확인했으나 현재 HEAD에서 필수 외부 통제와 자체 절 주어의 구별 또는 문형의 외적 기능을 확정할 근거가 부족하다.'),
 'aux_construction_review':('context_review',None,'원본 구성 범위와 어휘 대응','본용언·보조용언 또는 분리된 구성의 어휘 대응을 기록했다. 동결된 기본 간선에서 관계표지를 고르는 추가 원칙을 명시해야 한다.'),
}
NAMES={
 'progressive':'진행·상태 지속', 'result_state':'결과 상태 지속', 'ability':'가능성', 'inability':'불가능성',
 'negative':'부정', 'inability_negative':'능력·실현 부정', 'obligation':'의무·필요', 'intention':'의도',
 'affirmation':'긍정·강조', 'decision':'결정', 'causative':'사동', 'change':'상태·사태 실현',
 'sufficiency':'충분·적절성', 'permission':'허용', 'continuation_past':'기준점까지의 진행·지속',
 'benefactive':'수혜', 'request':'수혜 요청', 'completion':'완료·성취', 'retention':'결과 유지',
 'continuation':'진행', 'attainment':'상황 도달', 'trial':'시도·경험', 'desire':'희망·욕구',
 'epistemic_sip':'생각·추정', 'epistemic':'추측', 'worth':'가치·가능성', 'prohibitive':'금지',
 'posterior_completion':'행위 완료 후행', 'contrast':'대립 구성', 'quoted_question':'질문 내용의 인용·수식',
 'unknown':'추가 구성 확인'}


def tail(analysis):
 fs=[unquote(z) for z in analysis['lemma'].split('+')];ts=analysis['xpos'].split('+')
 cut=max((i for i,t in enumerate(ts) if t in {'VV','VJ','VX','XSV','XSJ','CO'}),default=-1)
 return '+'.join(fs[cut+1:])

def profile(e,rows):
 a=e['unresolved_reassessment'];lemma=a['direct_dictionary'][0]['lemma'];t=tail(e['native_analysis']);i=e['token_id'];h=e['head']
 middle=[unquote(f) for r in rows[min(i,h):max(i,h)-1] for f in r[2].split('+')]
 norm=lemma
 if lemma=='달라다' and t=='어':norm='달다'
 if lemma=='하다' and '듯' in middle:return 'epistemic','듯하다',t,'분리된 듯+하다를 표준국어대사전의 듯하다 항목과 대조; native 행과 HEAD는 보존'
 if lemma=='있다':return ('ability' if '수' in middle else 'result_state' if t=='어' else 'progressive'),norm,t,''
 if lemma=='없다':return 'inability',norm,t,''
 if lemma=='하다':
  if t=='기+으로':k='decision'
  elif t in {'어야','어야+만','어야만'}:k='obligation'
  elif t in {'으려','으려고','으려고+도','고자'}:k='intention'
  elif t in {'기+도','기+은','기는','기만'}:k='affirmation'
  elif t in {'게','도록'}:k='causative'
  elif t=='는가':k='contrast' if e['head_form']=='하면' else 'quoted_question'
  else:k='unknown'
  return k,norm,t,''
 if lemma=='되다':return {'게':'change','으면':'sufficiency','어야':'obligation','어도':'permission'}.get(t,'unknown'),norm,t,''
 if lemma=='싶다':return ('desire' if t=='고' else 'epistemic_sip'),norm,t,''
 return {'않다':'negative','못하다':'inability_negative','두다':'retention','놓다':'retention','같다':'epistemic','오다':'continuation_past','주다':'benefactive','내다':'completion','달다':'request','달라다':'request','말다':'prohibitive','만하다':'worth','가다':'continuation','들다':'attainment','버리다':'completion','보다':'trial','듯하다':'epistemic','나가다':'continuation','나다':'posterior_completion'}.get(lemma,'unknown'),norm,t,('달라다는 별도 표제어로는 달라고 하다의 준말이다. 이 문맥은 -어 달라의 요청이므로 달다의 보조 용법과 대조한다.' if norm!=lemma else '')

ENTRY={'있다':275069,'하다':363685,'못하다':423255,'않다':216867,'두다':90897,'놓다':68357,'같다':391368,'없다':454741,'되다':90723,'오다':237686,'주다':482489,'내다':61405,'달다':77530,'싶다':455652,'말다':426667,'만하다':109491,'가다':707,'들다':93761,'버리다':431206,'보다':149229,'듯하다':94246,'나가다':58523,'나다':57495}
TOKENS={'progressive':'-고 있다','result_state':'-어 있다','ability':'수 있다','inability':'수 없다','negative':'-지 않다','inability_negative':'-지 못하다','obligation':{'하다':'-어야 하다','되다':'-어야 되다'},'intention':'-으려(고) 하다','affirmation':'-기도 하다','decision':'-기로','causative':'-게 하다','change':'-게 되다','sufficiency':'-으면 되다','permission':'-어도 되다','continuation_past':'-어 오다','benefactive':'-어 주다','request':'-어 달라','completion':{'내다':'-어 내다','버리다':'-어 버리다'},'retention':{'두다':'-어 두다','놓다':'-어 놓다'},'continuation':{'가다':'-어 가다','나가다':'-어 나가다'},'attainment':'-어 들다','trial':'-어 보다','desire':'-고 싶다','epistemic_sip':'종결형','epistemic':{'같다':'것','듯하다':'관형사형'},'worth':'-을 만하다','prohibitive':'-지 말다','posterior_completion':'-고 나다','contrast':'대립','quoted_question':'뒤에 오는 체언'}

def std_reference(snapshot,word,kind,host_class):
 d=snapshot['terms'][word];entry=next(x for x in d['entries'] if x['word_no']==ENTRY[word])
 token=TOKENS.get(kind,'');token=token.get(word,'') if isinstance(token,dict) else token
 refs=[]
 for index,s in enumerate(entry['senses']):
  content=s['common_frame']+' '+s['text']
  match=token and token in content
  if kind=='inability':match='수 없다' in content
  if kind in {'negative','inability_negative'}:
   match=bool(match and ('보조 형용사' in s['pos'] if host_class=='ADJ' else '보조 동사' in s['pos']))
  if kind=='affirmation':match=bool(match and ('보조 형용사' in s['pos'] if host_class=='ADJ' else '보조 동사' in s['pos']))
  if match:
   refs.append({'word_no':entry['word_no'],'headword':entry['headword_label'],'url':entry['url'],'sense_index_in_snapshot':index,'sense_example_id':s['sense_example_id'],'pos':s['pos'],'matched_grammar':s['common_frame'] if token in s['common_frame'] else ' / '.join(s['grammar']),'semantic_function':NAMES[kind]})
 return refs

def host_class(i,rows,aux):
 keys={i}
 for _ in range(len(aux)+1):
  for child,parent in aux:
   if parent in keys:keys.add(child)
 tags={t for j in keys for t in rows[j-1][4].split('+')}
 return 'ADJ' if ('VJ' in tags or 'XSJ' in tags) and not({'VV','XSV'}&tags) else 'VERB'

def sejong_match(lookup,kind,t):
 fs=lookup.get('frames',[])
 if kind=='decision':return [f for f in fs if f['frame_id']=='vv:하다:4.1.1.1']
 if kind=='quoted_question':return [f for f in fs if f['frame_id']=='vv:하다:4.4.2.1']
 if kind=='intention' and t=='고자':return [f for f in fs if f['frame_id']=='vv:하다:4.2.1.1']
 if kind=='causative':return [f for f in fs if f['frame_id'] in {'vv:하다:5.1.1.1','vv:하다:5.1.2.1','vv:하다:5.1.3.1','vv:하다:5.2.1.1'}]
 if kind=='epistemic_sip':return [f for f in fs if f['frame_id'] in {'vv:싶다:1.1.3.1','vv:싶다:1.1.4.1'}]
 base=t
 for ending in ['+은','+도','+만']:
  if base.endswith(ending):base=base[:-len(ending)]
 aliases={'어야만':'어야','기+은':'기는','기+도':'기도','기+만':'기만','으려':'려고','으려고':'려고','으려고+도':'려고','기는':'기는','기만':'기만','은':'은'}
 base=aliases.get(t,aliases.get(base,base))
 found=[]
 for f in fs:
  m=re.search(r'[VA]-([^ ]+)\s+[VA]aux',f['pattern'])
  if m and base in m[1].split('|'):found.append(f)
 return found

def source_projection(n):
 if n.label.startswith('@'):return {'tokens':list(n.ids)} if n.ids else {'original_empty_terminal':True}
 return {'label':n.label,'children':[source_projection(c) for c in n.children]}

def make_plan(source,result,harmonised,propbank,dictionary,work):
 initial=[json.loads(l) for l in (work/'targets-initial.jsonl').open()];assert len(initial)==2968
 snapshot=json.loads((work/'stdict/entries.json').read_text());assert not snapshot['errors']
 if not (work/'token-boundaries/groups.jsonl').exists():
  from audit_eojeol_boundaries import audit
  audit(harmonised,result/'data',work/'token-boundaries')
 groups=[json.loads(l) for l in (work/'token-boundaries/groups.jsonl').open()]
 gi={(g['source_sent_id'],i):g for g in groups for i in g['token_ids']}
 wanted={e['source_sent_id'] for e in initial}
 rows={m['source_sent_id']:(m,r) for p in (result/'data').glob('*.conllu') for m,r in blocks(p) if m['source_sent_id'] in wanted}
 pb={m['source_sent_id']:r for p in (propbank/'annotations/penn').glob('*.utf8') for m,r in blocks(p) if m['source_sent_id'] in wanted}
 evidence={e['source_sent_id']:e for e in map(json.loads,(source/'sentence-evidence.jsonl').open()) if e['source_sent_id'] in wanted}
 D=Dictionary(dictionary);lookups={w:D.lookup(w) for w in set(ENTRY)}
 raw={}
 for sid,(m,rs) in rows.items():
  mapping,miss,_=align_pb(pb[sid],rs);assert not miss;raw[sid]=raw_tree(pb[sid],mapping,len(rs))
 plan=[];stats=collections.Counter();kinds=collections.Counter();units=collections.Counter();by_word=collections.defaultdict(collections.Counter)
 compound_candidates=json.loads((work/'compound-candidates.json').read_text());comp_index={(q['source_sent_id'],q['token_id']):w for w,cs in compound_candidates.items() for q in cs}
 for e in initial:
  sid=e['source_sent_id'];m,rs=rows[sid];i=e['token_id'];h=e['head'];assert int(rs[i-1][10])==h and rs[i-1][11]=='_'
  kind,word,t,normalization=profile(e,rs);assert kind!='unknown',(sid,e['form'],e['head_form'],t)
  hc=host_class(i,rs,evidence[sid]['auxiliary_groups']);refs=std_reference(snapshot,word,kind,hc)
  assert refs,(sid,word,kind,t,hc)
  sj=lookups[word];matched=sejong_match(sj,kind,t)
  g=gi.get((sid,i));same=bool(g and h in g['token_ids']);unit='intra_eojeol' if same else 'inter_eojeol'
  if not same:
   # Verify literal whitespace also for the 26 targets in additional records.
   spans=json.loads(m['token_spans']) if 'token_spans' in m else None
   if spans is None:
    spans=[];at=0
    for rr in rs:
     p=m['text'].find(rr[1],at);assert p>=0 and not m['text'][at:p].strip();spans.append([p,p+len(rr[1])]);at=p+len(rr[1])
   lo,hi=sorted([i,h]);assert any(spans[j-1][1]<spans[j][0] for j in range(lo,hi)),(sid,i,h)
  facts=e['unresolved_reassessment']['facts'];own=facts['own_graph_subject']
  rule='aux_confirmed_policy';why='사전의 실제 연결형과 원본의 보조 구성을 확인했다. '+('현재 하위 술어에 주어 간선이 유지되어 xcomp의 자체 주어 부재 조건과 맞지 않는다. ' if own else '현재 그래프에서 필수 통제를 보장하는 외부 논항을 확인하지 못했다. ')+'기능핵 HEAD를 유지하며 내용 술어에 aux를 역방향으로 붙이지 않는다.';candidates=[]
  if same:
   rule='aux_intra_eojeol';why='원문 '+g['surface']+'는 한 표면 어절이고 대상 두 토큰은 그 내부 구성이다. 사전·원본에 따른 내부 분석은 보존하되, HEAD·행을 변경하지 않으므로 어절 간 표지를 강제로 붙이지 않는다.'
  elif kind in {'ability','inability'} or word=='같다':
   rule='aux_nominal_modal_policy';why='표준국어대사전의 해당 어의는 형용사 용법이다. 원본의 수/것을 포함한 복합 구성은 확인했으나 현재 기본 간선은 그 명사 성분이 아닌 현재 술어를 HEAD로 삼는다. 명사 수식 acl이나 역방향 aux를 자동 부착하지 않고 복합핵 내부 표기 원칙으로 구별한다.'
  elif kind in {'decision','quoted_question'} and matched and own:
   rule='aux_rechecked_ccomp';why='표준국어대사전의 하다 본동사 '+('결정' if kind=='decision' else '내용 인용·수식')+' 용법과 세종사전 '+', '.join(f['frame_id'] for f in matched)+'의 선택된 '+('명사화절' if kind=='decision' else '질문절')+' 문형이 대응한다. 원본이 해당 술어 범위를 보존하고 현재 하위 술어에 주어 간선이 있으므로 선택절 ccomp를 부착한다. native VX와 현재 HEAD는 보존한다.';candidates=['ccomp']
  elif kind in {'decision','causative','epistemic_sip'}:
   rule='aux_selected_control_review';why='두 사전에서 '+NAMES[kind]+' 용법과 내용/서술 보충부를 확인했다. '+('세종사전은 Q0/S0 자리도 기술하지만 원본에는 그 외적 주어/내용 기능이 표시되지 않았다. csubj와 ccomp를 어의만으로 강제하지 않는다.' if kind=='epistemic_sip' else '현재 하위 술어에 자체 주어 간선이 없으며 외부 필수 통제와 선택절의 외적 기능을 충분히 입증하지 못했다. ccomp/xcomp를 일괄 적용하지 않는다.');candidates=['csubj','ccomp'] if kind=='epistemic_sip' else ['ccomp','xcomp']
  elif kind=='contrast' or normalization:
   rule='aux_construction_review';why=(normalization+' ' if normalization else '')+'실제 사전 용법은 확인했으나 원본의 '+NAMES[kind]+' 구성과 현재 분리된 핵의 관계를 aux/ccomp로 일괄 변환하지 않는다.'
  status,label,group,_=RULES[rule]
  v=raw[sid][2][i]
  while v.parent and h not in v.parent.ids:v=v.parent
  outer=v.parent or v
  lemma_guess=comp_index.get((sid,i));whole=None
  if lemma_guess:
   es=snapshot['terms'][lemma_guess]['entries'];whole={'candidate':lemma_guess,'status':'entry_found' if es else 'no_exact_entry_in_verified_search_results','entries':[{'word_no':x['word_no'],'headword':x['headword_label'],'url':x['url']} for x in es]}
   if es:
    if lemma_guess in {'들어주다','끌어오다','가져오다'}:
     whole['context_match']='not_adopted';whole['reason']={'들어주다':'손을 들어 주다는 지지·수혜의 문맥이다. 사전 들어주다의 부탁/요구 수락 어의를 표제어 일치만으로 채택하지 않는다.','끌어오다':'관심을 끌다의 지속으로 판단한다. 사전 끌어오다의 이동·유도 어의와 구별한다.','가져오다':'회의를 가지다의 지속 문맥이다. 사전 가져오다의 이동·결과 발생 어의와 구별한다.'}[lemma_guess]
    else:whole['context_match']='compatible_lexical_entry';whole['reason']='확인한 표제어의 어의와 실제 원문 대상·결과가 양립한다. 전체 표현의 native 분석을 atomic stem으로 변경하지 않는다.'
  record={'source_sent_id':sid,'sent_id':e['sent_id'],'split':e['split'],'token_id':i,'form':e['form'],'head':h,'head_form':e['head_form'],'unit':unit,'surface_group':g if same else None,'initial_rule':e['rule'],'initial_status':e['status'],'rule':rule,'status':status,'proposed_deprel':label or '_','candidates':candidates,'reason':why,'semantic_type':kind,'semantic_name':NAMES[kind],'normalized_lemma':word,'original_lookup_lemma':e['unresolved_reassessment']['direct_dictionary'][0]['lemma'],'normalization_reason':normalization,'canonical_connector':t,'host_class':hc,'own_graph_subject':own,'stdict_references':refs,'sejong_rechecked':summarize_lookup([sj]),'selected_sejong_frames':[{'frame_id':f['frame_id'],'pattern':f['pattern']} for f in matched],'sejong_frame_correspondence':'matching_frame_present' if matched else 'entry_present_but_specific_construction_not_matched' if sj.get('entries') else sj['status'],'whole_word_lookup':whole,'original_local_projection':source_projection(outer),'constituency':e['constituency'],'propbank':e['propbank'],'text':e['text'],'HEAD_changed':False,'original_11_fields_changed':False,'new_PropBank_roles':0}
  plan.append(record);stats[status]+=1;kinds[kind]+=1;units[unit]+=1;by_word[word][kind]+=1
 assert units=={'intra_eojeol':171,'inter_eojeol':2797}
 with (work/'plan.jsonl').open('w') as f:
  for x in plan:f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
 summary={'targets':len(plan),'units':dict(units),'states':dict(stats),'new_labels':dict(collections.Counter(x['proposed_deprel'] for x in plan)),'semantic_types':dict(kinds),'by_lemma':dict(by_word),'HEAD_changed':0,'stdict_query_terms':len(snapshot['terms']),'stdict_entries':sum(len(t['entries']) for t in snapshot['terms'].values()),'all_primary_auxiliary_terms_verified':True,'all_targets_have_stdict_source':all(x['stdict_references'] for x in plan),'new_PropBank_roles':0,'scope':'2,968 initial unresolved auxiliary candidates only; not a new tokenization release'}
 write_json(work/'plan-summary.json',summary);print(json.dumps(summary,ensure_ascii=False,indent=2));return plan,summary

def prepare(result,harmonised,work):
 work.mkdir(parents=True,exist_ok=True)
 if not (work/'targets-initial.jsonl').exists():
  xs=[e for e in map(json.loads,(result/'token-decisions.jsonl').open()) if e['status']!='supported' and e['rule']=='auxiliary_functional_head'];assert len(xs)==2968
  (work/'targets-initial.jsonl').write_text(''.join(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n' for e in xs))
 if not (work/'token-boundaries/groups.jsonl').exists():
  from audit_eojeol_boundaries import audit
  audit(harmonised,result/'data',work/'token-boundaries')
 xs=list(map(json.loads,(work/'targets-initial.jsonl').open()));groups=list(map(json.loads,(work/'token-boundaries/groups.jsonl').open()));gi={(g['source_sent_id'],i):g for g in groups for i in g['token_ids']}
 rows={m['source_sent_id']:r for p in (result/'data').glob('*.conllu') for m,r in blocks(p)}
 terms=collections.Counter();comp={}
 for e in xs:
  for d in e['unresolved_reassessment']['direct_dictionary']:terms[d['lemma']]+=1
  g=gi.get((e['source_sent_id'],e['token_id']))
  if not g or e['head'] not in g['token_ids']:continue
  rr=rows[e['source_sent_id']][e['head']-1];forms=rr[2].split('+');tags=rr[4].split('+')
  cut=max((i for i,t in enumerate(tags) if t in {'VV','VJ','VX','XSV','XSJ','CO'}),default=-1)
  w=''.join(rows[e['source_sent_id']][i-1][1] for i in g['token_ids'] if i<e['head'])+''.join(forms[:cut+1])+'다'
  comp.setdefault(w,[]).append({'source_sent_id':e['source_sent_id'],'token_id':e['token_id'],'head':e['head'],'surface':g['surface']})
 write_json(work/'terms.json',dict(terms));write_json(work/'compound-candidates.json',comp)
 allterms={**terms,**{w:len(v) for w,v in comp.items()}};write_json(work/'all-terms.json',allterms)
 print(json.dumps({'targets':len(xs),'auxiliary_lemmas':len(terms),'whole_word_candidates':len(comp)},ensure_ascii=False))

def apply(result,work,plan,report):
 if json.loads((result/'summary.json').read_text()).get('auxiliary_rejudgment'):
  raise ValueError('This auxiliary reassessment has already been applied; use the independent validator.')
 bykey={(x['source_sent_id'],x['token_id']):x for x in plan};assert len(bykey)==2968
 initial=json.loads((result/'summary.json').read_text());write_json(result/'auxiliary-initial-summary.json',initial)
 initial_lines={(x['source_sent_id'],x['token_id']):x for x in map(json.loads,(work/'targets-initial.jsonl').open())}
 stage=result/'.auxiliary-rejudgment-tmp';assert not stage.exists();stage.mkdir();(stage/'data').mkdir()
 fds={n:(stage/n).open('w') for n in ['token-decisions.jsonl','review.jsonl','proposals.jsonl','dictionary-example-links.jsonl','auxiliary-rejudgment.jsonl']}
 non_target=hashlib.sha256();seen=set();counts=collections.Counter();rules=collections.Counter();labels=collections.Counter();oldlabels=collections.Counter();changes=collections.Counter();sentence_ok={};examples=collections.defaultdict(list)
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);key=e['source_sent_id'],e['token_id'];a=bykey.get(key)
  if a:
   assert e==initial_lines[key] and e['proposed_deprel']=='_' and e['rule']=='auxiliary_functional_head',('stale_target',key)
   e['initial_auxiliary_assessment']={k:e[k] for k in ['status','rule','group','reason','candidates','proposed_deprel','dictionary']}
   e['auxiliary_rejudgment']=a;e.update({k:a[k] for k in ['status','rule','reason','candidates','proposed_deprel']});e['group']=RULES[a['rule']][2];e['dictionary']=a['sejong_rechecked']
   encoded=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n';fds['auxiliary-rejudgment.jsonl'].write(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n');seen.add(key)
   x={k:e[k] for k in ['source_sent_id','sent_id','token_id','form','head','head_form','original_deprel','proposed_deprel','candidates','status','rule','reason','constituency','dictionary','dictionary_case_bindings','propbank','text','auxiliary_rejudgment']}
   pool=examples[e['rule']];pool.append(x);pool.sort(key=lambda x:(len(x['text']),x['source_sent_id'],x['token_id']));del pool[5:]
  else:encoded=line;non_target.update(line.encode())
  fds['token-decisions.jsonl'].write(encoded);fds['proposals.jsonl' if e['status']=='supported' else 'review.jsonl'].write(encoded)
  counts['tokens']+=1;counts[e['status']]+=1;rules[e['rule']]+=1;oldlabels[e['original_deprel']]+=1
  if e['status']=='supported':labels[e['proposed_deprel']]+=1;changes['label_retained' if e['proposed_deprel']==e['original_deprel'] else 'label_changed']+=1
  sentence_ok[e['source_sent_id']]=sentence_ok.get(e['source_sent_id'],True) and e['status']=='supported'
 assert seen==set(bykey)
 for line in (result/'dictionary-example-links.jsonl').open():
  x=json.loads(line);key=x['source_sent_id'],x['token_id'];a=bykey.get(key)
  if a:
   x['initial_auxiliary_dictionary_link']={k:x[k] for k in ['status','proposed_deprel','dictionary']}
   x.update({k:a[k] for k in ['status','proposed_deprel','candidates','reason']});x['auxiliary_rejudgment']=a;x['dictionary']=a['sejong_rechecked'];x['argument_span']=a['constituency']['original_penn']['span']
   line=json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n'
  fds['dictionary-example-links.jsonl'].write(line)
 for f in fds.values():f.close()
 actual_changes=0
 for p in sorted((result/'data').glob('*.conllu')):
  sid=None;out=[]
  for line in p.read_text().splitlines(keepends=True):
   if line.startswith('# source_sent_id = '):sid=line.strip().split(' = ',1)[1]
   if line.strip() and not line.startswith('#'):
    fields=line.rstrip('\n').split('\t');a=bykey.get((sid,int(fields[0])))
    if a:
     assert len(fields)==12 and int(fields[10])==a['head'] and fields[11]=='_'
     actual_changes+=a['proposed_deprel']!='_';fields[11]=a['proposed_deprel'];line='\t'.join(fields)+'\n'
   out.append(line)
  (stage/'data'/p.name).write_text(''.join(out));counts['files']+=1
 counts['sentences']=len(sentence_ok)
 assert actual_changes==report['states']['supported']
 specs=[dict(r,tokens=rules[r['id']]) for r in initial['rules']]
 specs +=[{'id':k,'status':v[0],'label':v[1],'group':v[2],'reason':v[3],'tokens':rules[k]} for k,v in RULES.items()]
 summary={**initial,'counts':dict(counts),'rules':specs,'supported_labels':dict(labels),'original_labels':dict(oldlabels),'supported_vs_original':dict(changes),'sentence_status':dict(collections.Counter('fully_supported' if v else 'has_review' for v in sentence_ok.values())),'auxiliary_rejudgment':report}
 for name in fds:(stage/name).replace(result/name)
 for p in (stage/'data').glob('*.conllu'):p.replace(result/'data'/p.name)
 write_json(result/'summary.json',summary)
 oldexamples=json.loads((result/'examples.json').read_text());oldexamples.update(examples);write_json(result/'examples.json',oldexamples)
 export_review_tables(result,summary)
 report['current_counts']=dict(counts);report['validation']={'non_target_decisions':initial['counts']['tokens']-len(plan),'non_target_decision_digest':non_target.hexdigest(),'changed_proposal_values':actual_changes,'HEAD_changed':0,'all_first_11_fields_preserved':True,'new_PropBank_roles':0,'native_morphology_unchanged':True}
 reps={}
 for kind in NAMES:
  cases=[x for x in plan if x['semantic_type']==kind]
  if cases:reps[kind]=sorted(cases,key=lambda x:(len(x['text']),x['source_sent_id'],x['token_id']))[:2]
 report['representatives']=reps;report['supported_cases']=[x for x in plan if x['status']=='supported']
 report['type_counts']=dict(collections.Counter(x['rule'] for x in plan));report['by_unit']={u:dict(collections.Counter(x['status'] for x in plan if x['unit']==u)) for u in ['intra_eojeol','inter_eojeol']}
 write_json(result/'auxiliary-rejudgment-summary.json',report)
 with (result/'auxiliary-rejudgment.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['source_sent_id','split','token_id','form','head','head_form','unit','semantic_type','status','proposed_deprel','stdict_entries','sejong_frames','reason','text'])
  for x in plan:w.writerow([x['source_sent_id'],x['split'],x['token_id'],x['form'],x['head'],x['head_form'],x['unit'],x['semantic_name'],x['status'],x['proposed_deprel'],','.join(map(str,sorted({r['word_no'] for r in x['stdict_references']}))),','.join(f['frame_id'] for f in x['selected_sejong_frames']),x['reason'],x['text']])
 shutil.rmtree(stage)
 print(json.dumps({'applied_labels':actual_changes,'target_records_updated':len(plan),'HEAD_changed':0,'current_counts':dict(counts)},ensure_ascii=False,indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['source','result','harmonised','propbank','dictionary','work']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--prepare',action='store_true');p.add_argument('--apply',action='store_true');a=p.parse_args()
 if a.prepare:prepare(a.result,a.harmonised,a.work)
 elif a.apply and json.loads((a.result/'summary.json').read_text()).get('auxiliary_rejudgment'):
  print('The frozen auxiliary reassessment has already been applied; run the independent validators.')
 else:
  plan,report=make_plan(a.source,a.result,a.harmonised,a.propbank,a.dictionary,a.work)
  if a.apply:apply(a.result,a.work,plan,report)
