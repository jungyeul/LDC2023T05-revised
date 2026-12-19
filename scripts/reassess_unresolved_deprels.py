#!/usr/bin/env python3
"""Reassess unresolved Penn relations using dictionary, source trees and existing SRL.

The initial confirmed decisions and all eleven frozen corpus fields are immutable.
Run --dry-run to inspect decisions without updating the corpus.
"""
from __future__ import annotations
import argparse,collections,csv,hashlib,itertools,json,re,shutil
from pathlib import Path
from urllib.parse import unquote
from corpus_io import blocks
from assess_deprels import summarize_lookup,frame_case_evidence,export_review_tables,write_json,case_forms,adnominal,finite,nominalized
from revise_penn_dependency_heads import Dictionary,lexical_inventory,raw_tree,tree_from_rows,align_pb,category,function,depth,unique_span_head

ROOT=Path(__file__).resolve().parents[1]
RESOLUTIONS={
 'nominal_modifier_audit':('nmod','원본 명사구 내부의 명사 수식','원본의 명사 수식 범위와 현재 명사류 핵을 확인했다. 무표지 고유명사·단위 명사 수식을 복합어 또는 동격으로 일괄 처리하지 않는다.'),
 'nominal_compound_audit':('compound','원본으로 확인한 복합 명사','무표지 일반명사 결합과 원래 compound, 원본의 같은 명사구 범위가 일치한다. 고유명사·실제 격 성분·접속·주어/목적어는 제외한다.'),
 'name_flat_audit':('flat','띄어 쓴 이름·호칭','원본과 형태 정보가 이름·호칭의 비구조적 연쇄를 지지한다. 현재 기술적 HEAD를 유지하며 공개 지침의 첫 요소 HEAD 기본값과의 차이를 기록한다.'),
 'numeric_modifier_audit':('nummod','명시적 수량과 단위','원본에서 수 표현이 실제 수량 단위·명사에 연결되며 삽입 괄호 안에서도 같은 관계를 보존한다.'),
 'apposition_audit':('appos','재명명·번역 동격','원본 PRN과 현재 연결이 바로 앞 명칭의 번역·약칭·재명명을 지지한다. 길이·나이·소속 설명과 다른 명사에 잘못 연결된 약칭은 제외한다.'),
 'separated_case_audit':('case','분리된 실제 조사','명사·인용 표현 뒤에 분리된 순수 격·관형·화제·접속 조사가 자신의 명사류 핵에 연결된다. 파생 접사와 인용 표지는 제외한다.'),
 'separated_copula_audit':('cop','분리된 실제 계사','계사와 그 굴절 어미만으로 된 토큰이 현재 명사류 서술 핵에 종속된다. 명사·용언 내용 성분에 cop를 거꾸로 붙이지 않는다.'),
 'bound_modal_audit':('fixed','문법화된 수 있다·없다 내부','원본 VX 단위가 가능성 표현 수 있다/없다를 하나의 보조용언으로 묶는다. 자유로운 명사 수와 구별하고 현재 기술적 HEAD를 우선한다.'),
 'light_object_audit':('obj','경동사 구성의 독립 목적어','원본 NP-OBJ의 명사구·대격 실현과 사전의 목적어/술어명사 문형, 기존 의미역이 일치한다. LV 표지만으로 compound:lvc를 강제하지 않는다.'),
 'light_subject_audit':('nsubj','경동사 구성의 명사 주어','원본 NP-SBJ의 명사구와 주격 실현을 보존한다. 의미역 번호를 csubj로 변환하지 않는다.'),
 'light_lexical_audit':('compound:lvc','사전과 원본이 지지하는 경동사 결합','원본의 명시적 LV와 사전 Npr 또는 대응 파생 술어를 확인했다. 독립 격 명사구와 구별되는 내용 명사·약한 동사의 결합이다.'),
 'selected_oblique_audit':('obl:arg','사전 문형의 선택된 사격 논항','실제 조사 또는 같은 명사구에 붙은 분리 조사를 사전 논항 자리와 대조했다. 원본 NP-COMP와 기존 의미역의 범위를 함께 확인한다.'),
 'predicative_complement_audit':('xcomp','통제되는 이차 서술','사전의 결과·서술 보충어 자리와 원본 NP/S-COMP를 확인하고, 현재 상위 주어·목적어가 그 서술의 대상을 정하는 경우에만 적용한다.'),
 'selected_clause_audit':('ccomp','사전·원본의 선택된 절','원본의 선택된 명사화·내용절과 사전의 절 논항 문형을 확인했다. 무주어라는 이유만으로 xcomp를 부착하지 않는다.'),
 'open_clause_audit':('xcomp','선택·공유 주어가 확인된 열린 보충부','사전의 보조·개시·결과 구성과 주어 공유 조건을 확인했다. 현재 하위 술어에 독립된 명시적 주어가 있으면 적용하지 않는다.'),
 'adnominal_clause_audit':('acl','명사 핵에 붙는 원본 관형절','원본의 관형 서술과 현재 명사류 핵을 확인한다. 독립 명사 핵이 있는 관형절과 선택된 명사화절을 구별한다.'),
 'adjectival_modifier_audit':('amod','어휘 형용사 수식','native 형용사·관형형과 통합 ADJP, 명사류 핵을 확인한다. 자체 주어가 있는 관형 서술은 제외한다.'),
 'adverbial_clause_audit':('advcl','원본의 비선택 부가절','원본의 부가 범위와 용언 연결형을 확인하며, 선택된 절이나 기존 핵심 의미역과 충돌하는 경우는 제외한다.'),
}
NOUN_TAGS={'NNC','NPR','NNX','NNU','NPN','NFW'}
PURE_CASE_TAGS={'PCA','PAD','PAU','PAN','PCJ'}
CASES={'이','가','을','를','에','에서','에게','한테','께','께서','으로','로','와','과','의','은','는','도','만','까지','부터','에게서','한테서','으로부터','로부터','으로서','로서','으로써','로써','밖에','조차','마저','이나','나','보다','처럼'}
UNITS={'년','월','일','시','분','초','주','개월','시간','명','여명','개','건','회','곳','국','개국','달러','원','엔','유로','파운드','퍼센트','포인트','KM','km','m','t','톤','세','살','호','대','천','백','만','억','조'}
TEMPORAL={'년','월','일','시','분','초','시간'}
GEO={'미국','한국','북한','남한','남북한','일본','중국','영국','프랑스','독일','러시아','인도','대만','캐나다','호주','베트남','태국','필리핀','싱가포르','이탈리아','칠레','오스트리아','에스토니아','이스라엘','이라크','이란','세네갈','인도네시아','방글라데시','멕시코','서울','워싱턴','뉴욕','베이징','도쿄','홍콩','미','한','일','중','북','불'}
PERSON={'김대중','김정일','클린턴','부시','고어','매케인','브래들리','블레어','슈뢰더','푸틴','옐친','피노체트','와히드','룽지','쩌민','리빙스턴','모슬리','아사드','쑹','천수이볜','리덩후이','박정희','김종필','코언','조원일','슈워츠','카라신','쾰러','서머스','쿠레쉬','윤영기','후창칭','선동열','김선우','김병현','김택수','오상은','마르코프','라우','시라크','토마스','밀로셰비치','무바라크','자크','로빈슨','올브라이트'}
TITLES={'대통령','총리','부총리','장관','차관','외무장관','국방장관','대장성','문부상','외무상','통산상','총재','의원','상원의원','하원의원','전의원','주지사','지사','대사','한국대사','위원장','사장','회장','부회장','박사','교수','후보','당수','총서기','상무위원장','감독','선수','추기경','대변인','국장','청장','수석','비서','원장','시장','제독','소장','대장','소령','장군','씨','양','군'}
SPEECH={'말하다','밝히다','발표하다','설명하다','보도하다','전하다','지적하다','강조하다','주장하다','언급하다','인정하다','시인하다','알리다','덧붙이다','통보하다','비난하다','시사하다','바라다','희망하다','우려하다','기대하다'}
CONTROL={'시작하다','계속하다','노력하다','시도하다','애쓰다','그만두다'}

