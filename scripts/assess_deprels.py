#!/usr/bin/env python3
"""Assess Penn DEPREL on frozen revised HEADs; preserve all eleven input fields.

This is an evidence-based proposal, not independent gold annotation. Unresolved
labels remain '_' with explicit candidates and reasons, never a hidden 'dep'.
"""
from __future__ import annotations
import argparse,collections,csv,hashlib,json,re
from pathlib import Path
from urllib.parse import unquote
from corpus_io import blocks
from revise_penn_dependency_heads import (Dictionary,align_pb,raw_tree,tree_from_rows,
    lexical_inventory,category,function,depth,unique_span_head,validate)

NOMINAL={'NOUN','PROPN','PRON','NUM'}
PREDICATE={'VERB','ADJ','AUX'}
STATES={'supported':'근거 일치','context_review':'문맥·구조 검토','policy_review':'표기 원칙 결정'}
# Roleset ARG numbers are never converted directly to dependency relations.
RULES={
 'root':('supported','root','문장 루트','현재 HEAD=0인 문장 대표 핵이다.'),
 'punct':('supported','punct','문장부호','현재 구문 범위에 연결된 실제 문장부호이다.'),
 'auxiliary_functional_head':('policy_review',None,'보조용언 기능핵 내부','기능핵이 본용언을 지배한다. aux의 기능어 의존소 정의를 뒤집어 붙일 수 없으며 xcomp도 필수 주어 통제의 근거 없이 확정하지 않는다.'),
 'quotation_functional_head':('policy_review',None,'인용 기능핵 내부','표지가 내부 핵을 지배한다. mark를 내용 술어에 그대로 붙이는 것은 공개 정의와 맞지 않아 내부 간선의 표기 원칙이 필요하다.'),
 'nominal_subject':('supported','nsubj','명사구 주어','현행 구구조의 명사구 주어가 현재 술어에 연결된다. 은/는이나 PropBank A0만으로 판정하지 않는다.'),
 'clausal_subject':('supported','csubj','절 주어','현행 구구조의 주어절이다. 말단 UPOS가 NOUN이어도 절 내부 구조를 기준으로 구별한다.'),
 'nominal_object':('supported','obj','명사구 목적어','현행 구구조의 명사구 목적어가 해당 술어에 연결된다.'),
 'oblique':('supported','obl','사격 명사구·명사구 부가어','술어에 붙는 명사구의 선택된 사격 논항 또는 부가어이다. 기본 obl에 논항과 부가어를 포함한다.'),
 'recipient':('supported','iobj','수신자','수여·소통 문형의 인간 GOL 수신자, 다른 목적어/내용절, 원본 범위와 기존 의미역이 함께 확인된다.'),
 'recipient_review':('context_review',None,'수신자·도착점·경험자','에게/한테의 격만으로 obj·iobj·obl을 구별하지 않는다. 실제 수령·전달 관계와 다른 목적어 실현을 확인해야 한다.'),
 'clausal_complement':('supported','ccomp','독립 서술의 선택된 보문','선택된 절 범위와 내부 주어 또는 종결형 서술이 확인된다.'),
 'control_review':('context_review',None,'보문과 필수 통제','보충부는 확인되지만 내포 주어의 필수 통제 여부가 확정되지 않아 ccomp와 xcomp를 구별해야 한다.'),
 'nominal_predicative_complement':('context_review',None,'명사 서술 보충어','선택된 명사 보충어의 사격 논항과 이차 서술을 구별해야 한다. NP-COMP만으로 xcomp를 확정하지 않는다.'),
 'adnominal_clause':('supported','acl','명사 수식절','명사류를 수식하는 절 범위와 관형형이 확인된다. 관계절 공지시가 확인되지 않으면 기본 acl만 제시한다.'),
 'relative_clause':('supported','acl:relcl','원본·의미역으로 확인한 관계절','명사 수식절과 선행 명사의 내부 논항 대응이 기존 PropBank 및 원본 범위에서 함께 확인된다.'),
 'adjectival_modifier':('supported','amod','형용사 수식','현행 ADJP가 명사류를 수식하고 자체 주어절을 이루지 않는다.'),
 'adverbial_modifier':('supported','advmod','비절 부사 수식','현행 ADVP의 비절 부사 표현이 실제 수식 대상에 붙는다.'),
 'adverbial_clause':('supported','advcl','부가절','선택된 논항절과 구별되는 부가절 범위가 원본·현행 구조에서 확인된다.'),
 'genitive_modifier':('supported','nmod','명사류의 관형 수식','의로 표시된 명사류 수식이 같은 명사구 내부의 명사류 핵에 연결된다.'),
 'nominal_modifier':('supported','nmod','구를 이루는 명사 수식','원본과 현행 구조가 명사류 수식구를 보존하며 술어의 논항이 아니다.'),
 'numeral_modifier':('supported','nummod','명사의 수량 수식','수 표현이 명사류의 수량을 나타내며 현재 명사구 안의 명사류 핵에 연결된다.'),
 'determiner':('supported','det','명사 한정','실제 한정사가 명사구의 명사류 핵을 한정한다.'),
 'coordinator':('supported','cc','대등 접속어','접속어와 그것이 도입하는 접속항 및 현재 HEAD가 확인된다.'),
 'conjunct':('supported','conj','대등접속 성분','원본·통합 구구조로 확인한 접속항 경로이다. 마지막 접속항 핵과 기존 내부 사슬을 우선한다.'),
 'nominal_compound':('supported','compound','일반명사 결합','기존 compound 분석과 원본·현행 명사구의 비격 일반명사 결합이 일치한다. 고유명사·동격·격 명사구는 제외한다.'),
 'nominal_structure_review':('context_review',None,'명사 결합·이름·동격','명사구 내부 연결은 확인되지만 compound·nmod·flat·appos의 어휘적·동일지시 조건을 구별해야 한다.'),
 'flat_head_policy':('policy_review',None,'무핵 표현의 대표 선정','원본 flat의 첫 요소 핵 조건이 현재 HEAD와 맞지 않는다. 현재 HEAD는 유지하고 이 구성의 표기 원칙을 정한다.'),
 'fixed_expression_review':('context_review',None,'의존명사·고정 표현','수·것·뿐 등의 실제 명사 핵과 문법화된 기능 표현을 구별해야 한다. 표면 연쇄나 기존 fixed만으로 확정하지 않는다.'),
 'separated_case':('supported','case','분리된 격·화제 표지','순수 조사 토큰이 해당 명사류에 연결된다. 인용·명명 표지와 단어 파편은 제외한다.'),
 'separated_marker':('supported','mark','분리된 어말 표지','순수 종결·연결 어미 토큰이 내용 술어에 종속되어 공개 mark 정의와 핵 방향이 일치한다.'),
 'separated_copula':('supported','cop','분리된 계사','계사와 종결어미만으로 된 토큰이 명사류 술어에 종속되어 공개 cop 정의와 핵 방향이 일치한다.'),
 'vocative':('supported','vocative','호격','현행 NP-VOC의 호격 기능과 현재 외부 연결을 확인한다.'),
 'discourse':('supported','discourse','감탄·응답 표현','INTJ 표현이 명제의 논항이 아닌 담화 성분으로 관련 발화에 연결된다.'),
 'abbreviation_apposition':('supported','appos','괄호 약어의 동격','원본 appos와 PRN, 한 성분의 대문자 약어, 바로 앞 명칭을 HEAD로 하는 괄호 범위가 일치한다.'),
 'light_verb_review':('context_review',None,'경동사와 술어명사','원본의 경동사 표시가 있다. 일반 목적어·사격 논항과 compound:lvc의 비지시적 술어명사 관계를 사전 문형·문맥으로 구별해야 한다.'),
 'function_word_review':('context_review',None,'분리 기능어','분리된 조사·어미·계사의 기능과 범위를 확인해야 한다. 경계 뒤 기능어라는 이유만으로 goeswith를 사용하지 않는다.'),
 'ellipsis_review':('context_review',None,'생략·단편·삽입','원본의 생략·잔여 성분·삽입 범위에 따라 orphan·parataxis·일반 관계를 구별해야 한다.'),
 'scope_review':('context_review',None,'범위·기능 재검토','현재 HEAD를 유지하면서 원본·현행 구성 범위와 어휘 기능을 추가 대조해야 한다.'),
}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_json(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def finite(a):return any(t.startswith('EF') for t in a['xpos'].split('+'))
def nominalized(a):return any(t in {'ENM','ETN','etn'} for t in a['xpos'].split('+'))
def adnominal(a):return any(t in {'EAN','PAN','ETM','etm'} for t in a['xpos'].split('+'))
def case_forms(a):
 return [unquote(f) for f,t in zip(a['lemma'].split('+'),a['xpos'].split('+')) if t.startswith(('P','J'))]
def is_preterminal(n):return len(n.children)==1 and n.children[0].label.startswith('@')

def grammatical_function(n):
 return 'VOC' if 'VOC' in n.label.split('-')[1:] else function(n)

def context(dep,head,witness,heads,analysis):
 if not head:return None
 root,nodes,leaves=witness
 v=leaves.get(dep)
 if v is None:return None
 child=v;path=[]
 while child.parent and head not in child.parent.ids:
  child=child.parent;path.append(child)
 parent=child.parent
 if parent is None:return None
 if child not in path:path.append(child)
 branch=child
 # Functions on the entire containing phrase are not functions of its modifier.
 marked=[n for n in path if grammatical_function(n) and unique_span_head(n.ids,heads,analysis)==dep]
 role=marked[-1] if marked else None
 return {'branch':branch.label,'branch_category':category(branch),'span':list(branch.ids),
         'function':grammatical_function(role) if role else None,'function_category':role.label if role else None,
         'function_span':list(role.ids) if role else [],'parent':parent.label,
         'parent_category':category(parent),'parent_span':list(parent.ids),
         'branch_is_preterminal':is_preterminal(branch),
         'source_light_verb':any('LV' in n.label.split('-')[1:] for n in path),
         'unique_scope_head':unique_span_head(branch.ids,heads,analysis)==dep,
         'own_overt_subject':any(category(n)=='S' and dep in n.ids and set(n.ids)<=set(branch.ids) and
             any(function(c)=='SBJ' and c.ids for c in n.children) for n in nodes),
         'contains_clause':any(category(n)=='S' and set(n.ids)<=set(branch.ids) and dep in n.ids for n in nodes)}

def summarize_lookup(xs):
 return [{'lemma':x.get('lemma'),'status':x['status'],
          'entry_ids':[e['entry_id'] for e in x.get('entries',[])],
          'candidate_frame_ids':[f['frame_id'] for f in x.get('frames',[])],
          'example_frames':[{'frame_id':f['frame_id'],'pattern':f['pattern'],'sem_class':f['sem_class']} for f in x.get('frames',[])[:2]],
          'sense_status':'candidate_not_uniquely_assigned'} for x in xs]

def frame_case_evidence(xs,forms):
 result=[]
 aliases={'가':'이','를':'을','께':'에게','한테':'에게','으로':'로'}
 observed={aliases.get(x,x) for x in forms}
 for x in xs:
  for f in x.get('frames',[]):
   for variable,expression in re.findall(r'([A-Za-z]+)=(.*?)(?=\s+[A-Za-z]+=|\s+[VA](?:aux)?(?:\s|$)|$)',f['pattern']):
    endings=set(re.findall(r'-([가-힣]+(?:\|[가-힣]+)*)',expression))
    endings={aliases.get(t,t) for z in endings for t in z.split('|')}
    if not observed&endings:continue
    for a in f.get('arguments',[]):
     if a['variable']!=variable:continue
     result.append({'frame_id':f['frame_id'],'pattern':f['pattern'],'sem_class':f['sem_class'],
                    'variable':variable,'role':a['role'],'selection':a['selection'],'matching_cases':sorted(observed&endings)})
 return result

def export_review_tables(out,summary):
 columns=['source_sent_id','sent_id','source_file','split','token_id','form','head','head_form','original_deprel','status','group','candidates','reason','dictionary_lemmas','frame_ids','propbank_roles','text']
 with (out/'review.csv').open('w',newline='',encoding='utf-8-sig') as handle:
  writer=csv.DictWriter(handle,fieldnames=columns);writer.writeheader();n=0
  for line in (out/'review.jsonl').open():
   e=json.loads(line);v={k:e.get(k,'') for k in columns}
   v['candidates']=' | '.join(e['candidates'])
   v['dictionary_lemmas']=' | '.join(str(d['lemma']) for d in e['dictionary'])
   v['frame_ids']=' | '.join(dict.fromkeys(i for d in e['dictionary'] for i in d['candidate_frame_ids']))
   v['propbank_roles']=' | '.join(p['roleset']+':'+p['role'] for p in e['propbank'])
   writer.writerow(v);n+=1
 assert n==summary['counts']['context_review']+summary['counts']['policy_review']
 with (out/'relation-summary.csv').open('w',newline='',encoding='utf-8-sig') as handle:
  writer=csv.writer(handle);writer.writerow(['status','type','relation','tokens','reason'])
  for x in summary['rules']:
   if x['tokens']:writer.writerow([x['status'],x['group'],x['label'] or '_',x['tokens'],x['reason']])


def assess(result,harm,pb,lexicon,guide,out):
 assert json.loads((result/'validation.json').read_text())['passed']
 out.mkdir(parents=True,exist_ok=True);data=out/'data';data.mkdir(exist_ok=True)
 inventory=json.loads((guide/'relations.json').read_text());allowed={x['label'] for x in inventory};assert len(allowed)==66
 dictionary=Dictionary(lexicon)
 hindex={h['source_sent_id']:(h,r) for split in ['train','dev','test'] for h,r in blocks(harm/(split+'.conll9'))}
 pbindex={h['source_sent_id']:(h,r) for p in (pb/'annotations/penn').glob('*.utf8') for h,r in blocks(p)}
 evidence={e['source_sent_id']:e for e in map(json.loads,(result/'sentence-evidence.jsonl').open())}
 stats=collections.Counter();labels=collections.Counter();old_labels=collections.Counter();changes=collections.Counter();rule_counts=collections.Counter();examples=collections.defaultdict(list);sentence_states=collections.Counter();original_fingerprints={p.name:sha(p) for p in (result/'data').glob('*.conllu')}
 fdec=(out/'token-decisions.jsonl').open('w');fprop=(out/'proposals.jsonl').open('w');frev=(out/'review.jsonl').open('w');flinks=(out/'dictionary-example-links.jsonl').open('w')
 for path in sorted((result/'data').glob('*.conllu')):
  output=[]
  for meta,rows in blocks(path):
   sid=meta['source_sent_id'];e=evidence[sid];heads={int(r[0]):int(r[10]) for r in rows}
   assert not validate(heads,len(rows))
   hm,hr=hindex.get(sid,({},None));pm,pr=pbindex.get(sid,({},[]));assert pr
   mapping,miss,discrepancies=align_pb(pr,rows);assert not miss
   witnesses={'original_penn':raw_tree(pr,mapping,len(rows))}
   if hr:witnesses['harmonised']=tree_from_rows(hr)
   analysis={i:{'lemma':r[2],'xpos':r[4],'upos':r[3]} for i,r in enumerate(rows,1)}
   if hr:analysis={i:{'lemma':r[2],'xpos':r[3],'upos':r[4]} for i,r in enumerate(hr,1)}
   # Dictionary lookup precedes role selection for every predicate, including
   # unannotated targets. Copular homographs are recorded but not used as frames.
   lexical,auxiliary,lookups=lexical_inventory(analysis,witnesses,dictionary)
   copular={i for i,a in analysis.items() if 'CO' in a['xpos'].split('+')}
   usable={i:[x for x in xs if not(i in copular and x.get('lemma')=='이다')] for i,xs in lookups.items()}
   contexts={i:{k:context(i,heads[i],w,heads,analysis) for k,w in witnesses.items()} for i in heads}
   aux_edges={(a,b) for a,b in e['auxiliary_groups']}
   quote_inner={};quote_markers={}
   for q in e['quotation_scopes']:
    for m in q['markers']:
     quote_inner[(q['final_predicate'],m['token_id'])]=m
     quote_markers[m['token_id']]=m
   coords=e['conjunction_groups'];coord_edges=set()
   def aux_representative(i):
    seen=set()
    while (i,heads[i]) in aux_edges and i not in seen:
     seen.add(i);i=heads[i]
    return i
   auxiliary_external_labels={}
   for start,_ in aux_edges:
    representative=aux_representative(start)
    if int(rows[start-1][6]) not in {a for a,b in aux_edges}|{b for a,b in aux_edges}:
     auxiliary_external_labels[representative]=rows[start-1][7]
   for g in coords:
    group=set(g)|{aux_representative(i) for i in g}
    for a in group:
     if heads[a] in group:coord_edges.add((a,heads[a]))
   roles_by_dep=collections.defaultdict(list);relative_edges=set()
   for role in e['propbank_roles']:
    for i in {role.get('argument_head'),role.get('original_argument_head')} - {None}:
     if heads.get(i)==role['lexical_predicate'] and not role['label'].startswith('R-'):
      roles_by_dep[i].append(role)
    if role['decision']=='relative_antecedent_no_basic_inverse_arc':
     antecedent=role.get('argument_head') or role.get('original_argument_head')
     if antecedent:relative_edges.add((role['lexical_predicate'],antecedent))
   decisions=[]
   def pred(i):return i in lexical or i in auxiliary or analysis[i]['upos'] in PREDICATE or i in copular
   def noun(i):return analysis[i]['upos'] in NOMINAL or i in copular
   def nominal_host(i):return noun(i) and (not pred(i) or i in copular)
   for row in rows:
    i=int(row[0]);h=heads[i];a=analysis[i];state=rule=label=None;candidates=[]
    ctx=contexts[i];c=ctx.get('harmonised') or ctx['original_penn'];orig=ctx['original_penn'];role=c.get('function') if c else None
    fcat=(c.get('function_category') or '').split('-')[0] if c else None
    bcat=c.get('branch_category') if c else None;parent=c.get('parent_category') if c else None
    effective_old_label=auxiliary_external_labels.get(i,row[7])
    forms=case_forms(a);pf=frame_case_evidence(usable.get(h,[]),forms) if h else []
    source_roles=roles_by_dep.get(i,[])
    def choose(key,opts=()):
     return key,list(opts)
    if h==0:rule,candidates=choose('root')
    elif a['upos']=='PUNCT' and not pred(i):rule,candidates=choose('punct')
    elif (i,h) in aux_edges:rule,candidates=choose('auxiliary_functional_head')
    elif (i,h) in quote_inner:rule,candidates=choose('quotation_functional_head')
    elif (i,h) in coord_edges:rule,candidates=choose('conjunct')
    elif i in quote_markers:
     m=quote_markers[i];kind=m.get('predicate_kind');sel=m.get('external_selection',{}).get('harmonised') or m.get('external_selection',{}).get('original_penn') or {}
     branch=sel.get('quotation_branch','')
     if kind=='nominal_name':rule,candidates=choose('nominal_modifier')
     elif kind=='nominal_complement':rule,candidates=choose('nominal_predicative_complement',['xcomp','obl'])
     elif kind in {'verbal_finite','copular_nominal','source_supported_predication'} and branch.split('-')[0]=='S':rule,candidates=choose('clausal_complement')
     else:rule,candidates=choose('control_review',['ccomp','xcomp'])
    elif orig and orig.get('source_light_verb') and role in {'OBJ','COMP','SBJ'}:
     rule,candidates=choose('light_verb_review',['compound:lvc','obj','obl'])
    elif role=='VOC' and c['unique_scope_head']:rule,candidates=choose('vocative')
    elif a['upos']=='INTJ' and c['unique_scope_head'] and bcat in {'INTJ'}:rule,candidates=choose('discourse')
    elif role=='SBJ' and c['unique_scope_head']:
     if fcat=='S':rule,candidates=choose('clausal_subject')
     elif fcat=='NP':rule,candidates=choose('nominal_subject')
    elif role=='OBJ' and c['unique_scope_head']:
     if fcat=='NP':rule,candidates=choose('nominal_object')
     elif fcat=='S':
      rule,candidates=choose('clausal_complement') if (c['own_overt_subject'] or finite(a)) else choose('control_review',['ccomp','xcomp'])
    elif role=='COMP' and c['unique_scope_head']:
     if fcat=='S':rule,candidates=choose('clausal_complement') if (c['own_overt_subject'] or finite(a)) else choose('control_review',['ccomp','xcomp'])
     elif fcat in {'NP','PP'}:
      dat=any(x in forms for x in {'에게','한테','께'})
      human_goal=[x for x in pf if x['role']=='GOL' and '인간' in (x['selection'] or '')]
      other_objects=[j for j,z in contexts.items() if j!=i and heads[j]==h and (z.get('harmonised') or z['original_penn'] or {}).get('function') in {'OBJ','COMP'} and (z.get('harmonised') or z['original_penn'] or {}).get('function_category','').startswith('S-') or j!=i and heads[j]==h and (z.get('harmonised') or z['original_penn'] or {}).get('function')=='OBJ']
      if dat and human_goal and other_objects and any(x['sem_class'] in {'수여행위','소통행위'} for x in human_goal) and any(x['label'].startswith('A') and not x['label'].startswith('AM-') for x in source_roles):rule,candidates=choose('recipient')
      elif dat:rule,candidates=choose('recipient_review',['iobj','obl'] if other_objects else ['obj','obl'])
      elif forms and noun(i):rule,candidates=choose('oblique')
      else:rule,candidates=choose('nominal_predicative_complement',['xcomp','obl'])
    elif role=='ADV' and c['unique_scope_head'] and fcat in {'NP','PP'} and noun(i) and pred(h):
     rule,candidates=choose('oblique')
    if rule is None:
     if bcat=='S' and c['unique_scope_head'] and nominal_host(h) and adnominal(a):
      rule,candidates=choose('relative_clause' if (i,h) in relative_edges else 'adnominal_clause')
     elif bcat=='ADJP' and c['unique_scope_head'] and nominal_host(h) and adnominal(a) and not c['contains_clause']:
      rule,candidates=choose('adjectival_modifier')
     elif a['upos']=='ADJ' and nominal_host(h) and adnominal(a) and not c['contains_clause'] and bcat in {'ADJP','ADJ'}:
      rule,candidates=choose('adjectival_modifier')
     elif a['upos']=='DET' and noun(h) and parent=='NP' and not forms:rule,candidates=choose('determiner')
     elif a['upos']=='NUM' and noun(h) and parent=='NP' and not forms:rule,candidates=choose('numeral_modifier')
     elif a['upos'] in {'ADV','CCONJ','SCONJ','ADJ'} and bcat in {'ADVP','ADV'} and not c['contains_clause']:rule,candidates=choose('adverbial_modifier')
     elif a['upos']=='CCONJ' and h>i and any(h in g and any(j<i for j in g) for g in coords):rule,candidates=choose('coordinator')
     elif noun(i) and nominal_host(h) and parent=='NP':
      if '의' in forms:rule,candidates=choose('genitive_modifier')
      elif row[7]=='compound' and a['upos']=='NOUN' and analysis[h]['upos']=='NOUN' and not forms and not pred(i) and not any(t in {'NPR','NNX','FW'} for t in a['xpos'].split('+')):
       rule,candidates=choose('nominal_compound')
      elif row[7]=='nmod' and bcat=='NP':rule,candidates=choose('nominal_modifier')
      elif row[7]=='flat' and h>i:rule,candidates=choose('flat_head_policy',['compound','nmod','appos'])
      else:rule,candidates=choose('nominal_structure_review',['compound','nmod','flat','appos'])
     elif bcat in {'S','VP','ADJP','ADVP'} and c['unique_scope_head'] and pred(i) and pred(h) and role not in {'SBJ','OBJ','COMP'} and effective_old_label=='advcl' and not any(z['label'] in {'A0','A1','A2','A3','A4','A5'} for z in source_roles):rule,candidates=choose('adverbial_clause')
     elif row[7] in {'fixed','aux'} and any(unquote(x) in {'수','것','뿐','바','듯','터','만'} for x in a['lemma'].split('+')):rule,candidates=choose('fixed_expression_review',['fixed','compound','nmod'])
     elif set(a['xpos'].split('+'))<={'PCA','PAU'} and set(unquote(x) for x in a['lemma'].split('+'))<={'이','가','을','를','에','에서','에게','한테','께','께서','으로','로','와','과','의','은','는'} and nominal_host(h) and parent=='NP':rule,candidates=choose('separated_case')
     elif set(a['xpos'].split('+'))<={'EFN','ECS'} and pred(h):rule,candidates=choose('separated_marker')
     elif 'CO' in a['xpos'].split('+') and set(a['xpos'].split('+'))<={'CO','EFN'} and nominal_host(h):rule,candidates=choose('separated_copula')
     elif row[7] in {'goeswith','case','mark','cop'} or a['upos'] in {'ADP','PART'}:rule,candidates=choose('function_word_review',['case','mark','cop','goeswith'])
     elif row[7]=='appos' and bcat=='PRN' and c['unique_scope_head'] and re.fullmatch(r'[A-Z][A-Z0-9-]{1,9}',row[1]) and c['span'][0]==h+1 and rows[c['span'][0]-1][1] in {'(','-LRB-'} and rows[c['span'][-1]-1][1] in {')','-RRB-'} and len([j for j in c['span'] if analysis[j]['upos'] not in {'PUNCT','SYM'}])==1:
      rule,candidates=choose('abbreviation_apposition')
     elif row[7] in {'orphan','parataxis','appos'} or parent in {'PRN','LST'}:rule,candidates=choose('ellipsis_review',['orphan','parataxis','appos'])
     elif row[7]=='flat':rule,candidates=choose('flat_head_policy' if h>i else 'nominal_structure_review',['flat','compound','nmod'])
     elif row[7] in {'ccomp','xcomp'}:rule,candidates=choose('control_review',['ccomp','xcomp'])
     else:rule,candidates=choose('scope_review',[row[7]] if row[7] not in {'root','aux','dep','goeswith'} else [])
    state,label,group,reason=RULES[rule]
    if label:candidates=[label]
    assert set(candidates)<=allowed
    dictionary_evidence=summarize_lookup(usable.get(h,[])) if h else []
    event={'source_sent_id':sid,'sent_id':meta['sent_id'],'source_file':path.name,'split':meta['split'],'dataset_group':meta['dataset_group'],
     'token_id':i,'form':row[1],'head':h,'head_form':rows[h-1][1] if h else 'ROOT','original_deprel':row[7],
     'proposed_deprel':label or '_','status':state,'rule':rule,'group':group,'reason':reason,'candidates':candidates,
     'constituency':ctx,'dictionary':dictionary_evidence,'dictionary_case_bindings':pf,
     'effective_original_external_label':effective_old_label,
     'considered_existing_labels':['aux','xcomp','ccomp'] if rule=='auxiliary_functional_head' else ['mark','ccomp','nmod'] if rule=='quotation_functional_head' else candidates,
     'propbank':[{'annotation_id':x['annotation_id'],'roleset':x['roleset'],'role':x['label'],'lexical_predicate':x['lexical_predicate'],'span':x['argument_tokens'],'decision':x['decision']} for x in source_roles],
     'native_analysis':a,'head_native_analysis':analysis[h] if h else None,
     'predicate_lookup_status':'grammatical_copula_lexical_homographs_excluded' if h in copular else 'available' if dictionary_evidence else 'not_a_recovered_lexical_predicate',
     'text':meta['text']}
    fdec.write(json.dumps(event,ensure_ascii=False,separators=(',',':'))+'\n')
    if state=='supported':
     fprop.write(json.dumps(event,ensure_ascii=False,separators=(',',':'))+'\n');labels[label]+=1;changes['label_changed' if label!=row[7] else 'label_retained']+=1
    else:frev.write(json.dumps(event,ensure_ascii=False,separators=(',',':'))+'\n')
    if dictionary_evidence:
     flinks.write(json.dumps({k:event[k] for k in ['source_sent_id','sent_id','source_file','split','token_id','form','head','status','proposed_deprel','candidates','dictionary','dictionary_case_bindings','propbank']},ensure_ascii=False,separators=(',',':'))+'\n')
    stats[state]+=1;stats['tokens']+=1;old_labels[row[7]]+=1;rule_counts[rule]+=1;decisions.append(event)
    # Keep short representative sentences; include all explicitly reviewed anchors later.
    pool=examples[rule];pool.append({'source_sent_id':sid,'sent_id':meta['sent_id'],'token_id':i,'tokens_in_sentence':len(rows),'text':meta['text'],'head':h,'head_form':event['head_form'],'form':row[1],'original_deprel':row[7],'proposed_deprel':label or '_','candidates':candidates,'status':state,'rule':rule,'reason':reason,'constituency':ctx,'dictionary':dictionary_evidence,'dictionary_case_bindings':pf,'propbank':event['propbank']})
    pool.sort(key=lambda x:(x['tokens_in_sentence'],x['source_sent_id'],x['token_id']));del pool[5:]
   sentence_states['fully_supported' if all(x['status']=='supported' for x in decisions) else 'has_review']+=1
   for k,v in meta.items():output.append('# '+k+' = '+(v+' DEPREL_PROPOSED' if k=='columns' else v))
   output += ['# deprel_assessment = supported_proposals_and_explicit_review; frozen_HEAD_REVISED; original_DEPREL_preserved', '# assessment_column_12 = DEPREL_PROPOSED; underscore means unresolved; see token-decisions.jsonl']
   for row,d in zip(rows,decisions):output.append('\t'.join(row+[d['proposed_deprel']]))
   output.append('');stats['sentences']+=1
  (data/path.name).write_text('\n'.join(output)+'\n');stats['files']+=1
 for f in [fdec,fprop,frev,flinks]:f.close()
 assert stats['tokens']==sum(labels.values())+stats['context_review']+stats['policy_review']
 assert original_fingerprints=={p.name:sha(p) for p in (result/'data').glob('*.conllu')}
 report={'status':'evidence_based_assessment_not_independent_gold','scope':'Penn Korean only; existing final HEAD has priority; public UD guide unchanged.',
  'counts':dict(stats),'sentence_status':dict(sentence_states),'supported_labels':dict(labels),'supported_vs_original':dict(changes),'original_labels':dict(old_labels),
  'rules':[{'id':k,'status':v[0],'label':v[1],'group':v[2],'reason':v[3],'tokens':rule_counts[k]} for k,v in RULES.items()],
  'guide_inventory':inventory,'input_fingerprints':original_fingerprints,'input_head_validation_passed':True,
  'output_columns':12,'original_11_columns_preserved':True,'original_headers_preserved_except_columns_extension':True,'HEAD_REVISED_unchanged':True,
  'unknown_label':'_','extended_dependency_DEPS':'preserved_as_original_not_relabelled',
  'subtype_policy':'Only supported subtypes are assigned. Base labels do not imply subtype distinctions are resolved. Passive subjects use nsubj per the guide Korean application.',
  'dictionary_sense_policy':'Frame candidates and structural role agreement are distinct from a uniquely resolved dictionary sense.'}
 write_json(out/'summary.json',report);write_json(out/'examples.json',dict(examples));export_review_tables(out,report)
 print(json.dumps({k:report[k] for k in ['counts','supported_labels','supported_vs_original','sentence_status']},ensure_ascii=False,indent=2))
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['result','harmonised','propbank','dictionary','guide','out']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();assess(a.result,a.harmonised,a.propbank,a.dictionary,a.guide,a.out)
