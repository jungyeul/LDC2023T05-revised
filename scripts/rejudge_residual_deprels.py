#!/usr/bin/env python3
"""Reassess the 3,773 remaining Penn labels on frozen current HEADs."""
from __future__ import annotations
import argparse,collections,csv,hashlib,json,re,sqlite3,os
from pathlib import Path
from urllib.parse import unquote
from corpus_io import blocks
from assess_deprels import context,summarize_lookup,case_forms,adnominal,finite,nominalized,write_json
from revise_penn_dependency_heads import Dictionary,align_pb,raw_tree,tree_from_rows,lexical_inventory,category,function,anchors
from rejudge_quotation_deprels import lookup_chain,NORMAL
from rejudge_auxiliary_deprels import source_projection,tail
from reassess_unresolved_deprels import NOUN_TAGS,TITLES,GEO,ORG,PERSON,UNITS,CONTROL,SPEECH
ROOT=Path(__file__).resolve().parents[1]
PRED_TAGS={'VV','VJ','VX','XSV','XSJ','CO'}
def key(e):return e['source_sent_id'],e['token_id']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def noun(a):return bool(set(a['xpos'].split('+'))&NOUN_TAGS) and not bool(set(a['xpos'].split('+'))&{'VV','VJ','XSV','XSJ','VX'})
def pred(a):return bool(set(a['xpos'].split('+'))&PRED_TAGS)
def base(a):return ''.join(unquote(f) for f,t in zip(a['lemma'].split('+'),a['xpos'].split('+')) if t in NOUN_TAGS|{'XPF','XSF'})
def subtree(n):
 yield n
 for child in n.children:yield from subtree(child)
def ancestors(n):
 out=[]
 while n:
  out.append(n);n=n.parent
 return out