PERSON |= set('김 이 박 최 윤 정 장 조 주 리 백 손 천 빌 존 바라크 참피 이회창 조스팽 샤리프 하타미 에후드 루빈 스트로 조지 제임스 박준영 디니 윌리엄 클라크 와데 이정빈 밀로세비치 주룽지 보스워스 이한동 모하마드 콜 캉드쉬 오부치 수하르토 미셸 피셔 라프산자니 폴리 롄 마스하도프 마이크 로저 주방자오 자스완트 데니스 바지파이 로버트 퍼셀 정몽준 하라지 차베스 하벨 백남순 잔가네 리오넬 줄리아니 조성태 메르카도 블라디미르 구테레스 후카야 디우프 게르하르트 치사노 아첼리오 패리시 압두라만 후안 가브리엘 록하트 뒤마 슈머 아탈 비하리 무라야마 사에키 블래터'.split())
GEO |= set('짐바브웨 벨기에 파키스탄 팔레스타인 모잠비크 스위스 노르웨이 스웨덴 스페인 포르투갈 덴마크 네덜란드 아프가니스탄 뉴질랜드 뉴저지 텍사스 텍사스주 뉴욕주 캘리포니아 플로리다 베를린'.split())
ORG=set('코스닥 나스닥 포드 GM 유니텔 IMF 코카콜라 민주당 공화당 한나라당 자민련 청와대 백악관 국무부 유엔 EU 유럽연합 삼성 현대 교도통신 로이터 CNN AP AFP NHK 월스트리트저널 뉴욕타임스 무디스 GE OPEC 이라크항공 코믹스 조선'.split())

def base(a):
 return ''.join(unquote(f) for f,t in zip(a['lemma'].split('+'),a['xpos'].split('+')) if t in NOUN_TAGS or t in {'XPF','XSF'})
def noun(a):return bool(set(a['xpos'].split('+'))&NOUN_TAGS) and not any(t in a['xpos'].split('+') for t in ['VV','VJ','XSV','XSJ','VX'])
def pred(a):return bool(set(a['xpos'].split('+'))&{'VV','VJ','XSV','XSJ','VX','CO'})
def pure_case(a):return set(a['xpos'].split('+'))<=PURE_CASE_TAGS and all(unquote(f) in CASES for f in a['lemma'].split('+'))
def own_subject(v,heads,analyses):
 return any(function(n)=='SBJ' and n.ids and set(n.ids)<=set(v.ids) for n in vwalk(v))
def vwalk(v):
 yield v
 for c in v.children:yield from vwalk(c)
def nearest_branch(w,d,h):
 v=w[2][d]
 while v.parent and h not in v.parent.ids:v=v.parent
 return v,v.parent

def classify(e,rs,analyses,heads,raw,harm,lookup,all_events,source_evidence,D):
 i=e['token_id'];h=e['head'];a=analyses[i];ha=analyses[h];c=e['constituency'].get('harmonised') or e['constituency']['original_penn'] or {};o=e['constituency']['original_penn'] or {};old=e['original_deprel'];kind=e['rule']
 v,parent=nearest_branch(raw,i,h);hc=category(parent) if parent else None;bc=category(v)
 # Lookups have already been performed by lexical_inventory before this call.
 ds=lookup.get(h,[]);frames=[f for d in ds for f in d.get('frames',[])];lemmas={d.get('lemma') for d in ds};direct_cases=case_forms(a)
 markers=[j for j in heads if heads[j]==i and pure_case(analyses[j])]
 forms=list(dict.fromkeys(direct_cases+[unquote(f) for j in markers for f in analyses[j]['lemma'].split('+')]))
 bindings=frame_case_evidence(ds,forms)
 source_core=[p for p in e['propbank'] if p['role'].removeprefix('C-') in {'A0','A1','A2','A3','A4','A5'}]
 main_predicates={i}
 for _ in range(len(source_evidence['auxiliary_groups'])+1):
  for inner,aux in source_evidence['auxiliary_groups']:
   if aux in main_predicates:main_predicates.add(inner)
 has_own_graph_subject=any(heads[j] in main_predicates and (all_events[j]['proposed_deprel'] in {'nsubj','csubj'} or all_events[j]['original_deprel'] in {'nsubj','csubj'}) for j in heads if j!=i)
 outer_args=[j for j in heads if heads[j]==h and j not in v.ids and all_events[j]['proposed_deprel'] in {'nsubj','obj','iobj'}]
 outer_objects=[j for j in outer_args if all_events[j]['proposed_deprel'] in {'obj','iobj'}]
 facts={'original_branch':v.label,'original_span':list(v.ids),'original_parent':parent.label if parent else None,'own_source_subject':own_subject(v,heads,analyses),'case_markers':forms,'separated_case_tokens':markers,'own_graph_subject':has_own_graph_subject,'external_subject_or_object_tokens':outer_args,'matched_frame_ids':[]}
 def choose(rule,reason,fs=()):
  facts['matched_frame_ids']=list(dict.fromkeys(f['frame_id'] for f in fs));return rule,reason,facts
 def pending(issue,reason):facts['remaining_type']=issue;return None,reason,facts
 # A policy conflict is not solved by reversing aux/mark onto a content word.
 if kind=='quotation_functional_head':
  q=next((q for q in source_evidence['quotation_scopes'] if q['final_predicate']==i and any(m['token_id']==h for m in q['markers'])),{})
  marker=next((m for m in q.get('markers',[]) if m['token_id']==h),{})
  typ=marker.get('predicate_kind','unknown');facts['quotation_kind']=typ
  return pending('quote_'+typ,'현재 인용 표지가 내용 핵을 지배한다. 원본의 인용 범위는 확인했으나 내용어에 mark를 역방향으로 붙일 수 없고, 표지와 내용 사이의 관계를 따로 정해야 한다.')
 if kind=='auxiliary_functional_head':
  bound=[f for f in frames if re.search(r'[VA]-[^ ]+\s+[VA]aux',f['pattern'])]
  matched=[]
  af=[unquote(z) for z in a['lemma'].split('+')]
  for f in bound:
   m=re.search(r'([VA])-([^ ]+)\s+[VA]aux',f['pattern'])
   selected_class='A' if 'VJ' in a['xpos'].split('+') or category(v)=='ADJP' else 'V'
   if m and m[1]==selected_class and any(z in m[2].split('|') for z in af[-2:]):matched.append(f)
  facts['auxiliary_frame_ids']=[f['frame_id'] for f in matched]
  if matched and not has_own_graph_subject and not own_subject(v,heads,analyses) and c.get('branch_category') in {'VP','ADJP'}:
   return choose('open_clause_audit','사전의 '+', '.join(f['frame_id'] for f in matched)+'가 해당 연결형과 보조용언의 결합을 선택한다. 원본의 보조 구성과 공유 주어 제약을 확인했고 현재 하위 술어에는 독립 주어 간선이 없어 xcomp를 부착한다. aux를 거꾸로 붙인 것이 아니다.',matched)
  return pending('aux_overt_subject' if has_own_graph_subject else 'aux_selection_unsettled','보조용언의 현재 HEAD와 본용언 논항을 보존한다. '+('본용언에 독립 주어 간선이 남아 있어 xcomp의 무주어 조건을 충족하지 않는다.' if has_own_graph_subject else '사전의 보조 문형과 실제 연결형 또는 내포 주어 공유 조건이 충분히 대응하지 않는다.'))
 if kind=='function_word_review':
  if pure_case(a) and noun(ha) and hc in {'NP','PRN'}:
   return choose('separated_case_audit','원본 명사 영역에서 '+e['form']+'는 독립 내용어가 아닌 실제 조사이며 현재 자신의 명사류 핵에 붙는다. 인용 뒤 분리라는 이유로 goeswith를 사용하지 않는다.')
  if set(a['xpos'].split('+'))<={'CO','EPF','EFN','EAN','ECS'} and 'CO' in a['xpos'].split('+') and noun(ha):
   return choose('separated_copula_audit','원본의 명사 서술에 붙은 계사+굴절 어미 토큰이다. 현재 내용 명사 핵이 계사를 지배하므로 cop의 방향과 일치한다.')
  return pending('bound_suffix_or_quote_marker','실제 파생 접사·계사·인용 표지의 일부가 분리된 경우이다. 조사 case와 철자 분리 goeswith를 섞지 않도록 개별 형태·기능과 현재 범위의 추가 판정이 필요하다.')
 if kind=='fixed_expression_review':
  if base(a)=='수' and base(ha)=='' and set(ha['xpos'].split('+'))&{'VX'} and ha['lemma'].split('+')[0] in {'있','없'} and any(n.label=='VX' and i in n.ids and h in n.ids for n in raw[1]):
   return choose('bound_modal_audit','원본 VX가 수와 있다/없다를 하나의 보조 단위로 묶으며 자유로운 횟수 명사가 아니다. 현재 있다/없다 HEAD를 유지해 fixed를 부착한다. 기능 표현의 첫 요소를 기술적 핵으로 삼는 공개 기본값과 다른 방향은 명시적으로 보존한다.',[f for f in frames if 'aux' in f['pattern']])
  return pending('dependent_noun_or_fixed','원본의 의존명사와 문법화된 단위는 확인되지만 다른 명사 핵 또는 분리 기능 표현과의 관계가 겹친다. fixed라는 원래 표지만으로 확정하지 않는다.')
 # A clause selected by an overt relational noun is acl, not a nominal ccomp.
 if noun(ha) and base(ha) in {'때문','중','것','데','바','뿐','만큼','탓','여부','계획','이유','가능성','필요성','예정'} and bc in {'S','VP'} and hc in {'NP','VP'}:
  if nominalized(a):
   return choose('adnominal_clause_audit','원본의 명사화 서술절이 실제 관계 명사 핵을 보충한다. 명사 핵의 절 보충어는 ccomp로 만들지 않고 acl로 표기하며 새 명사구나 빈 술어를 추가하지 않는다.')
  if base(ha)=='중' and 'CO' in ha['xpos'].split('+') and bc=='VP' and lookup.get(i) and any(d.get('frames') for d in lookup[i]):
   return choose('adnominal_clause_audit','중이라는 실제 명사 핵과 계사에 붙는 원본 VP의 사건 서술이다. source VV로 쓰인 명사형 술어는 사전에서 하다 원형으로 조회했고 자체 논항을 가지므로 단순 명사 복합어가 아닌 acl로 판정한다.',[f for d in lookup[i] for f in d.get('frames',[])])
 # Nominal-domain decisions use native tags and the raw phrase, not UPOS alone.
 if noun(a) and noun(ha) and hc in {'NP','PRN'} and (kind in {'nominal_structure_review','flat_head_policy','ellipsis_review','scope_review'}):
  ba,bh=base(a),base(ha)
  if any(t=='NNU' for t in a['xpos'].split('+')) and bh in UNITS and not forms:
   return choose('numeric_modifier_audit','현재 핵 '+e['head_form']+'는 실제 단위·수량 명사이며 원본에서도 같은 국소 수량 표현을 이룬다. 괄호 내부라는 이유로 생략 관계로 분류하지 않는다.')
  if bc=='PRN':
   content=[j for j in v.ids if analyses[j]['upos'] not in {'PUNCT','SYM'}]
   immediately_before=min(v.ids)==h+1 if v.ids else False
   foreign=any('NFW' in analyses[j]['xpos'].split('+') for j in content)
   no_measure=not any(base(analyses[j]) in UNITS or 'NNU' in analyses[j]['xpos'].split('+') for j in content)
   if old=='appos' and immediately_before and foreign and no_measure and c.get('unique_scope_head'):
    return choose('apposition_audit','원본 PRN의 번역·외국어 이름/약칭이 바로 앞 명사류 HEAD를 재명명하며 수량·나이·소속 설명이 아니다.')
   if hc=='NP' and c.get('unique_scope_head'):
    return choose('nominal_modifier_audit','현재 HEAD를 유지하면 이 PRN은 명사구 내부의 명사 수식이다. 약칭·수량 설명이 현재 HEAD 자체를 재명명하지 않을 수 있으므로 appos를 강제하지 않고 nmod를 부착한다.')
  if any(x in forms for x in {'의','에','에서','로','으로','에대해','에게','부터','까지','처럼'}) and hc=='NP' and bc in {'NP','PP'}:
   return choose('nominal_modifier_audit','원본에서 격 명사구가 다른 명사류를 수식한다. 술어에 대한 obl이 아니라 명사구 내부 nmod이다.')
  unmarked=not forms and not any(t.startswith('P') for t in a['xpos'].split('+'))
  if unmarked and hc=='NP' and bc in {'NP','NNC','NPR','NNX','NFW'} or unmarked and hc=='NP' and v.label.startswith('@'):
   if ba in GEO|ORG or 'XPF' in a['xpos'].split('+'):
    return choose('nominal_modifier_audit','원본 명사구의 국가·장소 또는 생산적인 접두 명사 표현이 후행 명사류를 한정한다. 사람 이름의 flat과 구별한다.')
   if ba in PERSON and bh in TITLES:
    return choose('name_flat_audit','원본의 사람 이름과 호칭·직함 연쇄이다. 현재 직함 HEAD를 우선하여 flat을 부착하고 첫 이름을 기술적 HEAD로 삼는 공개 기본값과 구별한다.')
   if bh in TITLES and set(a['xpos'].split('+'))<={'NPR'} and ba not in PERSON:
    return pending('title_name_or_affiliation','직함 앞 고유명이 인물의 이름인지 소속 기관·지리 명칭인지 충분히 구별되지 않는다. 이름-호칭 flat과 소속 한정 nmod를 자동으로 섞지 않는다.')
   if old=='flat' and 'NPR' in a['xpos'].split('+') and 'NPR' in ha['xpos'].split('+') and not(set(ha['xpos'].split('+'))&{'NNC','NNX','XPF','XSF'}):
    return choose('name_flat_audit','원본의 같은 이름 영역과 native 고유명사 연쇄, 원래 flat이 일치한다. 생산적 지리 수식·파생 접미 구성은 제외하고 현재 이름 HEAD를 보존한다.')
   if old=='compound' and 'NNC' in a['xpos'].split('+') and 'NNC' in ha['xpos'].split('+') and ba not in {'사상','전','후','현재','이번','당시','앞','뒤'} and not(set(a['xpos'].split('+'))&{'NNX','NPR','NFW','XPF','XSF'}):
    return choose('nominal_compound_audit','원래 compound와 일반명사 결합, 원본의 동일 명사구 범위가 일치한다. 명칭·단위 표현은 이 규칙에서 제외한다.')
   if old in {'compound','flat','nmod','obl'} and not(c.get('contains_clause')):
    return choose('nominal_modifier_audit','원본의 동일 명사구에서 내용 명사류가 현재 후행 명사류를 수식한다. 복합어의 어휘화나 동격의 동일지시를 추가로 가정하지 않고 기본 nmod를 부착한다.')
 if kind=='light_verb_review':
  label=o.get('function');case=set(forms)
  if label=='OBJ' and case&{'을','를'} and frames and source_core:
   return choose('light_object_audit','사전의 가능한 Npr·목적어 문형을 조회했고 원본 NP-OBJ-LV의 대격 명사구와 기존 역할 범위가 일치한다. 독립 목적어를 유지하며 의미역 번호로 판정하지 않는다.',[f for f in frames if 'Npr' in f['pattern'] or '-을' in f['pattern']])
  if label=='SBJ' and case&{'이','가'} and frames and source_core:
   return choose('light_subject_audit','사전의 가능한 술어명사 문형과 원본 NP-SBJ-LV, 주격 명사구를 확인했다. native 명사구 주어를 nsubj로 표기한다.',[f for f in frames if 'Npr' in f['pattern']])
  matched=[f for f in frames if 'Npr' in f['pattern'] and any(str(x['variable']).startswith('Npr') and base(a) in (x.get('selection') or '') for x in f.get('arguments',[]))]
  derived=[]
  if base(a) and not forms:
   hs=ha['lemma'].split('+')[0];d=D.lookup(base(a)+hs+'다');derived=[f for f in d.get('frames',[])]
   facts['derived_predicate_lookup']=summarize_lookup([d])
  if (not forms or label=='COMP') and (matched or derived) and o.get('source_light_verb'):
   return choose('light_lexical_audit','원본의 명시적 LV와 사전 Npr 또는 대응 파생 술어 항목이 내용 명사와 경동사의 결합을 지지한다. 독립 격 명사구와 구별한다.',matched or derived)
  if label=='OBJ' and frames and source_core:
   return choose('light_object_audit','원본 NP-OBJ-LV와 기존 목적어 역할이 일치한다. 조사 없는 명사구도 원본에서 목적어이며, 특정 경동사 어휘 결합을 확정할 근거가 없는 경우 그 목적어 기능을 보존한다.',[f for f in frames if '-을' in f['pattern'] or 'Npr' in f['pattern']])
  return pending('light_verb_selection','경동사 표시는 있으나 사전의 특정 Npr·파생 술어와 현재 명사구의 독립성·기능 대응이 충분하지 않다.')
 if kind=='nominal_predicative_complement' and noun(a):
  pids={b['frame_id'] for b in bindings if b['role']=='FNS'}
  predicative=[f for f in frames if f['frame_id'] in pids]
  if predicative and set(forms)&{'로','으로','이','가'} and outer_args and not has_own_graph_subject:
   return choose('predicative_complement_audit','사전의 FNS 결과·서술 자리와 실제 격, 원본 NP-COMP를 확인했다. 현재 상위 주어·목적어가 그 서술의 대상을 정한다.',predicative)
  if bindings and source_core and o.get('function')=='COMP':
   return choose('selected_oblique_audit','사전의 실제 조사 대응 자리와 원본 NP-COMP, 기존 의미역 범위를 함께 확인했다. 선택된 사격 논항이며 수신자나 이차 서술로 강제하지 않는다.',[f for f in frames if f['frame_id'] in {b['frame_id'] for b in bindings}])
  if o.get('function')=='COMP' and ha['upos']=='ADV' and ha['lemma'].split('+')[0] in {'이어','없이','함께','가까이'}:
   return choose('selected_oblique_audit','원본 ADVP는 명사 보충어와 후치사적 부사를 한 단위로 묶는다. 이 현재 HEAD 아래의 선택된 명사 보충어에 obl:arg를 부착하며 명사 수식 nmod나 임의 주어로 바꾸지 않는다.')
  if o.get('function')=='COMP' and frames and source_core and not any(x['role']=='FNS' for f in frames for x in f.get('arguments',[])) and not lemmas&{'있다','없다','하다','되다'}:
   return choose('selected_oblique_audit','사전에서 가능한 명사 논항을 먼저 조회했고 원본 NP-COMP와 기존 역할이 선택된 사격 참여자를 지지한다. 실제 격이 생략되거나 분리된 경우이며 정확한 특정 어의·문형까지 일치했다고 주장하지 않는다.',[f for f in frames if '=N' in f['pattern']])
  return pending('bare_or_scope_nominal_complement','원본 명사 보충어는 확인되지만 무표지 명사·문법화된 후치 표현·이차 서술의 구별 또는 현재 HEAD와의 직접 문형 대응이 남아 있다.')
 if kind=='control_review':
  clause=any(category(n)=='S' and i in n.ids and set(n.ids)<=set(v.ids) for n in raw[1]) or c.get('function_category','').startswith('S-') if c.get('function_category') else any(category(n)=='S' and i in n.ids and set(n.ids)<=set(v.ids) for n in raw[1])
  slots=[f for f in frames if re.search(r'=S',f['pattern'])]
  if clause and slots and has_own_graph_subject and o.get('function') in {'OBJ','COMP'}:
   return choose('selected_clause_audit','사전의 절 논항과 원본 S-OBJ/S-COMP를 확인했다. 현재 하위 술어에 주어 간선이 실제로 남아 있어 xcomp의 무주어 조건을 충족하지 않으므로 선택된 절 ccomp로 판정한다.',slots)
  if clause and slots and ('위하다' in lemmas and nominalized(a)):
   return choose('selected_clause_audit','위하다의 사전 목적 문형 Y=S기와 원본 S-OBJ의 명사화절을 대조했다. 목적절의 주어가 항상 상위 한 논항으로 고정된다는 조건은 없으므로 ccomp를 부착한다.',[f for f in slots if 'S기' in f['pattern']])
  if clause and slots and lemmas&SPEECH and source_core:
   return choose('selected_clause_audit','사전의 발화·인지 내용절 자리와 원본의 선택된 절, 기존 역할을 확인했다. 내용절의 주어는 발화자의 주어와 필수 동일하지 않으므로 ccomp이다.',slots)
  if clause and slots and lemmas&CONTROL and outer_args and not has_own_graph_subject and not own_subject(v,heads,analyses):
   return choose('open_clause_audit','개시·지속·시도 구성의 사전 절 선택과 원본 범위를 확인했다. 현재 외부 주어·목적어가 있고 하위에 독립 주어가 없어 이 구성의 공유 주어를 xcomp로 표시한다.',slots)
  if clause and '하다' in lemmas and any(f['frame_id'].startswith('vv:하다:5.') for f in slots):
   if has_own_graph_subject or not outer_objects:
    return choose('selected_clause_audit','원본의 -게/-도록 사동절과 사전 하다 5의 문형, 기존 ha.04 등을 확인했다. 피사동자의 주어가 사동자의 주어와 같을 필요가 없으며 현재 외부 통제 논항도 확인되지 않아 ccomp를 부착한다.',[f for f in slots if f['frame_id'].startswith('vv:하다:5.')])
   elif outer_objects and not has_own_graph_subject and not own_subject(v,heads,analyses):
    return choose('open_clause_audit','사전 사동 구성과 현재 절 밖의 목적어/주어를 확인했다. 독립 내포 주어가 없는 결과·행위 보충부로서 외부 논항의 통제를 받는다.',[f for f in slots if f['frame_id'].startswith('vv:하다:5.')])
  return pending('clausal_subject_control','사전의 절 논항과 원본은 확인되지만 임의·담화적 주어 생략과 필수 통제를 구별할 근거가 충분하지 않거나 현재 기능핵·절 범위가 겹친다.')
 if kind in {'scope_review','ellipsis_review'}:
  if noun(ha) and adnominal(a) and c.get('branch_category')=='ADJP' and 'VJ' in a['xpos'].split('+') and not c.get('contains_clause'):
   return choose('adjectival_modifier_audit','native 형용사 관형형과 통합 ADJP가 명사류를 수식한다. 원본의 빈 관계 주어를 독립된 실현 주어로 세지 않고 어휘 형용사 수식을 보존한다.')
  if noun(ha) and adnominal(a) and bc in {'S','VP','ADJP'} and (hc=='NP' or hc=='VP' and 'CO' in ha['xpos'].split('+')) and not (kind=='ellipsis_review' and bc=='PRN'):
   return choose('adnominal_clause_audit','원본에서 관형형 서술이 실제 명사 핵을 수식한다. current HEAD의 UPOS가 X·계사 결합이라도 native 명사 핵을 확인하여 acl을 부착한다.')
  if pred(ha) and old=='advcl' and bc in {'S','VP','ADJP','ADVP'} and o.get('function') not in {'OBJ','COMP','SBJ'} and not source_core and not adnominal(a) and set(a['xpos'].split('+'))&{'ECS','ECC'}:
   return choose('adverbial_clause_audit','원본의 비선택 용언 부가 범위와 연결형, 원래 advcl이 일치하며 현재 핵심 역할 연결이 없다. 명사 논항이나 선택된 보문으로 변환하지 않는다.')
 if kind=='ellipsis_review':return pending('parenthetical_fragment','원본 PRN·생략 잔여 성분의 현재 연결이 동격·병렬·별도 서술 중 어느 것인지, 또는 그 HEAD가 재명명 대상인지 추가 판정이 필요하다.')
 if kind=='flat_head_policy':return pending('name_or_nominal_scope','이름·장소·직함·생산적 파생 구성이 겹치거나 원본과 현재 명사 HEAD의 범위가 달라 flat을 일괄 부착하지 않는다.')
 if kind=='nominal_structure_review':return pending('nominal_name_apposition_scope','명사구의 내부 범위는 있으나 현재 HEAD에서 이름·병렬·동격·수식 가운데 하나를 확정하기 어렵다.')
 return pending('remaining_attachment_scope','사전과 원본·기존 의미역을 대조했으나 현재 HEAD에서 직접 논항·관형·부가·생략 관계를 하나로 정할 근거가 충분하지 않다.')