def load(result,heads,propbank,harmonised,dictionary,work):
 work.mkdir(parents=True,exist_ok=True);p=work/'targets-initial.jsonl'
 if not p.exists():
  xs=list(map(json.loads,(result/'review.jsonl').open()));assert len(xs)==3773 and all(e['proposed_deprel']=='_' for e in xs)
  p.write_text(''.join(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n' for e in xs))
 xs=list(map(json.loads,p.open()));wanted={e['source_sent_id'] for e in xs}
 rows={h['source_sent_id']:(h,r) for p in (result/'data').glob('*.conllu') for h,r in blocks(p)}
 pb={h['source_sent_id']:r for p in (propbank/'annotations/penn').glob('*.utf8') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 harm={h['source_sent_id']:r for p in harmonised.glob('*.conll9') for h,r in blocks(p) if h['source_sent_id'] in wanted}
 source={e['source_sent_id']:e for e in map(json.loads,(heads/'sentence-evidence.jsonl').open()) if e['source_sent_id'] in wanted}
 D=Dictionary(dictionary);cache={};features=[];terms=set()
 for e in xs:
  sid,i=key(e);meta,rs=rows[sid];h=e['head'];assert int(rs[i-1][10])==h
  if sid not in cache:
   mapping,misses,_=align_pb(pb[sid],rs);assert not misses;raw=raw_tree(pb[sid],mapping,len(rs))
   ht=tree_from_rows(harm[sid]) if sid in harm else None
   analyses={int(r[0]):{'lemma':r[2],'xpos':r[4],'upos':r[3]} for r in rs}
   witnesses={'original_penn':raw}
   if ht:witnesses['harmonised']=ht
   lexical,aux,lookups=lexical_inventory(analyses,witnesses,D)
   # Canonical spelling normalization changes lookup keys only.
   for j,ds in list(lookups.items()):
    for d in list(ds):
     w=d.get('lemma')
     if w in NORMAL and not d.get('frames'):ds.append(D.lookup(NORMAL[w]))
   cache[sid]=(raw,ht,analyses,lookups,lexical,aux)
  raw,ht,analysis,lookups,lexical,aux=cache[sid];a=analysis[i];ha=analysis[h]
  v=raw[2][i]
  while v.parent and h not in v.parent.ids:v=v.parent
  par=v.parent or v;hv=raw[2][h]
  hap=ancestors(hv);dp=ancestors(raw[2][i])
  path=[]
  for n in dp:
   if n is par:break
   path.append({'label':n.label,'span':list(n.ids),'category':category(n),'function':function(n)})
  rawctx=context(i,h,raw,{j:int(r[10]) for j,r in enumerate(rs,1)},analysis)
  harmonic=context(i,h,ht,{j:int(r[10]) for j,r in enumerate(rs,1)},analysis) if ht else None
  ds=[d for d in lookups.get(h,[]) if not (d.get('lemma')=='이다' and 'CO' in ha['xpos'].split('+'))]
  inner=[d for d in lookups.get(i,[]) if not (d.get('lemma')=='이다' and 'CO' in a['xpos'].split('+'))]
  chain=lookup_chain(rs,h,D);governor=next((c for c in chain if any(d.get('lemma') and d['lemma']!='이다' for d in c['lookups'])),None)
  for ds1 in [ds,inner]+[[D.lookup(d['lemma']) for d in c['lookups'] if d.get('lemma')] for c in chain]:
   for d in ds1:
    if d.get('lemma'):terms.add(d['lemma'])
  hb=raw[2][h]
  while hb.parent and hb.parent is not par:hb=hb.parent
  spans=json.loads(meta['token_spans']) if 'token_spans' in meta else None
  joined=None
  if spans:
   lo,hi=sorted([i,h]);joined=all(spans[j-1][1]==spans[j][0] for j in range(lo,hi))
  qin=next((q for q in source[sid]['quotation_scopes'] if any(m['token_id']==i and m['external_governor']==h for m in q['markers'])),None)
  qh=next((q for q in source[sid]['quotation_scopes'] if q['final_predicate']==h),None)
  rawchildren=[{'label':c.label,'span':list(c.ids),'category':category(c),'function':function(c)} for c in par.children]
  direct=[(int(r[0]),r[1],r[11]) for r in rs if int(r[10])==h]
  own=[(int(r[0]),r[1],r[11]) for r in rs if int(r[10])==i]
  inferred_subjects=[j for j,f,label in own if label in {'nsubj','csubj'}]
  named=base(a);hname=base(ha)
  f={'source_sent_id':sid,'sent_id':e['sent_id'],'split':e['split'],'token_id':i,'form':e['form'],'head':h,'head_form':e['head_form'],'initial_rule':e['rule'],'original_deprel':e['original_deprel'],'text':e['text'],
   'a':a,'ha':ha,'source_lexical_head':h in lexical,'source_auxiliary_head':h in aux,'source_lexical_dependent':i in lexical,'separated_case_markers':[{'token_id':int(r[0]),'form':r[1],'cases':case_forms(analysis[int(r[0])])} for r in rs if int(r[10])==i and set(r[4].split('+')) & {'PCA','PAD','PAU'} and not set(r[4].split('+')) & NOUN_TAGS],'dep_base':named,'head_base':hname,'dep_cases':case_forms(a),'head_cases':case_forms(ha),'dep_tail':tail(a),
   'source_branch':v.label,'source_span':list(v.ids),'source_parent':par.label,'source_parent_span':list(par.ids),'source_children':rawchildren,'source_path':path,'source_context':rawctx,'harm_context':harmonic,
   'grammatical_copula_homographs_excluded': 'CO' in ha['xpos'].split('+'),'direct_head_dictionary':summarize_lookup(ds),'inner_dictionary':summarize_lookup(inner),'external_predicate_chain':chain,'governing_predicate':governor,
   'direct_frame_patterns':[{'frame_id':f['frame_id'],'pattern':f['pattern'],'arguments':f['arguments']} for d in ds for f in d.get('frames',[])],
   'source_head_branch':{'label':hb.label,'span':list(hb.ids),'predicates':sorted(anchors(hb,lexical,aux,include_aux=True)),'has_empty_predicate':any(not n.ids and category(n) in {'VP','ADJP','VV','VJ','VX','LV'} for n in subtree(hb))},'current_head_relation':rs[h-1][11],'joined_surface_tokens':joined,'incoming_quote_scope':qin,'head_quote_scope':qh,'direct_head_dependents':direct,'dep_dependents':own,'own_graph_subjects':inferred_subjects,
   'source_has_empty_predicate':any(not n.ids and category(n) in {'VP','ADJP','VV','VJ','VX','LV'} for n in subtree(par)),
   'explicit_coord_groups':[g for g in source[sid]['conjunction_groups'] if i in g and h in g],
   'auxiliary_groups':[g for g in source[sid]['auxiliary_groups'] if i in g or h in g],
   'propbank':e['propbank'],'source_propbank_roles':[p for p in source[sid]['propbank_roles'] if p.get('argument_head')==i or p.get('lexical_predicate')==h],
   'original_local_projection':source_projection(par)}
  features.append(f)
 (work/'features.jsonl').write_text(''.join(json.dumps(f,ensure_ascii=False,separators=(',',':'))+'\n' for f in features))
 # Query only lexical heads/functional constructions. Names are checked from
 # source syntax; a foreign proper name's absence is not a predicate gap.
 terms|={'것','수','뿐','중','사이','때','지','들','씨','일체','위하다','듯하다','만하다','기','대로','함께','없이','상관없다','상관','필요없다','예외없다','문제없다'}
 terms|={'데','바','줄','채','한','반면','등','지','들','사','란','기','론','성','식','제','가량','당','신','이다','가까워지다','낮아지다','달라지다','약해지다','익숙해지다','펼쳐지다'}
 write_json(work/'stdict-terms.json',sorted(terms))
 summary={'targets':len(features),'sentences':len(wanted),'initial_rules':dict(collections.Counter(f['initial_rule'] for f in features)),'dictionary_terms':len(terms)}
 write_json(work/'feature-summary.json',summary);print(json.dumps(summary,ensure_ascii=False,indent=2))

 return features

AFFILIATIONS=set('펜실베이니아 콜로라도 시리아 레바논 베네수엘라 상하이 서울상의 대한상의 체코슬로바키아 체코 체첸 국민당 데이콤 이집트 야블로코 런던 아주 노동당 유럽 애리조나 성균관대 독 마다가스카르 사우디아라비아 나토 짐바부웨 경북대 그리스 고려대 캄보디아 쿠웨이트 유고슬라비아 몬테네그로 모스크바 로스앤젤레스 와튼스쿨 오피콤 민국당 교토 대 서울대 케메로보 스콜래스틱 아르헨티나 브라질 민진당 경남대 서강대 정무원 전인대 콩고 타이베이'.split())

def initial_candidate(f,rows,manual=None):
 a=f['a'];ha=f['ha'];dt=set(a['xpos'].split('+'));ht=set(ha['xpos'].split('+'))
 i=f['token_id'];h=f['head'];b=f['source_branch'].split('-')[0];p=f['source_parent'].split('-')[0]
 name=f['dep_base'];head=f['head_base'];cases=set(f['dep_cases'])|{c for m in f.get('separated_case_markers',[]) for c in m['cases']};tail=f['dep_tail'];ending=tail.split('+')[-1];old=f['original_deprel'];typ=f['initial_rule']
 role=(f['source_context']or{}).get('function')
 pred_head=pred(ha) or f.get('source_lexical_head',False) and any(d.get('lemma') for d in f['direct_head_dictionary'])
 pred_dep=pred(a) or f.get('source_lexical_dependent',False) and any(d.get('lemma') for d in f['inner_dictionary'])
 nominal_head=noun(ha) or ha['upos'] in {'NOUN','PROPN','PRON','NUM'}
 nominal_dep=noun(a) or a['upos'] in {'NOUN','PROPN','PRON','NUM'}
 patterns=f['direct_frame_patterns'];slots=[z for z in patterns if '=S' in z['pattern'] or '=Q' in z['pattern']]
 aliases={'가':'이','를':'을','께':'에게','한테':'에게','으로':'로'}
 cs={aliases.get(c,c) for c in cases}
 def out(label,rule,why,extra=None):return {'label':label,'rule':rule,'reason':why,'facts':extra or {}}
 def pending(why):return out('_','residual_source_review',why)
 if manual:return out(manual['label'],manual['rule'],manual['reason'],manual.get('facts'))
 hbranch=f.get('source_head_branch',{})
 hq=f.get('head_quote_scope') or {};hqkind=hq.get('predicate_kind')
 # A copular quotation can expose a nominal endpoint of a predication.
 quoted_predicate=bool(hq) and f.get('current_head_relation') in {'ccomp','xcomp'} and head not in {'것','데','바','수','중','때','줄'}
 if quoted_predicate:pred_head=True
 if pred_dep and head in {'것','데','바','수','중','때','줄','채','뿐','한','반면','등'} and adnominal(a) and nominal_head:
  return out('acl','residual_bound_noun_clause','사전에서 확인한 실제 의존명사 핵과 원본의 관형 서술 범위이다. 인용문의 마지막 핵으로 사용되더라도 의존명사의 내부 절을 보존한다.')
 if nominal_dep and 'NNU' in dt and p=='NP' and 'CO' in ht:
  if 'PCJ' in dt:return out('conj','residual_nominal_copular_coordination','원본의 병렬 명사구와 접속 조사를 확인했다. 마지막 명사 접속항에 포함된 계사와 현재 HEAD를 유지한다.')
  return out('nummod','residual_nominal_quantity','원본 NP 안에서 계사가 결합한 명사에 대한 수량·서수 수식이다. 계사와 명사 내용을 분리하지 않는다.')
 if pred_dep and nominal_head and b=='VP' and p=='VP' and ending=='고' and f['source_head_branch']['label']=='VP':
  return out('conj','residual_parallel_predication','원본의 두 VP와 연결형 -고가 병렬 서술·부사형을 이룬다. 뒤 접속항의 비절·명사형 실현과 현재 HEAD를 보존한다.')
 if pred_dep and b=='S' and nominal_head and f['form'] in {'이르면','빠르면','늦어도'}:
  return out('advcl','residual_temporal_limit_clause','사전의 이르다·빠르다·늦다와 원본 문맥에서 시점의 상한·하한을 정하는 조건 서술이다. 실제 시간 표현을 수식하는 현재 HEAD를 유지한다.')
 if pred_dep and b=='S' and nominal_head and any(d.get('lemma')=='비롯하다' for d in f['inner_dictionary']) and p in {'S','VP'}:
  return out('advcl','residual_inclusive_range_clause','사전 비롯하다의 포함 범위와 원본의 열거 명사구를 대조했다. 앞선 대상을 포함하는 범위 서술이 실제 열거 표현에 붙는 현재 간선을 유지한다.')

 if dt&{'DAN','DANs','DANn','DANm'}:
  return out('advmod' if f['form'] in {'약','총','대략','겨우'} else 'det','residual_source_determiner','원본의 관형사·수량 한정 기능을 확인했다. 수량의 근사·총량 수식과 명사 한정을 구별한다.')
 if 'ADC' in dt:
  return out('cc' if f['form'] in {'및','또는','혹은','와','과'} and p.startswith('NP') else 'advmod','residual_source_connective','원본의 명사 접속과 절·담화 연결 부사 범위를 구별한다.')
 if a['upos']=='SYM' and f['form'] in {'*PLUS*','+','-','~','/','&'}:
  return out('cc' if f['form']=='&' and not (head in {'A','B','C','AAA','AA','BBB','BB'}) else 'flat','residual_symbolic_expression','원본의 기호·등급·수치 표기 내부 관계이다. 내용 명사의 일반 수식이나 생략 술어를 가정하지 않고 현재 기술적 대표 핵을 유지한다.')
 if dt<={'CO','EPF','EFN','EAN','ECS'} and 'CO' in dt and nominal_head:
  return out('cop','residual_source_copula','분리된 순수 계사와 굴절 어미가 현재 명사 내용 핵에 붙는다.')
 if f.get('incoming_quote_scope'):
  q=f['incoming_quote_scope'];content=q['final_predicate']
  rel=next((lbl for j,word,lbl in f['dep_dependents'] if j==content),None)
  if rel in {'ccomp','xcomp','nmod'}:
   label=('acl' if nominal_head and not pred_head else 'ccomp') if rel=='ccomp' else rel
   return out(label,'residual_quoted_constituent','이미 사전·원본으로 판정한 인용 내부 관계와 그 외적 논항·명사 수식 범위를 확인했다.',{'content_head':content,'content_relation':rel})
 if role in {'SBJ','OBJ'} and not pred_head and not nominal_head:
  return pending('원본 핵심 논항의 현재 HEAD가 술어·명사 서술을 대표하지 않는다. HEAD를 바꾸지 않고 문법 기능을 강제하지 않는다.')
 if pred_dep and nominal_head and not pred_head and head in {'것','데','바','수','중','때','줄','채','뿐','한','반면','등'} and adnominal(a):
  return out('acl','residual_bound_noun_clause','원본의 관형 서술이 실제 의존명사 핵을 보충한다. 내부 절과 명사 핵을 구별한다.')
 if pred_dep and pred_head and (old=='conj' or b=='S' and p=='S') and re.fullmatch(r'(?:으?며|고|지만|으?나|거나|든지|으?면서)',ending) and role not in {'COMP','OBJ'} and b in {'S','VP','ADJP','VV','CV'}:
  return out('conj','residual_parallel_predication','원본의 병렬 서술 범위와 보존한 접속항 경로 및 대등 연결형이 일치한다.')
 if pred_dep and pred_head and (p=='CV' or p=='VV' and b.startswith('@')):
  return out('compound','residual_source_compound_predicate','원본 CV 또는 하나의 VV 투사 내부가 복합 술어의 결합을 명시한다. 의미상 가까움만으로 compound를 확대하지 않고 원본의 형태통사적 결합과 현재 HEAD를 유지한다.')

 if a['upos']=='PUNCT' and re.fullmatch(r'[\W_]+',f['form']):return out('punct','residual_punctuation','전수 범위 점검을 마친 실제 문장부호이며 현재 HEAD를 유지한다.')
 if f['explicit_coord_groups']:return out('conj','residual_confirmed_coordination','이미 확인한 원본 대등접속 범위와 현재 접속항 경로가 일치한다.')
 if typ=='function_word_review':
  if dt<={'XSF','PCA','PAU'} and 'XSF' in dt:
   if a['lemma'].split('+')[0]=='들':return out('case','residual_plural_case_bundle','분리된 복수 접미사와 격·화제 조사의 결합 토큰이다. 실제 명사류에 붙은 문법 표지 묶음이며 철자 오류 goeswith와 구별한다.')
   if a['lemma'].split('+')[0]=='가량':return out('advmod','residual_approximation','수량을 어림하는 정도의 접미 성분이다. 현재 수량 명사 핵을 유지해 수량 근사 수식으로 기록한다.')
   if a['lemma'].split('+')[0]=='당':return out('case','residual_rate_marker','단위당 비율을 나타내는 문법 성분이며 현재 단위 명사 핵에 붙는다.')
   return out('compound','residual_derived_nominal_piece','명칭·괄호·인용 경계 뒤에 노출된 명사 파생 성분이다. 원본 형태 분석을 보존하고 현재 명사 결합의 내부 성분으로 기록한다.')
  if dt=={'XPF'} and f['dep_base']=='신' and f['head_base']=='폭등락':return pending('신-구경제의 대비 접두 성분이 현재 폭등락을 HEAD로 삼는다. 원본의 경제 수식과 직접 일치하지 않아 HEAD 유지 조건에서 compound를 강제하지 않는다.')
  if dt=={'XPF'}:return out('compound','residual_nominal_prefix','원본의 명사 파생 접두 성분이며 현재 명사 핵을 유지한다.')
  if dt<={'PAD','PAN','PAU','PCA'}:
   return out('case' if nominal_head or b=='NP' or f['form'] in {'의','에','이라는','란','라는'} else 'mark','residual_separated_function','내용 핵이 실제 분리된 조사·관형 표지를 지배한다. 현재 내용어 핵 방향에서 그 기능을 기록한다.')
  if 'XSV' in dt and nominal_head:return out('compound:lvc','residual_derivational_light_verb','인용 경계 뒤에 노출된 파생 용언 성분과 앞의 술어명사가 원본의 한 서술을 이룬다. 현재 내용 명사 핵을 유지한다.')
 if typ=='aux_intra_eojeol':return out('ccomp','residual_intra_eojeol_auxiliary','두 사전과 원본에서 이미 확인한 보조 구성이다. 현재 두 행을 유지하므로 채택한 기능핵 서술 보충부 ccomp를 내부 간선에 기록한다. 어절 병합 시 이 내부 간선은 없어지며 붙여쓰기만으로 compound를 부착하지 않는다.')
 if typ in {'aux_selected_control_review','aux_construction_review'}:
  return out('ccomp','residual_auxiliary_complement','사전에 기술된 결정·추측·대조 구성의 서술 보충부를 원본에서 확인했다. 현재 기능핵 기준을 적용하며 명시적으로 입증되지 않은 주어 통제를 추가하지 않는다.')
 if typ=='fixed_expression_review':
  if head in {'같','같다'} or any(d['lemma']=='같다' for d in f['direct_head_dictionary']):
   return out('fixed','residual_bound_epistemic','원본 VX의 것 같다 추측 구성이며 자유로운 지시 명사와 구별된다. 현재 기능핵을 기술적 대표로 유지한 문법화 단위의 내부 성분이다.')
  if nominal_head:return out('nmod','residual_bound_nominal','원본의 실제 명사 핵 또는 명사화된 표현 내부의 명사 관계이다. 일괄 fixed 대신 현재 성분 범위에 따른 명사 관계를 보존한다.')
 # An obligatory subject/object role must come from the source, not a suffix.
 if pred_dep and pred_head and any(d['lemma'] in {'위하다','대하다','통하다','비롯하다','불구하다','관련하다'} for d in f['inner_dictionary']):
  return out('advcl','residual_relational_predication','두 사전과 원본에서 목적·대상·수단·포함·관련 범위를 나타내는 관계 술어를 확인했다. 원본 S-COMP만으로 외부 술어의 내용절을 강제하지 않고 내부 명사 논항을 보존한다.')
 if pred_dep and pred_head and p.startswith(('VP','S')) and b=='PRN':
  return out('advcl','residual_parenthetical_clause','원본 괄호 안의 조건·목적·대조 서술이 실제 외부 술어를 수식한다. 괄호라는 이유만으로 명사 동격을 부착하지 않는다.')
 if nominal_dep and head in {'중','뿐'} and p=='VP' and f['source_head_branch']['label'].split('-')[0]=='VX':
  return out('nmod','residual_nominal_aspect_host','원본 보조 투사의 중·뿐 구성에서 실제 명사형 내용을 의존명사 핵과 구별한다. 명사형 내용을 독립 동사로 만들지 않고 현재 기술적 핵을 유지한다.')
 if b.startswith('@') and p=='S' and nominal_dep and nominal_head and not pred_head and not f['source_has_empty_predicate']:
  return out('nummod' if a['upos']=='NUM' or 'NNU' in dt else 'nmod','residual_flat_source_nominal','원본이 S 안에 직접 늘어놓은 명사·수량 표현이다. 원본 문맥의 인구 수식 범위와 현재 명사 핵을 확인했고 빈 술어를 가정하지 않는다.')
 if b=='S' and f['source_head_branch']['label'].split('-')[0]=='S' and nominal_head and not f['source_head_branch']['predicates'] and nominal_dep and (name in UNITS or head in UNITS or any(z in head for z in ['마일','조엔','억원','퍼센트']) or old=='conj'):
  return out('conj','residual_parallel_nominal_predication','원본의 병렬 S가 수량·명사 서술을 이루고 각 절의 주어·화제와 나열된 값이 대응한다. 빈 계사를 추가하지 않고 현재 명사 서술 핵들 사이의 병렬 관계를 기록한다.')
 if role=='SBJ':
  return out('csubj' if b=='S' else 'nsubj','residual_source_subject','원본의 명시적 주어 범위를 현재 HEAD와 대조했다. 은/는이나 의미역 번호만으로 주어를 정하지 않는다.')
 if role=='OBJ' and pred_head:
  return out('ccomp' if b=='S' else 'obj','residual_source_object','원본 목적어의 범주와 현재 지배 술어를 확인했다. 절 목적어와 명사구 목적어를 구별한다.')
 if role=='ADV':
  if nominal_head and not pred_head and p=='S':
   range_pair=('부터' in f['form'] and '까지' in f['head_form']) or name in {'이후','중'} and any(t in f['head_form'] for t in ['까지','중엔','동안']) or f['head_base']=='동안'
   if not range_pair:return pending('원본에서 절 전체에 붙는 부가어가 현재 다른 명사 논항·부가어를 HEAD로 삼는다. 명사 수식으로 채우면 원본의 범위가 달라지므로 HEAD 유지 조건에서 표지를 보류한다.')
  if b=='S' or pred_dep and b in {'VP','ADJP','ADVP'}:return out('advcl','residual_source_adverbial_clause','원본의 부가 범위가 독립 서술을 포함하며 현재 외부 핵에 연결된다.')
  return out('obl' if pred_head else 'nmod','residual_source_oblique','원본의 비절 명사구 부가 범위와 현재 술어/명사 핵을 구별했다.')
 # Nominal arguments of lexical/grammatical heads.
 if typ=='nominal_predicative_complement' or role=='COMP' and b!='S':
  if b=='S' and nominal_head and not pred_head and hbranch.get('predicates') and h not in hbranch['predicates']:
   return pending('원본에서 서로 다른 절에 있는 명사 성분이며 현재 HEAD는 뒤 절 술어의 내부 논항이다. 원본 보존 구조와 고정 HEAD를 유지하고 nmod·conj를 강제하지 않는다.')
  if nominal_head and not pred_head:return out('nmod','residual_nominal_complement_domain','원본의 명사 보충어가 실제 명사·의존명사 핵에 붙는다. 술어의 xcomp를 명사 내부에 강제하지 않는다.')
  if nominal_dep and ha['upos']=='ADV':return out('obl:arg','residual_postpositional_nominal','원본 ADVP의 명사 보충어와 후치사적 부사 핵의 범위를 확인했다.')
  bindings=[]
  for z in patterns:
   for variable,expr in re.findall(r'([A-Za-z]+)=(.*?)(?=\s+[A-Za-z]+=|\s+[VA](?:aux)?(?:\s|$)|$)',z['pattern']):
    ends={aliases.get(t,t) for part in re.findall(r'-([가-힣]+(?:\|[가-힣]+)*)',expr) for t in part.split('|')}
    for ar in z['arguments']:
     if ar['variable']==variable and cs&ends:bindings.append({'frame_id':z['frame_id'],'pattern':z['pattern'],'role':ar['role'],'variable':variable,'cases':sorted(cs&ends)})
  fns=[x for x in bindings if x['role']=='FNS']
  controllers=[(j,word,lbl) for j,word,lbl in f['direct_head_dependents'] if lbl in {'obj','nsubj'} and j not in f['source_span']]
  if fns and controllers:return out('xcomp','residual_nominal_secondary_predicate','사전의 결과·서술 자리와 원본 NP-COMP, 그 서술의 대상을 정하는 외부 논항을 확인했다.',{'frame_bindings':fns,'controllers':controllers})
  if bindings:return out('obl:arg','residual_selected_nominal','원본 NP-COMP와 사전의 실제 격 논항 자리가 대응한다. 선택된 사격 논항을 이차 서술로 강제하지 않는다.',{'frame_bindings':bindings})
  
  lemmas={d['lemma'] for d in f['direct_head_dictionary']}
  if lemmas&{'있다','없다','많다','적다'} and nominal_dep:
   if name in {'데'}:return out('obl:arg','residual_existential_domain','원본에 실현된 다른 주어·화제를 보존하고 데로 표시한 영역·처소를 존재 서술의 선택된 사격으로 기록한다.')
   if name in {'바'}:return out('nsubj','residual_experiential_bound_nominal','원본의 실제 의존명사 바와 그 내부 명사화 서술을 보존한다. 존재 서술의 명사 논항이며 독립 통제절로 바꾸지 않는다.')
   if name in {'아래','위','옆','안','밖','가운데'}:return out('obl:arg','residual_existential_location','원본의 존재 서술과 장소·위치 명사 보충어를 확인했다.')
   return out('nsubj','residual_existential_nominal','사전 존재·소유 서술의 명사 논항 자리와 원본 NP-COMP를 대조했다. 피서술 명사 논항을 명사 이차 서술로 강제하지 않는다.')
  if nominal_dep and (name in UNITS or any(k in name for k in ['퍼센트','포인트','달러']) or 'NNU' in dt):
   return out('obl','residual_degree_measure','원본 NP-COMP의 정도·증감·수량 명사이다. 직접 목적어나 이차 서술로 강제하지 않는다.')
  if head and 'CO' in ht and name=='데':return out('obl:arg','residual_nominal_predicate_complement','원본 NP-COMP의 데 명사구가 명사+계사 서술의 대상·영역을 보충한다. 순수 계사와 명사 술어 전체를 구별한다.')
  if patterns and nominal_dep and name in {'데','줄','바'}:
   return out('obl:arg','residual_selected_bound_nominal','원본에서 선택된 명사 보충어를 실제 의존명사 핵과 함께 보존한다. 해당 절을 의존명사의 내부에서 별도로 분석한다.')
  source_fns=[z for z in patterns if any(ar['role']=='FNS' for ar in z['arguments'])]
  if nominal_dep and source_fns and controllers and name in {'동물','문제','크로코딜린'}:
   return out('xcomp','residual_unmarked_nominal_predicative','사전의 서술·결과 자리와 원본 NP-COMP 및 외부 서술 대상을 대조했다. 표면에 격이 없는 명사 서술을 위한 원본 대응이며 격의 문자 일치를 주장하지 않는다.',{'frame_ids':[z['frame_id'] for z in source_fns],'controllers':controllers})
  if pred_head and nominal_dep and patterns and any('=N' in z['pattern'] for z in patterns):
   return out('obl:arg','residual_unmarked_selected_nominal','원본의 선택된 명사 보충어와 사전의 가능한 명사 논항 자리를 대조했다. 격 미실현·분리 표지를 유일 문형의 문자 일치로 취급하지 않는다.')

  if pred_head and cases:return out('obl:arg','residual_source_selected_case','원본 NP-COMP와 실제 사격 실현이 현재 술어의 선택된 명사 보충어를 지지한다. 문형의 유일 어의 확정과 구별한다.')
  return pending('원본 명사 보충어의 직접 사전 자리 또는 외부 서술 대상 대응을 추가 확인해야 한다.')
 # Clauses: obligatory control is a positive requirement, not merely pro-drop.
 if b=='S' or typ=='control_review' and pred_dep:
  
  if nominal_head and not pred_head:
   if p=='NP' or head in {'것','데','바','수','중','때','줄','채','뿐','한','반면','등'}:
    return out('acl','residual_source_nominal_clause','원본의 절·서술이 명사구 내부의 실제 명사 핵을 수식한다. 명사 핵과 내부 논항 범위를 보존한다.')
   if hbranch.get('has_empty_predicate') and not hbranch.get('predicates'):
    return out('conj' if old=='conj' or ending in {'으나','지만','으며','고'} else 'advcl','residual_source_predicate_ellipsis','원본의 생략 술어와 현재 승격된 잔여 성분을 확인했다. 병렬 절은 conj, 실제 배경·대조 부가절은 advcl로 보존하고 빈 술어를 출력에 추가하지 않는다. orphan을 일반 부가절에 확대하지 않는다.')
   return pending('현재 명사 HEAD는 다른 절·술어의 내부 논항에 있고 원본에서 이 절을 직접 지배하지 않는다. HEAD 유지 조건에서 acl·conj를 강제할 수 없다.')

  lemmas={d['lemma'] for d in f['direct_head_dictionary']}
  if typ=='control_review' or role in {'COMP','OBJ'}:
   if ha['upos']=='ADV' or tail in {'기+위해','기+위하여'} or f['form'] in {'위해','위하여'} and f['source_parent'].startswith('ADVP'):
    return out('advcl','residual_purpose_clause','원본의 목적 부가 범위와 위해의 내부 동사 분석을 보존한다.')
   controllers=[x for x in f['direct_head_dependents'] if x[2] in {'nsubj','obj','iobj'} and x[0] not in f['source_span']]
   if lemmas&CONTROL and controllers and not f['own_graph_subjects']:
    return out('xcomp','residual_lexical_control','사전의 개시·지속·시도 문형과 원본 범위에서 외부 논항에 종속된 서술 보충부를 확인했다.',{'controllers':controllers})
   return out('ccomp','residual_selected_clause','원본 S-COMP/S-OBJ 또는 사전의 선택절 범위를 확인했다. 명시적 주어가 없다는 이유로 필수 통제를 추정하지 않고 내용절로 기록한다.',{'clausal_frame_candidates':[z['frame_id'] for z in slots]})
  if role=='ADV':return out('advcl','residual_source_adverbial_clause','원본의 부가절 범위를 보존한다.')
  coord=bool(re.fullmatch(r'(?:으?며|고|지만|으?나|거나|든지|으?면서)',tail))
  if coord and old=='conj' and p in {'S','VP','ADJP'}:return out('conj','residual_parallel_predication','원본의 병렬 서술 범위와 대등 연결형, 보존한 접속항 HEAD를 함께 확인했다.')
  if pred_head:return out('advcl','residual_nonselected_clause','원본의 비선택 서술 범위이며 현재 외부 술어의 논항절로 분석할 근거가 없다. 수단·조건·배경 등의 부가 관계로 기록한다.')
 # Lexical predication within source VP and actual nominal heads.
 if pred_dep and nominal_head and not pred_head and (b in {'VP','ADJP','NP'} or b.startswith('@')) and adnominal(a):
  return out('amod' if a['upos']=='ADJ' and not f['own_graph_subjects'] and (f['harm_context']or{}).get('branch_category')=='ADJP' else 'acl','residual_predicative_modifier','원본의 서술·수식 범위와 실제 명사 핵을 확인했다. 어휘 형용사와 절 수식을 구별한다.')
 if pred_dep and nominal_head and not pred_head and p=='NP' and b=='NP' and any(d['form']=='의' for d in f.get('separated_case_markers',[])):
  return out('acl','residual_nominalised_quoted_title','원본의 완결 발화가 의에 의해 제목·명사 표현으로 사용되어 기사 명사를 수식한다. 외부 핵은 명사이며 내부 서술을 보존한다.')
 if b=='ADVP' and not pred_dep:return out('advmod','residual_lexical_adverb','원본의 비절 부사 수식 범위와 현재 수식 대상을 확인했다.')
 if pred_dep and pred_head and b in {'VP','ADJP','VV','VJ','VX','CV'}:
  if re.fullmatch(r'(?:고|으?며|지만|으?나|거나|든지|으?면서)',tail) and old=='conj':return out('conj','residual_parallel_predication','원본의 병렬 술어와 대등 연결형이 현재 접속항 경로를 지지한다.')
  if adnominal(a):
   if any(d['lemma'] in {'같다','듯하다'} for d in f['direct_head_dictionary']):return out('ccomp','residual_epistemic_predication','사전의 추측 구성과 원본의 서술 범위를 확인했다. 현재 기능핵 아래의 서술 보충부를 보존한다.')
   return pending('관형형 술어가 현재 다른 술어를 직접 지배소로 삼는다. 매개 명사 또는 보충부 범위를 확인해야 한다.')

  return out('advcl','residual_predicate_adjunct','원본의 비선택 술어 연결과 현재 외부 술어의 범위를 보존한다.')
 if nominal_dep and nominal_head and not pred_head:
  if p not in {'NP','PRN','NNC','NPR','NNX','NFW','DANP'} and role is None:
   if hbranch.get('has_empty_predicate') and not hbranch.get('predicates'):
    return out('orphan','residual_source_predicate_ellipsis','원본 술어 생략 뒤 남은 명사 잔여 성분을 현재 대표 핵에 연결한다. 일반 명사 수식으로 바꾸지 않는다.')
   return pending('두 명사 성분이 원본에서 같은 명사구를 이루지 않는다. 현재 HEAD를 유지한 채 nmod나 병렬 관계로 강제하지 않는다.')
  if 'PCJ' in dt and p=='NP' and head not in {'등','중','밖','뿐'}:return out('conj','residual_nominal_coordination','원본의 같은 명사구 안에서 접속 조사와 병렬 명사 성분을 확인했다. 마지막 접속항 핵을 유지한다.')
  if 'NNU' in dt or a['upos']=='NUM':return out('nummod','residual_nominal_quantity','현재 명사류 핵의 수량·측정 또는 시각을 나타내는 원본 수 표현이다.')
  if dt<={'NPR','NFW'} and head in TITLES and not cases:
   label='nmod' if name in GEO|ORG|AFFILIATIONS or any(x in name for x in ['위원회','국무부','외무부','정부','정당','신문','통신','은행','대학','연구소','노조','연맹','항공','증권','방송','그룹']) else 'flat'
   return out(label,'residual_name_or_affiliation','원본의 고유명사·직함 범위와 명사 수식을 대조했다. 사람 이름·직함 연쇄는 현재 대표 핵을 유지한 flat, 국가·기관 소속은 nmod로 구별한다.')
  if old=='flat' and dt<={'NPR','NFW'}:return out('flat','residual_source_name','원본의 명칭 영역과 비구조적 고유명 연쇄를 유지한다. 현재 대표 핵 방향을 보존한다.')
  if b=='PRN' and old=='appos':return out('appos','residual_source_apposition','원본 괄호 영역과 현재 재명명 대상의 연결을 확인했다.')
  if old=='compound' and dt&{'NNC','XSF','XPF'} and not cases and p=='NP':return out('compound','residual_source_nominal_compound','원본의 동일 명사구에서 무표지 일반명사·파생 명사 성분이 단어처럼 결합한다. 이름·격 성분과 구별한다.')
  return out('nmod','residual_source_nominal_relation','현재 명사 핵과 원본의 명사 성분 범위가 확인된다. 병렬·수량·인명·동격이 아닌 기본 명사 수식 관계를 기록한다.')
 if nominal_dep and pred_head:
  if 'NNU' in dt and p=='NP':return pending('수 표현이 현재 술어에 직접 붙어 단위 명사와의 대응을 확인해야 한다.')
  if cases&{'을','를'} and (f['propbank'] or role=='OBJ'):return out('obj','residual_case_object','실제 대격과 원본·기존 의미역의 대상 범위가 현재 술어와 대응한다.')
  return out('obl','residual_predicate_nominal_adjunct','현재 술어에 붙는 원본 명사구 범위를 확인했다. 명시된 핵심 주어·목적어·선택절과 구별되는 사격 또는 명사구 부가어이다.')
 if a['upos']=='ADV':return out('advmod','residual_lexical_adverb','실제 비절 부사 표현과 현재 수식 대상을 확인했다.')
 return pending('현재 HEAD를 유지한 간선에서 원본 성분의 직접 관계를 추가 확인해야 한다.')


GROUP_NAMES={'source_adjudication': '원본 문맥의 개별 판정', 'source_determiner': '관형사와 수량 한정', 'source_connective': '접속과 담화 부사', 'symbolic_expression': '기호·등급 표기', 'source_copula': '분리된 순수 계사', 'quoted_constituent': '인용 구성의 외적 관계', 'bound_noun_clause': '의존명사 내부 관형절', 'parallel_predication': '병렬 서술', 'source_compound_predicate': '원본의 복합 술어 내부', 'punctuation': '실제 문장부호', 'confirmed_coordination': '원본 대등접속', 'plural_case_bundle': '분리된 복수·격 표지', 'approximation': '수량 근사 표현', 'rate_marker': '단위 비율 표지', 'derived_nominal_piece': '분리된 명사 파생 성분', 'nominal_prefix': '분리된 명사 접두 성분', 'separated_function': '분리된 조사·관형 표지', 'derivational_light_verb': '분리된 용언 파생 성분', 'intra_eojeol_auxiliary': '한 표면 어절 내부 보조 구성', 'auxiliary_complement': '결정·추측·대조 구성', 'bound_epistemic': '문법화된 추측 표현', 'bound_nominal': '실제 의존명사 결합', 'relational_predication': '목적·수단·관련 서술', 'parenthetical_clause': '괄호 안 부가절', 'nominal_aspect_host': '명사형 내용과 중·뿐', 'flat_source_nominal': '원본 평면 명사·수량 표현', 'parallel_nominal_predication': '병렬 명사·수량 서술', 'source_subject': '원본 주어', 'source_object': '원본 목적어', 'source_adverbial_clause': '원본 부가절', 'source_oblique': '원본 사격·명사 수식', 'nominal_complement_domain': '명사 핵의 명사 보충어', 'postpositional_nominal': '후치사적 부사의 명사 보충어', 'nominal_secondary_predicate': '명사 이차 서술', 'selected_nominal': '사전에서 선택한 사격 논항', 'existential_domain': '존재 서술의 영역', 'experiential_bound_nominal': '존재 서술의 바 명사구', 'existential_location': '존재 서술의 장소', 'existential_nominal': '존재 서술의 명사 논항', 'degree_measure': '정도·증감·수량', 'nominal_predicate_complement': '명사 술어의 영역 보충어', 'selected_bound_nominal': '선택된 데·줄·바 명사구', 'unmarked_nominal_predicative': '무표지 명사 이차 서술', 'unmarked_selected_nominal': '격 미실현·분리된 선택 논항', 'source_selected_case': '원본의 선택된 사격', 'source_nominal_clause': '원본 명사구 내부 절', 'source_predicate_ellipsis': '원본 술어 생략의 잔여 구조', 'purpose_clause': '목적 부가절', 'lexical_control': '사전과 원본이 지지하는 통제', 'selected_clause': '선택된 내용절', 'nonselected_clause': '비선택 배경·수단·조건 서술', 'predicative_modifier': '관형 서술·어휘 수식', 'nominalised_quoted_title': '완결 발화의 제목 수식', 'lexical_adverb': '어휘 부사 수식', 'epistemic_predication': '추측 서술 보충부', 'predicate_adjunct': '술어 연결 부가절', 'nominal_coordination': '명사 병렬', 'nominal_quantity': '명사 수량·서수', 'name_or_affiliation': '인명·직함과 소속', 'source_name': '원본 고유명 연쇄', 'source_apposition': '원본 명사 동격', 'source_nominal_compound': '원본 명사 복합어', 'source_nominal_relation': '원본 명사 관계', 'case_object': '원본·의미역이 지지하는 목적어', 'predicate_nominal_adjunct': '술어의 명사구 부가어', 'nominal_copular_coordination': '계사가 결합한 병렬 명사', 'temporal_limit_clause': '시점 상한·하한 서술', 'inclusive_range_clause': '열거 표현의 포함 범위'}

def pending_kind(f):
 tags=set(f['ha']['xpos'].split('+'))
 if tags & {'PAD','PAN','PCA'} and not tags & NOUN_TAGS and not pred(f['ha']):return '분리된 조사·표지 핵과 원본 범위'
 if f['a']['xpos']=='XPF':return '접두 성분의 현재 부착 범위'
 if f['ha']['upos'] in {'ADV','CCONJ','SCONJ'} or tags & {'ADV','ADC','DAN'}:return '부사·관형사 핵과 원본 지배 범위'
 return '술어 대신 명사 성분을 가리키는 HEAD'

def stdict_evidence(snapshot,queries):
 out=[]
 for word in sorted(queries):
  t=snapshot['terms'].get(word)
  assert t and t['status']!='retrieval_failed',('unverified_dictionary_query',word)
  refs=[]
  for ent in t['entries']:
   for idx,sense in enumerate(ent.get('senses',[])):
    refs.append({'query':word,'word_no':ent['word_no'],'headword':ent['headword_label'],'url':ent['url'],'sense_index_in_snapshot':idx,'sense_example_id':sense.get('sense_example_id'),'pos':sense['pos'],'common_frame':sense.get('common_frame',''),'grammar':sense.get('grammar',[]),'definition':sense['text'],'sense_status':'dictionary_sense_candidate_checked_with_original_not_uniquely_assigned'})
  out.append({'query':word,'status':t['status'],'references':refs})
 return out

def make_plan(result,heads,work,dictionary,propbank,penn):
 from validate_penn_dependency_heads import verify_raw_constituency
 fs=list(map(json.loads,(work/'features.jsonl').open()));assert len(fs)==3773
 std=json.loads((work/'stdict/entries.json').read_text());assert not std['errors']
 manual={key(e):e for e in json.loads((ROOT/'resources/residual-deprel-adjudications.json').read_text())['records']}
 raw_stats=collections.Counter();verify_raw_constituency(penn,propbank,raw_stats)
 D=Dictionary(dictionary);norms={**NORMAL,'가깝어지다':'가까워지다','낮어지다':'낮아지다','다르어지다':'달라지다','약하어지다':'약해지다','익숙하어지다':'익숙해지다','펼치어지다':'펼쳐지다'}
 plan=[]
 for f in fs:
  ds=[d for d in f['direct_head_dictionary'] if d.get('lemma')]
  inner=[d for d in f['inner_dictionary'] if d.get('lemma')]
  selector=(f.get('governing_predicate')or{}).get('lookups',[])
  selector=[d for d in selector if d.get('lemma') and d['lemma']!='이다']
  normalizations=[];extra=[]
  for d in ds+inner+selector:
   w=d['lemma']
   if w in norms:
    extra+=summarize_lookup([D.lookup(norms[w])]);normalizations.append({'native_citation':w,'lookup_lemma':norms[w],'native_annotation_changed':False})
  c=initial_candidate(f,None,manual.get(key(f)))
  manual_terms=manual.get(key(f),{}).get('lookup_terms',[])
  manual_dictionary=summarize_lookup([D.lookup(w) for w in manual_terms])
  queries=set(manual_terms)|{d['lemma'] for d in ds+inner+selector+extra if d.get('lemma') and d['lemma']!='이다'}
  # Functional morphemes are looked up as such, separately from a lexical predicate.
  if f['initial_rule']=='function_word_review':
   qs=[x for x,t in zip(f['a']['lemma'].split('+'),f['a']['xpos'].split('+')) if t in {'XSF','XPF','PAD','PAN','PAU','PCA'}]
   queries|={q for q in qs if q in std['terms']}
  if f['head_base'] in {'것','데','바','수','중','때','줄','채','뿐','한','반면','등'}:queries.add(f['head_base'])
  sejong=list(ds or selector)
  for d in list(sejong):
   if d['lemma'] in norms:sejong+=summarize_lookup([D.lookup(norms[d['lemma']])])
  statuses=[d['status'] for d in sejong]
  specific=c['facts'].get('frame_bindings',[])
  p={**{k:f[k] for k in ['source_sent_id','sent_id','split','token_id','form','head','head_form','text','initial_rule']},
   'status':'supported' if c['label']!='_' else 'context_review','proposed_deprel':c['label'],'rule':c['rule']+'__'+c['label'].replace(':','_') if c['label']!='_' else c['rule'],'decision_rule':c['rule'],'group':GROUP_NAMES[c['rule'].removeprefix('residual_')] if c['label']!='_' else pending_kind(f),'reason':c['reason'],'decision_facts':c['facts'],
   'dictionary_first':True,'governing_dictionary':sejong,'direct_head_dictionary':ds,'inner_dictionary':inner,'restored_dictionary_candidates':extra,'construction_dictionary':manual_dictionary,'lookup_normalizations':normalizations,
   'prediction_due_to_Sejong_entry_absence':bool(statuses) and all(t=='predicate_absent' for t in statuses),
   'dictionary_frame_status':'specific_source_case_frame_correspondence' if specific else 'possible_frames_present_source_relation_decided_separately' if any(d.get('candidate_frame_ids') for d in sejong) else 'entry_present_without_frames' if any(d['status']=='entry_without_frames' for d in sejong) else 'entry_absent_source_based_prediction' if statuses and all(t=='predicate_absent' for t in statuses) else 'no_lexical_selector_applicable_to_this_nominal_or_grammatical_relation',
   'selected_frame_evidence':specific,'possible_direct_frames':f['direct_frame_patterns'],'stdict_evidence':stdict_evidence(std,queries),'original_span':f['source_span'],'original_category':f['source_branch'],'original_parent':f['source_parent'],'original_parent_span':f['source_parent_span'],'original_local_projection':f['original_local_projection'],'original_context':f['source_context'],'harmonised_context':f['harm_context'],'existing_PropBank':f['propbank'],'source_PropBank_roles':f['source_propbank_roles'],
   'current_token_unit':'two_rows_with_no_surface_space' if f['joined_surface_tokens'] else 'distinct_surface_tokens' if f['joined_surface_tokens'] is False else 'surface_boundary_not_inferred',
   'HEAD_changed':False,'original_11_fields_changed':False,'new_empty_nodes':0,'new_PropBank_roles':0,'unique_dictionary_sense_claimed':False}
  plan.append(p)
 assert len({key(p) for p in plan})==3773
 write_jsonl(work/'plan.jsonl',plan)
 summary={'targets':3773,'supported':sum(p['status']=='supported' for p in plan),'remaining':sum(p['status']!='supported' for p in plan),'by_relation':dict(collections.Counter(p['proposed_deprel'] for p in plan if p['status']=='supported')),'by_initial_rule':{},'by_rule':dict(collections.Counter(p['rule'] for p in plan if p['status']=='supported')),'remaining_groups':dict(collections.Counter(p['group'] for p in plan if p['status']!='supported')),'raw_Penn_constituency_verification':dict(raw_stats),'stdict_queries':len({t['query'] for p in plan for t in p['stdict_evidence']}),'all_dictionary_queries_retrieved':all(t['status']!='retrieval_failed' for p in plan for t in p['stdict_evidence']),'all_HEADs_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0,'existing_public_k_ud_guideline_modified':False}
 for typ in sorted({p['initial_rule'] for p in plan}):
  group=[p for p in plan if p['initial_rule']==typ];summary['by_initial_rule'][typ]={'targets':len(group),'supported':sum(p['status']=='supported' for p in group),'remaining':sum(p['status']!='supported' for p in group)}
 write_json(work/'plan-summary.json',summary)
 with (work/'decisions.csv').open('w',encoding='utf-8-sig',newline='') as h:
  columns=['source_sent_id','sent_id','split','token_id','form','head','head_form','initial_rule','status','proposed_deprel','group','dictionary_frame_status','reason','text'];w=csv.DictWriter(h,fieldnames=columns,extrasaction='ignore');w.writeheader();w.writerows(plan)
 print(json.dumps(summary,ensure_ascii=False,indent=2));return plan

def write_jsonl(path,records):
 with path.open('w') as f:
  for x in records:f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')

def dictionary_links(heads,result,plan):
 # Add a new example table to the existing linked copy, never to the input dictionary.
 path=heads/'sejong-valency-with-penn-dependency-examples.sqlite';db=sqlite3.connect(path)
 original={n:db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0] for (n,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='residual_relation_examples'")}
 db.execute('CREATE TABLE IF NOT EXISTS residual_relation_examples(source_sent_id TEXT,token_id INTEGER,sent_id TEXT,split TEXT,head INTEGER,proposed_deprel TEXT,status TEXT,source_span_json TEXT,dictionary_candidates_json TEXT,evidence_json TEXT,PRIMARY KEY(source_sent_id,token_id))')
 for p in plan.values():db.execute('INSERT OR REPLACE INTO residual_relation_examples VALUES(?,?,?,?,?,?,?,?,?,?)',(p['source_sent_id'],p['token_id'],p['sent_id'],p['split'],p['head'],p['proposed_deprel'],p['status'],json.dumps(p['original_span']),json.dumps(p['governing_dictionary'],ensure_ascii=False),json.dumps(p,ensure_ascii=False)))
 assert db.execute('SELECT count(*) FROM residual_relation_examples').fetchone()[0]==3773
 for n,count in original.items():assert db.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0]==count
 db.commit();assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok';db.close()
 write_json(result/'residual-dictionary-validation.json',{'passed':True,'examples':3773,'new_table':'residual_relation_examples','original_table_counts':original,'original_tables_and_examples_preserved':True,'input_Sejong_dictionary_unchanged':True})

def apply(result,heads,work):
 from assess_deprels import export_review_tables
 if (result/'residual-rejudgment-summary.json').exists():return validate(result,heads)
 plan={key(e):e for e in map(json.loads,(work/'plan.jsonl').open())};assert len(plan)==3773
 before=json.loads((result/'summary.json').read_text());assert before['counts']['context_review']==3773 and before['counts']['policy_review']==0
 report=json.loads((work/'plan-summary.json').read_text());report.update(status='user_authorized_and_applied',before_data_fingerprints={p.name:sha(p) for p in (result/'data').glob('*.conllu')},before_decisions_fingerprint=sha(result/'token-decisions.jsonl'),frozen_head_layer_fingerprints={p.name:sha(p) for p in (heads/'data').glob('*.conllu')},counts_before=before['counts'],head_output_relative_to_deprel='../'+heads.name)
 write_json(work/'before-summary.json',before);write_json(work/'before-validation.json',json.loads((result/'validation.json').read_text()))
 stage=work/'apply-stage';stage.mkdir();(stage/'data').mkdir()
 names=['token-decisions.jsonl','proposals.jsonl','review.jsonl','dictionary-example-links.jsonl'];handles={n:(stage/n).open('w') for n in names}
 counts=collections.Counter();labels=collections.Counter();rules=collections.Counter();oldlabels=collections.Counter();diffs=collections.Counter();sentences={};adopted={};rule_specs={}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in plan:
   p=plan[k];assert (e['form'],e['head'],e['proposed_deprel'],e['status'])==(p['form'],p['head'],'_','context_review')
   fields=['status','rule','group','reason','candidates','proposed_deprel','dictionary'];e['initial_residual_assessment']={f:e[f] for f in fields}
   e.update({f:p[f] for f in ['status','reason','proposed_deprel']});e['residual_rejudgment']=p;e['dictionary']=p['governing_dictionary']
   if p['status']=='supported':e.update(rule=p['rule'],group=p['group'],candidates=[p['proposed_deprel']]);rule_specs[p['rule']]={'id':p['rule'],'status':'supported','label':p['proposed_deprel'],'group':p['group'],'reason':p['reason']}
   else:e['candidates']=[]
   adopted[k]=e;line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
  handles['token-decisions.jsonl'].write(line);handles['proposals.jsonl' if e['status']=='supported' else 'review.jsonl'].write(line)
  counts['tokens']+=1;counts[e['status']]+=1;rules[e['rule']]+=1;oldlabels[e['original_deprel']]+=1
  if e['status']=='supported':labels[e['proposed_deprel']]+=1;diffs['label_retained' if e['original_deprel']==e['proposed_deprel'] else 'label_changed']+=1
  sentences[e['source_sent_id']]=sentences.get(e['source_sent_id'],True) and e['status']=='supported'
 assert set(adopted)==set(plan);linked=set()
 for line in (result/'dictionary-example-links.jsonl').open():
  e=json.loads(line);k=key(e)
  if k in adopted:
   a=adopted[k];e.update({f:a[f] for f in ['status','proposed_deprel','candidates','reason','dictionary']});e.update(residual_rejudgment=plan[k],argument_span=plan[k]['original_span']);linked.add(k);line=json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n'
  handles['dictionary-example-links.jsonl'].write(line)
 for k in sorted(set(plan)-linked):
  a=adopted[k];p=plan[k];e={f:a[f] for f in ['source_sent_id','sent_id','source_file','split','token_id','form','head','proposed_deprel','status','dictionary','candidates','reason','text']};e.update(residual_rejudgment=p,argument_span=p['original_span'],example_usage='dependency_relation_evidence_not_new_PropBank_annotation');handles['dictionary-example-links.jsonl'].write(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n')
 for h in handles.values():h.close()
 changes=targets=0
 for path in sorted((result/'data').glob('*.conllu')):
  sid=None;out=[]
  for line in path.read_text().splitlines(keepends=True):
   if line.startswith('# source_sent_id = '):sid=line.strip().split(' = ',1)[1]
   if line.strip() and not line.startswith('#'):
    r=line.rstrip('\n').split('\t');k=sid,int(r[0]);assert len(r)==12
    if k in plan:
     p=plan[k];assert r[11]=='_' and int(r[10])==p['head'];r[11]=p['proposed_deprel'];line='\t'.join(r)+'\n';targets+=1;changes+=p['status']=='supported'
   out.append(line)
  (stage/'data'/path.name).write_text(''.join(out));counts['files']+=1
 counts['sentences']=len(sentences)
 for state in ['supported','context_review','policy_review']:counts[state]+=0
 assert targets==3773 and changes==report['supported'] and counts['context_review']==report['remaining'] and counts['supported']==128268+changes
 report['counts_after']=dict(counts)
 summary=dict(before);summary.update(counts=dict(counts),supported_labels=dict(labels),original_labels=dict(oldlabels),supported_vs_original=dict(diffs),sentence_status={'fully_supported':sum(sentences.values()),'has_review':sum(not x for x in sentences.values())})
 for r in summary['rules']:r['tokens']=rules[r['id']]
 for r in rule_specs.values():r['tokens']=rules[r['id']];summary['rules'].append(r)
 summary['residual_rejudgment']={k:v for k,v in report.items() if not k.endswith('fingerprints') and k!='before_decisions_fingerprint'}
 write_json(stage/'summary.json',summary);write_json(stage/'residual-rejudgment-summary.json',report);write_jsonl(stage/'residual-rejudgment.jsonl',plan.values())
 examples=json.loads((result/'examples.json').read_text())
 for rule in {e['rule'] for e in adopted.values()}:examples[rule]=sorted((e for e in adopted.values() if e['rule']==rule),key=lambda e:(len(e['text']),key(e)))[:2]
 write_json(stage/'examples.json',examples)
 # All staging assertions pass before any corpus file is replaced.
 for n in names+['summary.json','residual-rejudgment-summary.json','residual-rejudgment.jsonl','examples.json']:os.replace(stage/n,result/n)
 for p in (stage/'data').iterdir():os.replace(p,result/'data'/p.name)
 (stage/'data').rmdir();stage.rmdir();export_review_tables(result,summary);dictionary_links(heads,result,plan);return validate(result,heads)

def validate(result,heads=None):
 if (result/'open-head-rejudgment-summary.json').exists():
  from rejudge_open_heads import validate as validate_current
  return validate_current(result,heads)
 report=json.loads((result/'residual-rejudgment-summary.json').read_text());heads=heads or result/report['head_output_relative_to_deprel'];plan={key(e):e for e in map(json.loads,(result/'residual-rejudgment.jsonl').open())};assert len(plan)==3773
 back=hashlib.sha256();decisions={};states=collections.Counter();pending=set()
 allowed={r['label'] for r in json.loads((result/'summary.json').read_text())['guide_inventory']}
 for line in (result/'token-decisions.jsonl').open():
  e=json.loads(line);k=key(e);states[e['status']]+=1
  if k in plan:
   p=plan[k];assert e['residual_rejudgment']==p and (e['head'],e['proposed_deprel'],e['status'])==(p['head'],p['proposed_deprel'],p['status'])
   old=dict(e);old.pop('residual_rejudgment');old.update(old.pop('initial_residual_assessment'));line=json.dumps(old,ensure_ascii=False,separators=(',',':'))+'\n'
  if e['proposed_deprel']=='_':assert e['status']=='context_review';pending.add(k)
  else:assert e['status']=='supported' and e['proposed_deprel'] in allowed
  back.update(line.encode());decisions[k]=(e['head'],e['proposed_deprel'])
 assert back.hexdigest()==report['before_decisions_fingerprint'],'decision_preimage_mismatch'
 labels=collections.Counter();changed=targets=files=sentences=0
 for path in (result/'data').glob('*.conllu'):
  assert sha(heads/'data'/path.name)==report['frozen_head_layer_fingerprints'][path.name];sid=None;oldlines=[]
  current=list(blocks(path));original=list(blocks(heads/'data'/path.name));assert len(current)==len(original)
  for (h,rs),(hh,rr) in zip(current,original):
   assert {k:v for k,v in h.items() if k in hh and k!='columns'}=={k:v for k,v in hh.items() if k!='columns'}
   assert set(h)-set(hh)=={'deprel_assessment','assessment_column_12'} and h['columns']==hh['columns']+' DEPREL_PROPOSED'
   assert [r[:11] for r in rs]==rr;sentences+=1
   hd={int(r[0]):int(r[10]) for r in rs};assert sum(h==0 for h in hd.values())==1
   for r in rs:
    j=int(r[0]);assert (r[11]=='root')==(hd[j]==0);seen=set()
    while j:assert j not in seen;seen.add(j);j=hd[j]
  for line in path.read_text().splitlines(keepends=True):
   if line.startswith('# source_sent_id = '):sid=line.strip().split(' = ',1)[1]
   if line.strip() and not line.startswith('#'):
    r=line.rstrip('\n').split('\t');assert len(r)==12;k=sid,int(r[0]);assert decisions[k]==(int(r[10]),r[11]);labels[r[11]]+=1
    if k in plan:targets+=1;changed+=r[11]!='_';r[11]='_';line='\t'.join(r)+'\n'
   oldlines.append(line)
  assert hashlib.sha256(''.join(oldlines).encode()).hexdigest()==report['before_data_fingerprints'][path.name];files+=1
 assert targets==3773 and changed==report['supported'] and labels['_']==report['remaining'] and len(decisions)==132041
 reviews=list(map(json.loads,(result/'review.jsonl').open()));assert {key(e) for e in reviews}==pending and len(reviews)==len(pending)
 for p in plan.values():assert all(t['status']!='retrieval_failed' for t in p['stdict_evidence']) and not p['HEAD_changed'] and not p['new_PropBank_roles']
 proof={'passed':True,'targets':3773,'newly_attached':changed,'remaining':labels['_'],'current_unassigned':labels['_'],'counts':{'files':files,'sentences':sentences,'tokens':sum(labels.values())},'all_HEADs_and_original_11_fields_preserved':True,'all_headers_and_non_target_labels_preserved':True,'pre_application_data_and_decision_records_exactly_reconstructed':True,'actual_column_12_matches_all_decision_records':True,'review_list_exactly_matches_remaining_unassigned':True,'all_graphs_single_root_acyclic':True,'raw_Penn_source_verified':report['raw_Penn_constituency_verification'],'existing_PropBank_and_constituency_preserved':True,'new_empty_nodes':0,'new_PropBank_roles':0}
 write_json(result/'residual-rejudgment-validation.json',proof)
 prior=json.loads((result/'validation.json').read_text());prior.setdefault('states_before_residual_rejudgment',dict(prior['states']));
 for st in ['supported','context_review','policy_review']:states[st]+=0
 if prior.get('quotation_rejudgment'):prior['quotation_rejudgment']['stage']='quotation_application_before_residual_rejudgment'
 prior.update(states=dict(states),residual_rejudgment=proof,passed=True,current_unassigned=labels['_'],current_remaining=labels['_']);write_json(result/'validation.json',prior)
 return proof

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['result','heads','work','dictionary','propbank','harmonised','penn']:p.add_argument('--'+name,type=Path,required=name in {'result','heads'})
 p.add_argument('--prepare',action='store_true');p.add_argument('--apply',action='store_true');p.add_argument('--validate',action='store_true');a=p.parse_args()
 if a.prepare:load(a.result,a.heads,a.propbank,a.harmonised,a.dictionary,a.work)
 elif a.apply:print(json.dumps(apply(a.result,a.heads,a.work),ensure_ascii=False,indent=2))
 elif a.validate:print(json.dumps(validate(a.result,a.heads),ensure_ascii=False,indent=2))
 else:make_plan(a.result,a.heads,a.work,a.dictionary,a.propbank,a.penn)