def run(source,result,harmonised,propbank,dictionary,out,dry):
 if dry and out.resolve()==result.resolve():raise ValueError('--dry-run requires a separate --out directory to preserve the existing evidence.')
 if not dry and json.loads((result/'summary.json').read_text()).get('unresolved_reassessment'):
  print('This frozen review plan is already applied; run the independent validator to check it.');return
 out.mkdir(parents=True,exist_ok=True)
 D=Dictionary(dictionary)
 initial=json.loads((result/'summary.json').read_text())
 raw_index={m['source_sent_id']:rs for p in (propbank/'annotations/penn').glob('*.utf8') for m,rs in blocks(p)}
 harm_index={m['source_sent_id']:rs for p in harmonised.glob('*.conll9') for m,rs in blocks(p)}
 source_index={m['source_sent_id']:(m,rs) for p in (source/'data').glob('*.conllu') for m,rs in blocks(p)}
 evidence={e['source_sent_id']:e for e in map(json.loads,(source/'sentence-evidence.jsonl').open())}
 proposals=[];left=[];stats=collections.Counter();remaining=collections.Counter();by_initial=collections.defaultdict(collections.Counter)
 f=(out/'reassessment.jsonl').open('w')
 events=map(json.loads,(result/'token-decisions.jsonl').open())
 for sid,iterator in itertools.groupby(events,key=lambda e:e['source_sent_id']):
  es=list(iterator)
  if not any(e['status']!='supported' for e in es):continue
  meta,rs=source_index[sid];heads={int(r[0]):int(r[10]) for r in rs};analysis={e['token_id']:e['native_analysis'] for e in es};event_index={e['token_id']:e for e in es}
  mapping,miss,_=align_pb(raw_index[sid],rs);assert not miss
  raw=raw_tree(raw_index[sid],mapping,len(rs));harm=tree_from_rows(harm_index[sid]) if sid in harm_index else None
  lexical,auxiliary,lookup=lexical_inventory(analysis,{'original_penn':raw,**({'harmonised':harm} if harm else {})},D)
  for token,an in analysis.items():
   if 'CO' in an['xpos'].split('+') and token in lookup:
    lookup[token]=[d for d in lookup[token] if d.get('lemma')!='이다'] or [{'lemma':'이다','status':'grammatical_copula_lexical_homographs_excluded','entries':[],'frames':[]}]
  for q in es:
   if q['status']!='supported' and q['rule']=='light_verb_review' and not case_forms(q['native_analysis']):
    h=q['head'];stem=analysis[h]['lemma'].split('+')[0];d=D.lookup(base(q['native_analysis'])+stem+'다')
    if d.get('frames'):lookup[h]=[d]
  for e in es:
   if e['status']=='supported':continue
   rule,reason,facts=classify(e,rs,analysis,heads,raw,harm,lookup,event_index,evidence[sid],D)
   key=e['rule'];by_initial[key]['initial']+=1
   gov=e['head'];seen=set()
   while gov and gov not in lookup and gov not in seen:seen.add(gov);gov=heads[gov]
   audit={'source_sent_id':sid,'sent_id':e['sent_id'],'source_file':e['source_file'],'split':e['split'],'token_id':e['token_id'],'form':e['form'],'head':e['head'],'head_form':e['head_form'],'initial_rule':key,'initial_status':e['status'],'proposed_deprel':RESOLUTIONS[rule][0] if rule else '_','resolution_rule':rule,'reason':reason,'facts':facts,'dictionary_first':True,'direct_dictionary':summarize_lookup(lookup.get(e['head'],[])),'governing_predicate_token':gov,'governing_dictionary':summarize_lookup(lookup.get(gov,[])) if gov else [],'propbank':e['propbank'],'constituency':e['constituency'],'text':e['text']}
   audit['selected_frame_evidence']=[]
   for fid in facts['matched_frame_ids']:
    row=D.db.execute('SELECT frame_id,lemma,pattern,sem_class FROM frames WHERE frame_id=?',(fid,)).fetchone();assert row
    audit['selected_frame_evidence'].append(dict(row))
   f.write(json.dumps(audit,ensure_ascii=False,separators=(',',':'))+'\n')
   if rule:proposals.append(audit);stats[rule]+=1;by_initial[key]['resolved']+=1
   else:left.append(audit);remaining[facts['remaining_type']]+=1;by_initial[key]['remaining']+=1
 f.close()
 report={'initial_unresolved':len(proposals)+len(left),'resolved':len(proposals),'remaining':len(left),'by_initial_type':dict(by_initial),'resolved_types':dict(stats),'remaining_types':dict(remaining),'HEAD_changed':0,'confirmed_labels_changed':0}
 write_json(out/'reassessment-summary.json',report)
 print(json.dumps(report,ensure_ascii=False,indent=2))
 if not dry:apply_plan(source,result,out)


def apply_plan(source,result,plan):
 audits=[json.loads(l) for l in (plan/'reassessment.jsonl').open()];bykey={(a['source_sent_id'],a['token_id']):a for a in audits};assert len(bykey)==len(audits)
 report=json.loads((plan/'reassessment-summary.json').read_text());assert len(audits)==report['initial_unresolved']
 initial=json.loads((result/'summary.json').read_text());assert not initial.get('unresolved_reassessment')
 source_validation=json.loads((source/'validation.json').read_text());assert source_validation['passed']
 raw_verified={k:source_validation['counts'][v] for k,v in [('files','raw_penn_constituency_files_verified'),('sentences','raw_penn_constituency_sentences_verified')]}
 assert raw_verified['files']==initial['counts']['files'] and raw_verified['sentences']==initial['counts']['sentences']
 first=result/'unresolved-initial-summary.json';write_json(first,initial)
 initialrules={r['id']:r for r in initial['rules']}
 stats=collections.Counter();labels=collections.Counter();oldlabels=collections.Counter();changes=collections.Counter();counts=collections.Counter();sentences={};confirmed_hash=hashlib.sha256();seen=set();examples=collections.defaultdict(list)
 stage=result/'.deprel-reassessment-tmp'
 if stage.exists():shutil.rmtree(stage)
 stage.mkdir();(stage/'data').mkdir()
 names=['token-decisions.jsonl','proposals.jsonl','review.jsonl','dictionary-example-links.jsonl']
 handles={n:(stage/n).open('w') for n in names}
 case_labels={}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);key=e['source_sent_id'],e['token_id'];a=bykey.get(key)
  if a:
   assert e['status']==a['initial_status']!='supported' and e['rule']==a['initial_rule'] and e['proposed_deprel']=='_'
   assert (e['form'],e['head'],e['head_form'])==(a['form'],a['head'],a['head_form']),('stale_review',key)
   seen.add(key);e['initial_deprel_review']={k:e[k] for k in ['status','rule','proposed_deprel','candidates','reason']};e['unresolved_reassessment']=a
   e['reason']=a['reason'];e['dictionary']=a['direct_dictionary']
   if a['resolution_rule']:
    lab,group,reason=RESOLUTIONS[a['resolution_rule']];e.update({'status':'supported','rule':a['resolution_rule'],'group':group,'proposed_deprel':lab,'candidates':[lab]})
   encoded=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n';case_labels[key]=e['proposed_deprel']
  else:
   assert e['status']=='supported',('unplanned_review',key)
   encoded=line;confirmed_hash.update(line.encode())
  handles['token-decisions.jsonl'].write(encoded);handles['proposals.jsonl' if e['status']=='supported' else 'review.jsonl'].write(encoded)
  direct=e['dictionary'];governing=a['governing_dictionary'] if a else []
  if direct or governing:
   link={k:e[k] for k in ['source_sent_id','sent_id','source_file','split','token_id','form','head','status','proposed_deprel','candidates','dictionary','dictionary_case_bindings','propbank']}
   # Keep all previous recipient evidence; the dictionary is never overwritten.
   if e.get('recipient_rejudgment'):
    link.update({'reason':e['reason'],'argument_span':(e['constituency'].get('harmonised') or e['constituency']['original_penn'])['function_span'],'recipient_rejudgment':e['recipient_rejudgment'],'text':e['text']})
   if a:
    link.update({'dictionary':direct or governing,'direct_head_dictionary':direct,'governing_dictionary':governing,'governing_predicate_token':a['governing_predicate_token'],'unresolved_reassessment':a,'argument_span':a['facts']['original_span'],'example_usage':'source_phrase_relation_in_predicate_sentence; not an invented semantic role','text':e['text'],'reason':e['reason']})
   handles['dictionary-example-links.jsonl'].write(json.dumps(link,ensure_ascii=False,separators=(',',':'))+'\n')
  stats['tokens']+=1;stats[e['status']]+=1;counts[e['rule']]+=1;oldlabels[e['original_deprel']]+=1
  if e['status']=='supported':labels[e['proposed_deprel']]+=1;changes['label_retained' if e['proposed_deprel']==e['original_deprel'] else 'label_changed']+=1
  sentences[e['source_sent_id']]=sentences.get(e['source_sent_id'],True) and e['status']=='supported'
  if a:
   x={k:e[k] for k in ['source_sent_id','sent_id','token_id','form','head','head_form','original_deprel','proposed_deprel','candidates','status','rule','reason','constituency','dictionary','dictionary_case_bindings','propbank','text']}
   x['tokens_in_sentence']=len(e['text'].split());pool=examples[e['rule']];pool.append(x);pool.sort(key=lambda x:(x['tokens_in_sentence'],x['source_sent_id'],x['token_id']));del pool[5:]
 for f in handles.values():f.close()
 assert seen==set(bykey)
 assert stats['supported']==initial['counts']['supported']+report['resolved']
 actual_changes=0
 for path in sorted((source/'data').glob('*.conllu')):
  old=list(blocks(result/'data'/path.name));original=list(blocks(path));assert len(old)==len(original);output=[]
  for (m,rs),(om,ors) in zip(old,original):
   assert m['source_sent_id']==om['source_sent_id'];sid=m['source_sent_id'];output.extend('# '+k+' = '+v for k,v in m.items())
   for r,orr in zip(rs,ors):
    assert len(r)==12 and r[:11]==orr
    key=sid,int(r[0]);label=case_labels.get(key,r[11]);actual_changes+=label!=r[11]
    output.append('\t'.join(r[:11]+[label]))
   output.append('');stats['sentences']+=1
  (stage/'data'/path.name).write_text('\n'.join(output)+'\n');stats['files']+=1
 assert actual_changes==report['resolved']
 specs=[dict(r,tokens=counts[r['id']]) for r in initial['rules']]
 specs +=[{'id':k,'status':'supported','label':v[0],'group':v[1],'reason':v[2],'tokens':counts[k]} for k,v in RESOLUTIONS.items()]
 summary={**initial,'counts':dict(stats),'supported_labels':dict(labels),'supported_vs_original':dict(changes),'original_labels':dict(oldlabels),'sentence_status':dict(collections.Counter('fully_supported' if v else 'has_review' for v in sentences.values())),'rules':specs,'unresolved_reassessment':{k:report[k] for k in ['initial_unresolved','resolved','remaining','by_initial_type','remaining_types']}}
 preserved=json.loads((result/'examples.json').read_text());preserved.update(examples)
 for name in names:(stage/name).replace(result/name)
 for p in (stage/'data').glob('*.conllu'):p.replace(result/'data'/p.name)
 write_json(result/'summary.json',summary);write_json(result/'examples.json',preserved);export_review_tables(result,summary)
 # The old confirmed decisions, including all 216 recipient adjudications, stay byte-identical.
 after=hashlib.sha256()
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line)
  if (e['source_sent_id'],e['token_id']) not in bykey:after.update(line.encode())
 assert after.hexdigest()==confirmed_hash.hexdigest()
 def representatives(xs,limit=2):
  chosen=[];seen=set()
  for x in sorted(xs,key=lambda x:(len(x['text']),x['source_sent_id'],x['token_id'])):
   if x['source_sent_id'] in seen:continue
   chosen.append(x);seen.add(x['source_sent_id'])
   if len(chosen)==limit:break
  return chosen
 remaining_by=collections.defaultdict(list);resolved_by=collections.defaultdict(list)
 for a in audits:
  if a['resolution_rule']:resolved_by[a['resolution_rule']].append(a)
  else:remaining_by[a['initial_rule']].append(a)
 report.update({'status':'evidence_based_adjudication; not independent gold accuracy','initial_counts':initial['counts'],'current_counts':dict(stats),'remaining_by_initial_type':{k:{'tokens':len(v),'group':initialrules[k]['group'],'status':initialrules[k]['status'],'examples':representatives(v)} for k,v in remaining_by.items()},'resolved_examples':{k:representatives(v,1) for k,v in resolved_by.items()},'remaining_issue_examples':{k:representatives([a for a in audits if not a['resolution_rule'] and a['facts']['remaining_type']==k],1) for k in report['remaining_types']},'validation':{'unchanged_confirmed_records':initial['counts']['supported'],'unchanged_confirmed_decision_digest':confirmed_hash.hexdigest(),'HEAD_changed':0,'all_first_11_fields_preserved':True,'actual_changed_proposals':actual_changes,'reviewed_tokens':len(audits),'new_PropBank_roles':0,'new_empty_nodes':0,'source_dictionary_unchanged':True,'raw_Penn_PARSE_match':raw_verified},'rules':{k:{'label':v[0],'group':v[1],'reason':v[2]} for k,v in RESOLUTIONS.items()}})
 if plan!=result:shutil.copy2(plan/'reassessment.jsonl',result/'reassessment.jsonl')
 write_json(result/'reassessment-summary.json',report)
 with (result/'reassessment.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['source_sent_id','split','token_id','form','head','head_form','initial_type','proposed_deprel','remaining_type','reason','text'])
  for a in audits:w.writerow([a['source_sent_id'],a['split'],a['token_id'],a['form'],a['head'],a['head_form'],a['initial_rule'],a['proposed_deprel'],a['facts'].get('remaining_type',''),a['reason'],a['text']])
 shutil.rmtree(stage)
 print(json.dumps({'applied':report['resolved'],'remaining':report['remaining'],'current_counts':dict(stats),'HEAD_changed':0,'confirmed_records_preserved':initial['counts']['supported']},ensure_ascii=False,indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['source','result','harmonised','propbank','dictionary','out']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--dry-run',action='store_true');a=p.parse_args();run(a.source,a.result,a.harmonised,a.propbank,a.dictionary,a.out,a.dry_run)
