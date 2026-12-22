#!/usr/bin/env python3
"""Consolidate adopted head rules, label proposals and actual unassigned edges."""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path

from corpus_io import blocks
import build_site as ui

ROOT = Path(__file__).resolve().parents[1]
GROUPS = [
    ("보조용언 기능핵 내부", ["aux_confirmed_policy", "aux_nominal_modal_policy"], "ccomp 확장안 2,774건을 제안 목록에 보관; 자료에는 미적용"),
    ("인용 기능핵 내부", ["quotation_functional_head"], "인용 표지에서 내부 내용 핵으로 향하는 간선의 표지 정의 미정"),
    ("연결 범위·문법 기능", ["scope_review"], "현재 간선의 직접 논항·관형·부가·생략 관계 판정이 남음"),
    ("명사 결합·이름·동격", ["nominal_structure_review"], "nmod·compound·flat·appos 또는 병렬의 범위 구별이 남음"),
    ("선택절과 필수 통제", ["control_review"], "주어 생략과 필수 통제를 구별해 ccomp/xcomp를 판정해야 함"),
    ("생략·단편·삽입", ["ellipsis_review"], "orphan·parataxis·appos 등의 실제 구문 관계가 남음"),
    ("한 표면 어절 내부", ["aux_intra_eojeol"], "현재 두 행을 보존한 내부 분석; 어절 단위와 내부 간선 처리 원칙이 남음"),
    ("명사 서술 보충어", ["nominal_predicative_complement"], "이차 서술·사격 논항·문법화된 명사 성분을 구별해야 함"),
    ("의존명사·고정 표현", ["fixed_expression_review"], "실제 명사 핵과 문법화된 구성 내부 성분을 구별해야 함"),
    ("분리 기능어·접사", ["function_word_review"], "case·mark·cop·goeswith 등의 실제 형태 기능과 범위가 남음"),
    ("추가 보조 구성·선택절", ["aux_selected_control_review", "aux_construction_review"], "주어·통제 대응 8건과 구성·어휘 대응 6건이 남음"),
]
STATIC = [
    ("개체명 내부의 첫 성분과 괄호 설명", [
        "내부 통사적 핵을 정하기 어려운 인명·지명·기관명 등 하나의 다단어 개체명은 첫 성분을 기술적 대표로 두고 나머지 이름 성분을 직접 flat으로 연결한다. 이름에 인접한 국가·기관 소속과 직함은 명칭 내부와 구별한다. 너멀_1 → 앤드루스_2(flat), 아태국장은_4 → 너멀_1(nmod), 아태국장은_4 → UNEP_3(nmod)이다. 기술적 대표 선택은 첫 성분의 의미적 지배를 주장하지 않는다.",
        "괄호 안 명사 설명·약칭은 선행 표현의 실제 핵에 연결한다. 오염기준지수_24 → PSI_26(appos)이며 괄호_25·27은 PSI_26의 punct이다. 이름 내부와 괄호 설명을 뒤 직함·수량 명사의 별도 수식어로 흩어 놓지 않는다. 동격 약칭은 appos, 나이·수량·시간 설명은 문맥의 기능을 구별하며, 괄호 안의 실제 주어·목적어·부가절은 본절 관계를 보존한다.",
        "Penn의 고유명 연쇄 후보1,539곳을 대조해 개체명1,183범위를 정리했고, 괄호1,184쌍 중 명사 설명1,152범위와 통사적 삽입32범위를 구별했다. 1,254문장3,171행에서 HEAD2,741셀·DEPREL2,104셀을 수정했다. 원본 구구조·기존 의미역과 원래10열을 보존하고 사전 용례·현재 간선 및 직전 자료의 정확 복원을 검증한다.",
    ]),
    ("KLUE 동일 층위 접속항 직접 연결과 지침 반영(V6)", [
        "사용자 확정 기준에 따라 같은 층위의 앞 접속항을 마지막 대표 핵에 각각 conj로 직접 연결한다. 정부_2와 국회_4는 지방자치단체가_6에 직접 연결하고, 첫 쉼표_3은 국회_4, 둘째 쉼표_5는 지방자치단체가_6의 punct로 둔다. 대표 핵의 외부 nsubj는 나서라고_10에 유지한다. 이는 같은 열거 내부의 중간 접속항 경로 보존 기준을 대체하며, 접속항 내부 수식과 별도 하위 범위를 평탄화하지 않는다.",
        "KLUE V5의 conj 연결 집합 4,754개를 점검하여, 기존 대표가 마지막이고 두 silver의 열거 경계가 같은 층위로 확인된 쉼표 열거 429개에 적용했다. 428문장의 HEAD 714개를 바꾸고 모든 DEPREL과 원래 10열을 보존했다. 확인한 쉼표 1,143개는 모두 뒤 접속항에 올바르게 연결되어 있었다. 혼합·경계 미확정 348개, 마지막이 아닌 대표 135개, 계층 6개, 인용·괄호 하위 집합 1개는 범위 검토로 보존했으며 두 항 구성 3,835개는 이미 직접 연결이다. silver는 의존구조에서 유도된 자료이며 독립적인 정답으로 취급하지 않는다.",
        "첨부 Beamer 원문을 V6의 실제 예문 간선과 대조하고 직접 연결·분리 조사·SSM 대응 잔여항의 이전 분석을 갱신했다. 접근성, 물의 수압, 방의 크기도 적당했어요와 비엔나, 프라하, 파리를 2주간 여행했는데요를 KLUE에서 추가하여 접속항 내부 수식과 외부 주어·목적어 기능을 구별한다. 원본과 HEAD가 다른 간선은 위쪽 copper, 현재 간선은 아래쪽 grassy로 표시하고 위쪽 표지의 마스킹은 유지한다. 이번 지침 편집은 데이터·품사·어의·의미역을 새로 변경하지 않으며 PDF 생성과 GitHub 업로드를 하지 않는다.",
    ]),
    ("마지막 접속항 직접 연결", [
        "같은 접속 구성의 앞선 접속항은 마지막 접속항의 현재 핵에 conj로 직접 연결한다. 정부·국회·지방자치단체가의 열거는 지방자치단체가 → 정부, 지방자치단체가 → 국회이며 첫 쉼표는 국회, 둘째 쉼표는 지방자치단체가의 punct이다. 쉼표가 전체 마지막 접속항으로 일괄 이동하는 것은 아니다.",
        "Penn의 기존 conj 사슬 842행을 556문장에서 직접 연결로 바꿨다. 기존 conj 구성의 마지막 대표와 바깥 연결을 유지하며, 논항·수식·보조·인용 기능핵 내부 연결, 모든 문장부호, 원래10열·원본/통합 구구조·PropBank 의미역은 보존했다. 사전 문형 후보와 원본 문맥을 용례에 연결하고 직전 자료의 정확 복원과 전체 단일 루트·순환 부재를 검사한다.",
        "실제 Penn 예문 법무장관 및 재무, 공보장관은 유임됐다에서는 공보장관은_5 → 법무장관_1(conj), 공보장관은_5 → 재무_3(conj), 공보장관은_5 → 쉼표_4(punct)이다. 원본 구구조의 내부 계층은 별도 증거로 그대로 보존하며 새 논항·빈 노드·의미역을 추가하지 않는다.",
    ]),
    ("KLUE 분리 조사·대응 잔여항의 적용 기준(V5)", [
        "사용자가 KLUE에서 문장부호 때문에 떨어진 일반 조사도 인용 표지와 같은 핵 방향으로 처리하도록 채택했다. 현재 KLUE V5의 방향은 외부 지배소 → 분리 조사 → 체언·명사적 인용 핵이며 내부 내용 간선은 case이다. 조사는 원래 체언 구성의 nsubj·obj·obl·obl:arg·nmod 등 외부 기능을 이어받는다. 보편 UD의 명사 핵 → 조사(case)와 다른 프로젝트 정의 확장임을 명시한다. 이 절은 KLUE 적용 기록이며 아래 Penn 집계를 대체하지 않는다.",
        "보컬 전쟁 : 신의 목소리에서는 벌였다_19 → 에서_11(obl) → 전쟁_6(case)이다. 목소리_9는 주제목 전쟁_6의 appos로 남는다. 본 명사의 내부 수식·논항·짝 부호는 내용 쪽에 남기며 전체 구성 밖의 conj·cc·열거 쉼표만 새 조사 대표를 따른다. 외부 지배소가 명사인 속격 구성을 모두 술어의 obl로 바꾸지 않는다.",
        "KLUE 11,974문장·163,945토큰을 검사했다. 순수 J 형태 1,373개와 그 밖의 기존 case 2개를 합친 1,375개 기록을 대조하여 일반 분리 조사 1,258개를 승격했다. 인용 58개, 접속 51개, 관형 인용 검토 4개, 문장부호 경계 없는 3개, 계사형 1개는 일반 조사 승격 대상과 구별한다. 접속 표지의 cc 기능은 유지하되 외부 대표가 바뀐 경우 해당 HEAD만 함께 이동할 수 있다. 제목 뒤 는의 native ETM 1개는 문맥상 화제 조사로 판정하되 원래 태그를 보존했다.",
        "괄호의 마지막 단어를 무조건 의미 핵으로 선택하지 않는다. 회사 이름·학생·순유출·카페인·조사·9월의 본 명사와 괄호 설명이 외부에 분산된 6개 문맥은 원문 범위를 먼저 복원했다. 현재 PUNCT로 분리된 퍼센트·단위 기호 뒤 조사에도 동일한 연결 기준을 적용하되 기존 형태·품사·토큰은 변경하지 않았다.",
        "orphan은 이후 동등 구와 실제 지배소가 확인되는지 조사·기능·어순·논항구조를 함께 대조한다. SSM 문장에서는 유발하는_15가 슈퍼마켓은_8·소매점은_12의 nsubj를 직접 취하고, 감소를_14 → 8.09개의_13(nmod) → 6.84개_9(conj)로 수량 병렬을 연결한다. 쉼표_10은 뒤 수량 접속항_13을 따른다. orphan을 다른 orphan의 HEAD만 보고 재귀적으로 복제하지 않는다.",
        "KLUE의 현행 orphan 6행을 모두 재검토해 위 1행을 해소했다. 의료 체험의 목적격·주격이 일치하지 않는 생략 1행과 교통 안내의 생략된 가는 차량 범위 4행은 같은 실제 술어로 확정할 수 없어 보존했다. 세종 유발하다 문형과 수정 Penn yu-pal.01, 실제 표준국어대사전 확인 사본·국립국어원 설명을 함께 사용했다. 유발하다의 기존 전체 항목 조회 실패는 성공으로 바꾸지 않았고 의미역도 새 gold로 부여하지 않았다.",
    ]),
    ("KLUE 기반 Beamer 지침 검토본의 범위", [
        "「다시 쓰는 UD 지침」 Beamer 검토본은 대표저자 박정열의 공동집필 논의 자료이다. KLUE의 현재 klue-title-cop-shared-v4를 고정 기준으로 사용하며, 이 문서 생성 자체로 Penn·KLUE 자료나 공개 지침을 추가 수정하지 않는다. 모든 슬라이드 예문은 KLUE에서만 추출한다.",
        "보편 UD의 첫 접속항·내용 술어·비동사 술어 핵과 현재 채택한 마지막 접속항·뒤 보조용언·분리 계사 기능핵을 구별한다. 현행 역방향 cop와 기능핵 아래 ccomp는 명시적인 정의 확장이다. 표준 UD와 동일한 구조라고 설명하지 않는다.",
        "부제 앞의 주제목 핵은 사용자 채택 기준이며 현재 부제 내부 핵에 appos를 기록했다. 엄격한 명사 동격과 부제의 보충 기능이 항상 동일 지시 조건을 만족하는지는 미적용 정의 확장 논의로 남긴다.",
        "첫의 수식 범위와 amod/det 표지의 일관성, iobj와 obl:arg의 핵심성 진단, :outer의 절 술어 조건, KLUE 수 있다와 Penn 기능핵 ccomp의 통일 범위는 각각 별도 검토 과제이다. 현행 표지를 보여 준 사실을 최종 합의로 처리하지 않는다.",
        "표지가 없는 관계는 KLUE의 경계 사례로 설명한다. clf·expl·fixed·goeswith·list·reparandum 등의 긍정 예시를 만들기 위해 임의의 새 주석을 부여하지 않는다. 참조 지침 66항목은 보편 기본 관계 37개와 하위 표지 29개이며 모든 하위 표지의 한국어 적용을 미리 가정하지 않는다.",
        "사전 항목·어의·문형·조회 실패를 구별하고 수정 Penn PropBank 대응을 보조 근거로 보존한다. 세종 AGT·THM과 PropBank A0·A1을 nsubj·obj로 일대일 치환하거나 KLUE gold 의미역을 새로 만들지 않는다.",
    ]),
    ("문장부호 뒤 형식형태소와 orphan의 현재 기준", [
        "문장부호로 분리된 일반 조사·격기능 지표는 외부 지배소 → 조사 → 체언이다. 조사 토큰은 체언이 맡던 외부 nsubj·obj·iobj·obl·obl:arg·nmod 등의 기능을 이어받고 내부 체언에 case를 부착한다. 문장부호 자체를 지배소로 삼거나 가장 가까운 괄호 속 단어로 의미 핵을 바꾸지 않는다. 유럽연합(EU)의에서는 의 → 유럽연합(case)이며 EU의 동격과 괄호 범위는 보존한다.",
        "분리 로·으로도 내부 체언에는 case를 사용한다. 보고 → 로(xcomp) → 이단자(case)에서 전체 명사 보어의 외부 xcomp는 그대로이다. 단순 사격이면 외부 obl·obl:arg, 속격이면 nmod 등으로 구별한다. 이전 분리 표지 단계의 내부 xcomp/ccomp/nmod 기록은 이 후속 기준으로 대체한다. 인용·명명 표지의 실제 내용 ccomp/xcomp/nmod와 계사 내부 cop는 각 형태의 실제 기능으로 유지한다.",
        "접사까지 case를 일괄 확대하지 않는다. 직접 관련/됐다고는 원본의 어휘적 관련 서술과 compound:lvc 파생 관계를 보존하며 됐다고를 별도 인용 조사 고로 재분류하지 않는다. native NOUN인 론·성·식·제 등은 어휘 파생·명사 결합으로 확인하여 보존한다. 당의 표준국어대사전 접미사 기술과 native PAU는 출처별로 남기고, 격기능 표현의 외부 대표 선택을 사전 품사 변경과 구별한다. 체언과 조사 사이에 문장부호가 없는 기존 한 어절을 새 노드로 나누지 않는다.",
        "Penn의 형식형태소만으로 된 전체2,200토큰 중 문장부호 직후2,197토큰을 검사했다. 일반 분리 지표761건의 두 간선을 바꾸고 이미 기능핵인 로·으로34건의 내부 표지를 case로 맞췄다. 인용·계사·파생 요소1,402건은 각 실제 기능을 보존했다.684문장1,560행에서 HEAD1,525셀·DEPREL1,559셀을 수정했다. 현재 원래 HEAD 대비 차이는15,745행·3,757문장이고 DEPREL 미부착은0이다.",
        "orphan3행은 뒤 대응 구와 실제 공유 술어를 다시 확인했다.320001-s18은 원본 NP-SBJ 두께가와 NP-ADV 배, 뒤 사람들은·2.1 배가, 실제 두꺼워졌다를 확인해3행을 직접 주어·정도 관계로 정리했다. 두꺼워졌다의 표면 원형과 두껍다·지다를 사전에서 대조했으며 native 두껍어지다를 임의로 수정하지 않았다. orphan2행이 해소됐다. 원본 orphan9행도 모두 재검토해 이미 obj이던 앞 총재직은이 주어 유럽인이를 경유하던1행을 실제 맡아의 obj로 추가 수정했다. 뒤 세계은행 총재직은과 같은 사전·원본 기능을 확인했다.",
        "남은 orphan1행은 원본 보존 확정320005-s40의 로이다. 첫 명사 보어 뒤의 별도 빈 VV와 뒤 볼 수 있다의 양태·인용 범위를 구별한다. 빈 술어를 추가하거나 같은 술어를 공유한다고 강제하지 않고 외부 orphan·HEAD를 보존했다. 내부 정부→로의 기존 HEAD는 유지하고 표지만 case로 맞췄다. 이는 미부착이 아니다.",
        "변경 행마다 사전·원본·기존 의미역 근거를 남기고 사전 사본 예문에 같은 문장 ID·split·논항 범위를 연결했다. 논항 체언 → 조사 → 원래 술어의 실제 경로도 보존하되 의미역을 새로 주석하지 않았다. 원래10열·토큰·ID·split·구구조를 보존하고 전체 단일 루트·순환 부재·직전 자료의 정확 복원을 확인했다. 아래 다른 절의 과거 집계·방향은 당시 기록이며 현재 일반 분리 조사와 orphan 집계는 이 절을 따른다.",
    ]),
    ("문서의 지위와 갱신 원칙", [
        "이 문서는 새로운 UD 가이드라인의 작성 기준본이다. 앞으로 새로 정의하는 사항과 기존 「다시 쓰는 한국어 UD 주석 지침」에서 구분하지 못하여 새로 제시하는 사항은 모두 이 문서에 누적한다. 기존 공개 k-ud-deprel 사이트를 이번 작업에서 변경하지 않는다.",
        "현재 채택한 HEAD 기준, 현재 자료에 기록한 근거 일치 DEPREL 판정, 정의 확장이 필요한 논의안, 아직 해결하지 못한 항목을 구별한다. 제안의 기록과 자료 적용은 별개이며 제안을 저장했다는 이유로 미정 표지를 자동 변경하지 않는다.",
        "현재 점검 대상은 Penn Korean이다. 세종사전과 표준국어대사전은 어휘·문형 근거이고 수정 Penn PropBank와 원본·통합 구구조는 문장별 근거이다. 이 문서가 세종·KAIST·KLUE 의존자료까지 재주석했다는 뜻은 아니다.",
        "현재의 기능핵·접속핵 기준 중에는 보편 UD의 기본 핵 선택과 다른 내용이 있다. 이를 새로운 한국어 지침의 명시적 선택으로 기록하며 표준 UD와 완전히 동일한 주석이라고 설명하지 않는다.",
    ]),
    ("사전과 원본에 근거한 판정", [
        "술어 원형을 복원하고 본용언·보조용언·합성용언을 구별한 뒤, 세종사전의 가능한 항목·어의·문형·논항과 표준국어대사전의 실제 항목·품사·문법 정보·용례를 먼저 확인한다. 표제어 존재만으로 해당 문맥의 어의를 확정하지 않는다.",
        "항목 부재, 항목은 있으나 문형 부재, 문형은 있으나 해당 문맥에 대응하지 않음, 조회 미완료를 구별한다. 사전에 술어가 없음을 확인한 경우에만 문맥 예측으로 표시한다. 두 사전이 다르면 각 기술과 채택 근거를 함께 보존한다.",
        "사전 문형을 확인한 다음 Penn 원본의 문법 기능·범위·계층·어순을 대조한다. 고정 유형에 맞추려고 표면 단어열을 바꾸거나 빈 노드·추정 술어를 추가하지 않는다. 사전 어의 미확정과 구문 관계 미확정은 별도로 기록한다.",
        "PropBank의 A0/A1을 nsubj/obj에 직접 대응시키지 않는다. 의미상 행위자와 문법적 주어, 사전의 선택 논항과 핵심 목적어를 구별한다. 기존 의미역만 참조하며 새 PropBank 주석을 만들지 않는다.",
    ]),
    ("분석 단위와 보존 정보", [
        "어절은 실제 표면 문장의 공백 단위이고 문법적 단어·형태소와 항상 일대일은 아니다. 보조용언의 허용된 붙여쓰기와 사전의 단일 합성용언 등재를 구별한다. 붙여 쓴다는 사실만으로 compound나 fixed를 부착하지 않는다.",
        "현재 자료는 원래 HEAD를 7열, 원래 DEPREL을 8열, 확정한 수정 HEAD를 11열, 해당 HEAD에 대한 제안 관계표지를 12열에 보존한다. 여기서 미부착은 12열이 _라는 뜻이며 원래 8열 표지의 소실을 뜻하지 않는다.",
        "현재 HEAD·FORM·형태소·XPOS·UPOS·DEPS·원본 구구조·기존 의미역과 문장 ID·split을 이 문서 작성 단계에서 변경하지 않는다. additional 문장을 임의의 학습/개발/평가 분할에 넣지 않는다.",
        "통합 구구조와 의존자료의 공통 Penn 4,990문장·131,402행은 토큰열이 일치한다. 그러나 공백 없이 여러 행으로 남은 비문장부호 표현은 486곳이며 모두 보조 구성인 것은 아니다. 자료 간 행 일치와 최종 어절 단위의 적절성은 구별해야 한다.",
        "보조 후보의 한 어절 내부 171건은 모두 현재 두 토큰으로 나뉜 표현이다. 현재 HEAD 보존 요청에 따라 병합하지 않았다. 최종적으로 한 표면 토큰으로 표현하면 그 내부 연결은 어절 간 DEPREL의 대상에서 빠진다. 토큰 병합은 형태소 보존·전체 UPOS·구구조 투영·HEAD 재인덱싱을 함께 수행해야 하는 별도 작업이다.",
    ]),
    ("기능핵과 어절 대표 핵", [
        "기능핵 분석은 내용 술어와 그 위의 상·부정·양태·인용 기능을 구별하는 언어학적 근거이다. 그러나 형태소 수준에서 기능핵을 설정한다는 사실이 모든 조사·어미를 별도 토큰이나 어절 간 HEAD로 만든다는 뜻은 아니다. 형태소의 내부 구조와 표면 토큰의 대표 핵 선택을 구별한다.",
        "현재 자료에서는 후행 보조용언을 해당 보조 구성의 핵으로 삼는다. 본용언의 주어·목적어·수식어를 보조용언으로 일괄 이동하지 않는다. 예를 들어 왔다_6 → 맡아_5 → 유럽인사가_4를 보존한다. 이 화살표와 문서의 모든 화살표는 핵 → 의존소이다.",
        "접속과 보조 구성은 구별한다. 같은 용언의 표면형도 사전 어의·문형과 실제 범위가 다르면 독립 본용언·보조용언·어휘화된 합성용언이 될 수 있다. 단순히 마지막 용언이라는 이유로 모든 연쇄를 같은 관계로 처리하지 않는다.",
        "새 핵이 문장부호가 되지 않도록 한다. 주어·목적어·부가어가 선택되는 범위는 사전과 원본에서 개별 확인하며 보조 의미역의 공유만으로 여러 절을 한 그룹으로 합치지 않는다.",
    ]),
    ("보조용언의 HEAD와 관계표지", [
        "채택한 HEAD 방향은 마지막 보조용언 → 하위 서술이다. 반면 기존 aux는 내용 술어에 종속된 보조 성분을 나타내므로 이 간선의 내용 술어에 aux를 역방향으로 붙이지 않는다. 보조동사·보조형용사 또는 진행·완료의 의미만으로 DEPREL을 결정하지 않는다.",
        "표준국어대사전의 있다 진행·결과 상태 용법은 보조동사이고 입력 세종사전은 해당 보조 문형을 Aaux로 기술한다. 보이다도 세종의 보조 문형과 표준국어대사전의 평가 의미 본동사 기술을 구별한다. 이 차이를 이유로 native 품사를 자동 변경하지 않는다.",
        "DEPREL 재판정 대상이었던 보조용언 연결 2,968건을 재검토하여 한 어절 내부 171건, 어절 사이 2,797건을 구별했다. 하다의 본동사 결정·질문 내용 용법 9건은 사전과 현재 주어 연결을 근거로 ccomp를 부착했다. 이후 사용자가 기능핵 ccomp 확장안을 채택하여 2,774건에 추가 적용했다. 후속 사전·원본 재판정에서는 한 어절 내부 171건과 선택절·구성 대응 14건에도 현재 기능핵 기준의 ccomp를 부착했다. 두 행의 토큰과 모든 HEAD를 유지한 판정이며 독립적인 주석 정확도와 구별한다.",
        "보조 구성 2,193건과 수 있다 433건·수 없다 132건·것 같다 16건, 합계 2,774건에는 ccomp를 기능핵이 취하는 서술 보충부까지 확장하는 기준을 사용자가 채택했고 현재 12열에 적용했다. 원본 VP를 S로 바꾸거나 모든 보조 구성이 독립된 두 절이라고 주장하는 안이 아니다.",
        "24개 세부 구성과 각 사전 근거·대안은 별도 보조용언 논의안에 보존했다. 만하다 12건의 세종 X=S0-을 A와 Penn VP+VX 사이에서 csubj 대안을, -으면 되다 3건과 -어도 되다 1건에서 조건·양보 부가절 대안을 별도 논의한다. 의미 유형마다 새로운 표지를 만들지 않는다.",
        "현재 12열로 세면 하위 보조 사슬에 nsubj/csubj 연결이 있는 제안 대상은 2,200건이고 없는 것은 574건이다. 이전 2,223건은 원래 표지도 참조한 보수적 집계였다. 23건의 차이를 보존하며, 현재 주어 연결 부재를 외부 필수 통제의 증명으로 취급하지 않는다.",
    ]),
    ("인용·명명·평가와 분리 표지", [
        "분리된 인용 표지는 외부 지배소와 내부 내용 핵을 잇는다. 현재 방향은 외부 핵 → 인용 표지 → 내부 내용 핵이다. 북한당국은 문장은 설명했다_14 → 고_12 → 있다_10이며 HEAD(12)=14, HEAD(10)=12이다. 이번 관계표지 판정에서 이 방향과 내부 본용언의 논항은 보존했다.",
        "술어와 가능한 문형은 세종사전에서 먼저 확인하고, 표준국어대사전의 인용 조사·어미·계사 기술과 Penn 원본을 대조한다. 표지에 포함된 계사 이-를 외부 술어로 잘못 조회하지 않고 실제 외부 HEAD와 선택 술어를 추적한다. 사전에 항목이 없는 경우, 항목은 있으나 해당 문형이 없는 경우와 특정 어의의 미확정을 구별한다.",
        "설명하다의 vv:설명하다:1.1.2.1은 X=N0-이 Z=N2-에게 Y=S1-고 V이며 Y의 의미역은 내용 CNT이다. 사전 예문은 화가 난 그에게 내 잘못이 아니었다고 설명했다이다. 이 문형과 Penn 원본의 내용절은 고 → 있다의 ccomp 판정을 지지한다. 문형 후보를 조회했다는 사실과 문장별 유일 어의 확정은 구별한다.",
        "원본의 내용절 1,312건과 명사형 인용 발화 단편 3건에는 ccomp를 부착했다. 명사형 발화 단편도 발화 내용을 나타내는 인용으로 처리하지만 원본 NP를 S로 바꾸거나 빈 계사·주어를 추가하지 않는다. 현재 기능핵이 취하는 내용에 ccomp를 쓰는 방향은 표준 UD의 mark 방향과 구별되는 프로젝트의 확장 기준이다.",
        "명사 보어 9건은 별도로 대조했다. 원본 목적어 또는 관계절의 목적어 공백에 대응하는 명사 이차 서술 6건에는 xcomp를 부착했다. 대구를 마음의 고향이라 하다와 사건을 음모라고 규정하다가 이에 해당한다. 외부 대상에 관한 발화 단편 3건은 필수 통제를 새로 가정하지 않고 ccomp로 구별했다. 원본에 있던 빈 범주는 판정 근거로만 읽고 출력에 추가하지 않았다.",
        "원본 310007.fid.utf8-s00017의 한국 민주주의의 아버지라고 표현했다는 NP-COMP를 가진 인용 발화 단편이다. 표현하다의 vv:표현하다:1.1.3.1은 X=N0-이 Y=S1-다고 V이다. 문맥의 김 대통령을 통제 목적어로 새로 가정하지 않고 표현했다 → 라고 → 아버지의 내부 간선을 ccomp로 기록했다.",
        "이름·제목 수식 53건에는 nmod를 부착했다. 이름을 → 라는 → 쿨리오에서 라는은 현재 명사적 인용 구성의 대표로 남고 쿨리오는 그 내부 이름 핵이다. 이 nmod는 현재 기능핵을 매개한 명사 관계의 표기이며 표준 UD의 명사 핵 방향과 동일하다고 주장하지 않는다. 이름을 절로 만들거나 표지의 원래 품사를 바꾸지 않는다.",
        "이번 1,374건은 ccomp 1,315, xcomp 6, nmod 53으로 모두 판정했다. 이는 내부 간선의 집계이며 외부 핵과 인용 표지 사이의 기존 관계표지는 별도이다. 일반 화제 조사 9건에는 이 인용 기준을 적용하지 않는다. 사전 사본에는 원본 범위·외부 술어·가능 문형·표준국어대사전 항목·현재 판정과 함께 같은 예문을 연결한다.",
    ]),
    ("분리된 로·으로와 명칭 표지", [
        "로·으로의 명사 서술 보어가 별도 토큰인 경우에도 외부 술어 → 표지 → 명사 내용 핵으로 연결한다. 많은 공화당원들은 매케인을 이단자로 보고에서는 보고_11 → 로_10 → 이단자_8이다. 로는 표준국어대사전의 부사격조사 기술을 보존하며 인용조사로 다시 분류하지 않는다.",
        "보다의 vv:보다:1.22.4.1 X=N0-이 Y=N1-을 Z=N2-로 V와 원본 목적어·보어 대응은 명사 이차 서술 xcomp를 지지한다. 각 간선의 외부 기능과 내부 내용을 구별하고 실제로 통제되는 대상이 있는지 확인한다. 별도 주어가 있는 인용 내용은 ccomp, 명칭·수식은 nmod로 구별한다.",
        "괄호 풀이가 이름과 라는·이라는·란 사이에 있어도 원본 명사구의 실제 범위와 핵을 확인한다. 뒤 명사 → 표지 → 이름으로 연결하며 괄호 설명의 마지막 토큰을 명칭의 핵으로 바꾸지 않는다. 표지의 native 품사와 내부 접속·수식·인용부호 HEAD는 보존한다.",
        "분리 표지 66건을 사전·원본·기존 의미역으로 재검토해 명사 이차 서술 30, 명칭·자격 수식 6, 인용 내용 2, 범주명 결과 1, 원본 보존 생략절 1의 40건(80행)을 수정했다. 시간·금액·비율·수단·원인·단순 자격 부가어 26건은 일반 case를 보존했다. 모든 로·으로를 표지 핵으로 일괄 바꾸는 규칙이 아니다.",
        "알리어지다는 알려지다, 붙이어지다는 붙여지다와 구성 본용언으로 복원해 조회하되 원래 형태소열은 수정하지 않는다. 알려지다의 항목 존재와 해당 명칭 문형의 미기재를 구별한다. 원본 생략절의 명시 논항을 새 술어로 바꾸거나 빈 노드를 추가하지 않는다. 이 분리 표지 적용 단계의 원래 HEAD와 수정 HEAD 차이는 14,093행이었다. 이후 공통 기준 적용 결과는 별도 절에서 보고한다.",
    ]),
    ("인용 관계표지의 판정 기준", [
        "인용 표지가 지배하는 내용절에는 ccomp를 사용한다. 직접 인용이라는 이유만으로 parataxis를 쓰지 않는다. parataxis는 종속·논항 관계가 없는 병렬 서술이나 삽입 보고절 등과 구별하여 검토한다.",
        "명사 이차 서술의 xcomp에는 그 서술의 대상을 정하는 원본 논항이나 관계절 공백의 근거가 필요하다. 문맥상 인물이 떠오르거나 주어가 생략되었다는 사실만으로 필수 통제를 가정하지 않는다. 세종사전에 명사 평가 자리가 별도 문형으로 수록되지 않았다면 그 한계와 원본의 대응을 함께 기록한다.",
        "이름·제목 등의 nmod는 실제 명사 수식 범위에 한정한다. 보고 내용으로 쓰인 명사 술어·인용 발화 단편과 구별한다. 형태나 UPOS 하나로 ccomp·xcomp·nmod를 결정하지 않는다.",
        "현재 인용 내부 1,374건에 dep를 사용한 것은 없다. 관계가 확인된 항목은 근거와 함께 부착하고 다른 미확정 항목은 _와 이유를 유지한다. 공개 k-ud-deprel 사이트의 정의는 이번 작업에서 변경하지 않았다.",
    ]),
    ("대등접속과 접속어", [
        "명사·동사·형용사 등 실제 대등접속에서는 마지막 접속항을 대표 핵으로 삼는다. 앞선 모든 접속항은 마지막 접속항의 현재 핵에 conj로 직접 연결한다. 이전의 중간 접속항을 거치는 사슬 보존 기준은 사용자 후속 지시로 대체되었다. 접속항 내부의 논항과 수식 범위도 보존한다.",
        "동등한 접속항 간선은 conj, 실제 접속어는 cc를 판정한다. 연결 어미 -고 하나로 보조 구성·선택절·부가절·대등접속을 구별하지 않는다. 보편 UD의 첫 접속항 핵 기본값과 현재의 마지막 접속항 핵 선택 차이를 명시한다.",
        "기존 HEAD 판정 단계에는 마지막 접속항 핵을 확인한 접속 범위 4,474개를 기록했다. 후속의 실제 공유 술어와 앞 제목 재판정으로 범주가 바뀐 범위는 현재 검증에서 별도 집계한다. 이 수는 실제 HEAD 변경 토큰 수와 다르다. 변경 수는 원래 7열과 수정 11열의 최종 차이로만 센다.",
    ]),
    ("문장부호와 인용 범위", [
        "문장 종결부호는 해당 절의 최종 유한 핵에 연결한다. 본용언 뒤에 보조용언이 오는 경우 그 보조용언을 확인한다. 맡아_5 왔다_6 ._7에서는 HEAD(7)=6이며 왔다_6 → ._7이다. 본용언의 논항까지 함께 이동하는 규칙은 아니다.",
        "절 인용의 짝 따옴표는 같은 내부 마지막 술어에 연결한다. 구구조에서 짝 부호가 같은 부모 아래에 있는지와 의존구조에서 같은 내부 핵에 붙는지를 각각 확인한다. 부분 인용도 실제 범위를 따지며 단순히 가장 가까운 용언에 붙이지 않는다.",
        "열거·대등접속을 구분하는 쉼표는 UD의 punct 원칙에 따라 뒤 접속항의 현재 핵에 연결한다. 재무, 공보장관은에서는 HEAD(쉼표_4)=공보장관은_5이며 이전의 재무_3 부착을 대체한다. 마지막 접속항 대표 핵은 유지하며 앞선 각 접속항을 그 핵에 직접 연결한다. 뒤 접속항의 핵은 단순히 다음 단어가 아니며 원본·통합 구구조와 현재 보조·인용 기능핵 분석으로 확인한다.",
        "Penn 쉼표 2,242건 가운데 열거 1,889건을 확인하여 1,886건의 HEAD를 수정했고 이미 맞는 3건은 보존했다. 이번 1,886건은 직전 자료에서 바뀐 수이며 당시 원래 7열과 수정 11열의 전체 차이 13,893건과 구별한다. 이전 HEAD 재판정 단계의 전체 차이는 14,015건이며 새로 확인한 병렬 쉼표도 후속 원장에 구별해 기록한다. 비열거 353건의 부가절·동격·상술·관형 수식 범위와 연도 생략 부호는 유지한다. 형태·POS·DEPREL·내용어 HEAD는 바꾸지 않았다. 사전 사본의 enumeration_punctuation_examples에도 같은 용례를 출처·split·문장 ID·접속 범위와 함께 연결한다.",
        "문장부호도 실제 연결이 확인되면 punct를 사용한다. 원본/통합 구구조와 최종 보조 사슬을 대조한 근거를 남기며 문장부호 HEAD 전수 점검과 내용어의 관계 판정을 구별한다.",
    ]),
    ("논항과 부가어 및 격 실현", [
        "명사구 주어·목적어는 nsubj/obj, 실제 절 주어는 csubj로 구별한다. 말단 UPOS가 NOUN이라는 이유만으로 명사화절 전체를 명사구 논항으로 바꾸지 않는다. 순수 명사화절과 실제 명사 핵의 수식절을 구별한다.",
        "은/는은 화제 실현의 증거이지만 그 자체로 주어·목적어·부가어를 결정하지 않는다. 사전의 지배 술어·가능 문형과 원본 범위에서 해당 문법 기능을 확인한다. 의미상 행위자라는 사실도 nsubj를 자동 보장하지 않는다.",
        "사전에 논항으로 기록되었다는 사실만으로 iobj가 되지 않는다. 현재 한국어 판정은 수여·소통의 수신자, 별도 대상·내용 논항, 원본의 격과 범위, 기존 의미역을 함께 확인한다. 출처·목표·경험자·경쟁 상대·피사동자 등은 선택된 사격 논항 obl:arg와 구별할 수 있다. 별도 목적어 실현 여부에 관한 이 기준은 현재 자료의 채택 조건이지 모든 언어의 보편 iobj 정의가 아니다.",
        "obl은 사격 논항과 부가어를 포함할 수 있다. 직접 선택 근거가 있는 경우 obl:arg로 구별하고 실제 파생 피동의 사격 행위자는 obl:agent를 검토한다. 복합 술어의 수혜 해석이지만 현재 본용언이 직접 선택하지 않는 경우에는 기본 obl을 유지할 수 있다.",
        "검토 대상 iobj/obl 216건은 iobj 132, obl:arg 73, obl:agent 4, obl 3, orphan 3, conj 1로 모두 판정했다. 이 집합의 미정은 0이며 모든 현재 HEAD와 기존 의미역을 유지했다. 이 수를 전체 iobj·obl의 총수로 사용하지 않는다.",
        "마지막 세 사례는 시청하게 → 직원들에게의 사격 피사동자 obl:arg, 기소된 → 피고인에게의 비전형적 사격 기소 대상 obl:arg, 총리에게 → 김정일에게의 병렬 대응 수신자 conj로 판정했다. 두 번째의 기존 PropBank A0와 문맥상 기소 대상의 충돌, 세 번째의 생략절 간 대응과 orphan의 구별도 근거에 남겼다. 현재 HEAD와 기존 의미역은 보존한다.",
    ]),
    ("선택절·통제·수식절과 부가절", [
        "ccomp/xcomp는 종결형 여부만으로 나누지 않는다. xcomp에는 내포 술어의 자체 주어 부재와 상위 논항의 필수 통제가 필요하다. 담화상 생략·임의 주어·단순한 동일 지시를 필수 통제와 동일시하지 않는다. 선택절 여부와 실제 기본 그래프의 논항 위치를 함께 확인한다.",
        "원본의 S-COMP나 사전의 절 논항은 선택의 근거이나 그것만으로 필수 통제가 증명되지는 않는다. 명사 서술 보충어도 NP-COMP라는 표지만으로 xcomp를 부착하지 않는다. 이차 서술의 대상과 상위 논항의 문법적 대응을 확인한다.",
        "실제 명사 핵을 수식하는 절에는 acl을 검토한다. 선행 명사의 절 내부 논항 대응이 원본·기존 의미역으로 확인되면 acl:relcl을 검토한다. 어휘적 형용사 수식은 amod와 구별하고 비선택 부가절은 advcl, 비절 부사 수식은 advmod로 구별한다.",
        "-기 위해처럼 구성 전체의 목적 기능과 내부 위해의 동사 품사를 구별한다. 표면 어미·조사·UPOS 한 가지로 구성 전체의 문법 기능을 결정하지 않는다. 내부 명사화절이 가지는 목적어와 논항 범위를 보존한다.",
    ]),
    ("명사구 내부·이름·경동사·고정 표현", [
        "실제 명사 수식구는 nmod, 형태통사적 합성 관계는 compound, 구조적 핵을 정하기 어려운 이름 연쇄는 flat, 동일 대상을 재명명·번역하는 동격은 appos를 구별한다. 무표지·고유명사·기존 compound 표지 하나만으로 결정하지 않는다. 수량·단위는 nummod와 명사 수식, 한정사는 det를 확인한다.",
        "이름·호칭1,658건의 초기 판정은 당시 기록이다. 현재는 이름 자체의 첫 성분 대표와 내부 flat을 적용하고 직함·소속의 명사 수식을 분리하는 위 기준을 따른다. 후속 명사 구조 1,094건의 재판정은 별도 집합이며 같은 숫자로 합치지 않는다. 후속 판정에서는 인명·직함 연쇄와 국가·기관 소속, 병렬·수량·명사 수식을 원본 범위에서 구별했다.",
        "경동사 구성은 독립 목적어·주어·사격 논항과 비지시적 술어명사 compound:lvc를 실제 문형과 범위로 구별한다. 과거 LV 층이나 -LV 지표만으로 관계를 자동 결정하지 않는다. 단순 의미 긴밀성만으로 compound:lvc를 확대하지 않는다.",
        "수·것·뿐의 실제 명사 핵과 기능적 구성 성분을 구별한다. 확인한 수 있다/없다 내부의 fixed 판정과 별도로 것 같다 등의 34건을 사전·원본에서 재판정했다. 문법화 단위의 fixed와 실제 명사 핵을 유지하는 nmod를 구별한다. 현재 고정한 HEAD가 보편 fixed의 첫 요소 핵 관례와 다른 구성도 명시하며 기존 fixed만으로 확정하지 않는다.",
    ]),
    ("분리된 기능어와 형태 조각", [
        "실제 분리 조사가 해당 명사류에 종속되면 case, 실제 하위절 표지가 내용 술어에 종속되면 mark를 검토한다. 현재 독립 계사는 기능핵이며 그 내부 명사 서술 성분에 cop를 부착한다. 인용·명명 기능핵의 내용에는 기존 ccomp/xcomp/nmod 구분을 유지한다.",
        "철자 분리 goeswith와 통사적 기능어 분절은 구별한다. 경계 뒤에 나타났다는 이유로 모두 goeswith로 처리하지 않으며 파생 접사·계사·인용 표지의 일부가 섞인 25건을 실제 형태와 범위에 따라 재판정했다. 술어와 의미역을 새로 추가하지 않고 현재 분리된 성분의 기능을 기록한다. 신-구경제는 후속 원본·사전 대조에서 신(경제)와 구경제의 접속 생략으로 판정했다. 신은 구경제에 conj로 연결하고 생략된 경제 토큰은 추가하지 않는다.",
    ]),
    ("생략·단편과 원본 보존", [
        "비어 있는 술어를 새로 추가하지 않는다. 삭제된 술어의 잔여 성분끼리 이루는 간선은 원본 근거에 따라 orphan을, 별도 서술·삽입은 parataxis 등을 검토한다. 실제 동격·병렬·일반 논항 관계를 잔여 성분과 구별한다.",
        "Penn 원본 보존을 확정한 310002.fid.utf8-s00035, 320002.fid.utf8-s00042, 320005.fid.utf8-s00040의 범주·문법 기능·계층을 유지한다. 유형 일치를 위해 빈 노드나 추정 술어를 추가하지 않는다. 구조 보존 판정과 개별 DEPREL의 확정 여부는 별개이다.",
    ]),
    ("근거 기록과 이후 적용", [
        "새 항목에는 기존 지침에서 구분하지 못한 내용, 새 정의 또는 제안, 적용 단위와 HEAD 방향, 포함·제외 조건, 사전 항목·어의·문형, 원본 및 기존 PropBank의 근거, 실제 예문과 문장 ID·split·논항 범위, 상태와 자료 적용 여부를 기록한다.",
        "자료를 수정하면 트리뱅크에 사전·문형 근거를 남기고 같은 용례를 사전 사본의 예문 항목에도 출처·split·문장 ID·논항 범위와 함께 연결한다. 원래 사전 항목·예문은 보존하며 유일 어의 확정과 예측 상태를 구별한다. 미적용 논의안은 별도 제안 용례 목록에 연결한다.",
        "미정 항목은 _와 이유·후보를 유지하고 dep로 감추지 않는다. 새로운 제안을 기록하는 작업과 실제 재판정·자료 적용 작업을 구별한다. 이후 명시적으로 채택한 기준만 실제 자료에 적용하고 미부착 건수를 다시 센다.",
        "검증은 원래 열·HEAD·토큰·문장 ID·split 보존, 단일 루트·순환 부재, 구문 범위, 근거 목록과 실제 자료의 일치로 나누어 실시한다. 그래프 검증이나 근거 일치 제안 비율을 독립 수작업 정답률로 제시하지 않는다.",
    ]),
    ("공통 구성 기준의 Penn 적용", [
        "KLUE에서 확정한 앞 제목·분리 계사·실제 공유 술어·첫의 의미 범위를 Penn에도 적용한다. 사전을 먼저 조회하고 Penn 원본·기존 수정 PropBank와 실제 표면 논항을 개별 대조했다. 아래 KLUE 각 단계의 Penn 미변경 문구는 당시 적용 범위를 기록한 것으로, 현재 Penn 적용은 이 절과 별도 적용 원장을 따른다.",
        "Penn 71문장 186행에서 HEAD 172셀·DEPREL 72셀을 수정했다. 두 셀이 함께 바뀐 행이 있으므로 셀 수를 행 수와 합산하지 않는다. 제목·부제 8구성의 핵·부호·수식 37행, 분리 계사 10구성의 19행, 실제 공유 술어 52문장의 128행, 첫 1행과 병렬 인용의 기존 계사 오분류 1행이다. 전체 5,010문장·132,041행을 다시 검사했다. 현재 원래 HEAD와 수정 HEAD 차이는 14,245행·3,556문장이고, DEPREL 미부착은 0이다.",
        "제목의 주된 명칭과 뒤 부제는 대등한 제목 접속과 구별한다. ‘정치: 새로운 통찰력’은 정치가 전체 제목의 핵이고 통찰력은 appos이다. 짝 인용부호와 전체 제목의 격·수식은 정치에 연결하며 부제 내부 수식은 보존한다. 숫자 범위·모델명·고유명 내부 하이픈 등은 이 규칙의 대상이 아니다. 구분자 후보 302개 중 실제 제목 8구성만 변경했다.",
        "독립 이다 변이형은 기능핵이고 그 내부 명사 서술 성분에 cop를 부착한다. ‘효과적 인’에서는 인_16 → 효과적_14(cop)이며 계사가 명사 서술부의 원래 외부 연결을 이어받는다. 이것은 명사 술어 → 종속 계사인 보편 UD cop 방향과 다른 채택이다. 세종의 문법적 va:이다 문형과 표준국어대사전 서술격 조사 이다 469673을 확인하고 동음이의 어휘 동사 이다는 제외했다. 계사 주어·사격 논항을 전부 cop로 바꾸지 않는다. 관련 형태 후보 422개 중 실제 분리 계사 10개를 판정하고 인용·명명 형태 412개에는 cop를 확대하지 않았다. 이 가운데 이라며를 순수 계사로 잘못 분류한 1건은 말하다의 내용절 문형과 원본 병렬 S를 확인해 마지막 인용 표지 이라고에 conj로 연결했다. 한 어절의 계사는 나누지 않는다.",
        "‘현대가 858 대, 대우가 642 대를 팔았다’에서 현대가·대우가는 팔았다의 nsubj, 대·대를은 팔았다의 obj이다. 앞 생략 영역의 명사 논항을 승격해 다른 논항의 지배소로 삼지 않는다. 원본의 빈 술어 영역 63개·49문장과 기존 orphan을 포함한 60문장을 대조했다. 실제 명사구 접속과 독립된 내포 술어·명사 서술은 보존한다. 원본 보존 3건도 그대로이다. 남은 orphan 3행은 이 기준의 미적용 누락이 아니라 비대칭 생략·원본 보존으로 명시 판정한 관계이다.",
        "‘첫 방문국인 이탈리아’의 첫은 대통령궁이 아니라 방문국인을 수식한다. 첫이 포함된 50토큰을 확인하여 이 1행의 HEAD만 수정했다. 관형사 첫의 실제 순서 대상과 범위를 보며 가장 가까운 명사·가장 오른쪽 명사에 일괄 연결하지 않는다. 결합형은 분절하지 않는다.",
        "트리뱅크의 판정 원장·사전 사본 예문에 같은 문장 ID·split·논항 범위·사전 후보와 실제 조회 근거를 연결했다. 사전 어의를 유일하게 확정하지 못한 경우 후보 상태를 보존한다. 원래 10열·토큰·문장 ID·분할·구구조·기존 의미역은 보존하고 빈 노드나 새 의미역은 추가하지 않았다. 전체 변경을 되돌리면 직전 자료를 정확히 복원할 수 있음을 검사했다. 이 검증을 독립 수작업 주석 정확도라고 해석하지 않는다.",
    ]),
    ("KLUE 추가 정정: 주제목·계사 cop·공유 술어 확인 (2026-12-20)", [
        "사용자는 보컬 전쟁: 신의 목소리의 전쟁과 빗나간 믿음 - 자식의 치료를 거부한 부모의 믿음을 전체 제목 핵으로 확정했다. 콜론·대시 뒤가 부제·프로그램 하위 제목·뜻풀이인 경우 앞 제목을 중심어로 두고 후행 보충부 핵을 appos로 연결한다. 전체 제목의 외부 기능·수식어·짝 부호·분리 조사는 앞 제목 핵을 따르고, 부제 내부 절의 논항·관형절·수식어는 유지한다. 점수·수치 구간·음수·모델명·고유명 내부 연결·대등 명사 병렬은 이 기준으로 뒤집지 않는다. KLUE 구분자 173개를 점검하고 32개 제목·설명 구성을 개별 판정했다.",
        "사용자가 이다 변이형이 중심어인 서술·명명 내용 간선에 cop를 채택했다. 이기도_10 → 2주기_8의 간선 표지는 cop이며, 하다_11 → 이기도_10은 기존 기능핵 ccomp를 유지한다. 독립 이다 변이형의 하위 ccomp·xcomp·nmod 내용 간선에 적용하고, 주어·사격 논항·문장부호·다른 절 접속은 cop로 바꾸지 않는다. 계사와 명사가 한 어절로 결합한 경우와 거예요 같은 의존명사 결합형은 독립 이다로 취급하지 않는다. 실제 계사 기능을 확인하고 머리에 이다·지붕을 이다의 동음이의 어휘 VV 항목을 제외한다. 아래 이전 KLUE 추가 채택 절의 분리 계사 아래 ccomp 판정은 이 후속 cop 기준으로 대체한다. 보조용언 일반의 ccomp 기준은 유지한다.",
        "공유 술어의 표면 주어·목적어 등은 실제 술어에 직접 연결한다. 불렀고_8 → 태연은_2(nsubj), 불렀고_8 → 애국가_3(obj)와 뒤 티파니는_5·국가를_7의 실제 연결을 데이터·사전 용례·검증 원장에서 확인한다. 원본과 HEAD가 같은 간선은 기존 비교 그림 기준 때문에 생략되지만 실제 자료의 연결은 그대로 존재한다. 원본 orphan 52문장을 모두 재검토하고 같은 실제 술어를 공유한 49문장의 논항을 확인했다. 다른 내포 술어의 생략이나 명사 내부 생략 3문장은 보존한다. 추가 격·화제·접속 후보도 탐색하되, 독립 술어가 있는 절·화제 관계·진정한 명사구 접속은 공유 술어의 잔여쌍으로 오인하지 않는다.",
        "세종의 문법적 이다 VA 문형과 표준국어대사전 서술격 조사 이다 469673, 부르다의 노래 소리내기 문형과 후보 PropBank pu-reu.01/.02 및 확인한 국립국어원 사전 인용을 재사용했다. 후보 어의·문형과 금 의미역을 구별한다. 원본 열·토큰·형태·품사·기존 의미역을 보존하고 현재 HEAD·deprel만 허가된 범위에서 수정한다. 이 정정은 KLUE와 사전 용례·지침·비교 문서에 적용하며 Penn 말뭉치와 공개 k-ud-deprel 지침은 변경하지 않는다.",
    ]),
    ("KLUE 추가 채택: 분리 계사·첫·공유 술어 (2026-12-19)", [
        "이 절은 사용자가 KLUE 예문 3.3, 7.1, 7.3, 9.1에서 확정한 HEAD와 같은 구조의 KLUE 전수 적용 기준이다. Penn 말뭉치의 기존 판정·원본 보존 건은 이 요청으로 바꾸지 않는다. 앞 절의 Penn 집계와 이 KLUE 적용을 구별한다.",
        "분리된 서술격 계사는 해당 명사 술어 위의 기능핵으로 둔다. 하다_11 → 이기도_10 → 2주기_8, 이었다_32 → 64억9천500만원_27이다. 계사가 명사 술어의 원래 외부 연결을 이어받고, 계사가 제공한 어미와 보조용언의 연결을 실제 사슬로 보존한다. 이미 기능핵으로 판정한 이름·인용의 라는 등과 한 토큰 내부의 계사를 이 규칙으로 재분절하지 않는다.",
        "세종 이다의 서술·계사 VA 문형과 표준국어대사전의 서술격 조사 이다를 대조하고, 머리에 이다·지붕을 이다의 동음이의 VV 항목을 계사 근거로 쓰지 않는다. 명사 술어의 기존 주어·목적어·수식어는 일괄 이동하지 않는다. 외부 절 접속과 유한 계사에 따른 종결 부호는 새로운 절 대표 핵을 따른다. HEAD는 사용자 확정 사항이며, 내부 ccomp는 채택된 기능핵의 하위 서술 기준을 적용한 현재 관계표지 판정이다. 이를 역방향 cop로 표시하지 않는다.",
        "2026-12-20 사용자 정정으로 앞서 적용한 첫의 바로 뒤 명사 부착 기본값을 대체한다. 예문 7.1은 정상에_9 → 첫_7 → 생애_6이며, 세계선수권_8의 HEAD=정상에_9는 유지한다. 첫은 실제로 순서가 매겨지는 명사구의 핵을 수식한다. 첫 정규 앨범·첫 해외 일정·첫 바르셀로나 여행은 각각 앨범·일정·여행에 연결한다. 첫 주문 물량·첫 주말 판매량은 주문·주말의 국소 범위를 유지하며, 무조건 가장 오른쪽 명사로 옮기지 않는다. 첫 생산품 출하처럼 두 범위가 가능한 경우는 기존 연결과 불확실성을 보존한다. 첫 및 첫이 포함된 112토큰을 개별 판정하고 24곳의 HEAD를 수정하되 DEPREL·다른 내용어 연결·기존 의미역은 보존한다. 첫번째 한국인인 것에서는 첫번째를 실제 명사 술어 한국인인에 연결하며 토큰은 분절하지 않는다. 관형사 첫의 사전 품사 확인(NIKL 326260)과 문맥별 HEAD 판정을 구별한다. 이 정정은 KLUE에만 적용하고 Penn 자료는 변경하지 않는다.",
        "표면의 대응 논항들이 실제로 나타난 같은 술어를 공유하면, 각 논항을 그 술어에 직접 연결한다. 불렀고_8 → 태연은_2, 불렀고_8 → 애국가_3이며 뒤 티파니는·국가를도 같은 실제 술어의 논항이다. 이런 경우 잔여항 사이의 orphan이나 명사 논항을 절 대표로 둔 conj를 강제하지 않는다. 명사구 안의 진정한 접속과 실제 명사 핵은 보존하고, 주어·목적어·사격 역할은 사전·원본·격·대응 항의 문맥을 함께 본다. 의미역 번호를 구문 관계에 직접 대입하지 않는다.",
        "형용사 서술과 목적격 대상이 비대칭인 비정형 병렬, 명사 내부의 생략, 서로 다른 내포 술어의 생략은 동일한 직접 술어 공유 유형이라고 단정하지 않는다. 해당 원래 분석과 보존 사유를 별도 전수 원장에 남긴다. 빈 술어·계사·명사·금 의미역을 추가하지 않는다. 원래 열과 앞 단계 산출물을 보존하고 별도 KLUE 후속층·사전 예문·판정 원장·HEAD만 비교하는 LaTeX 예문을 함께 갱신한다.",
        "사전 확인 출처: 표준국어대사전 이다 항목 469673, 국립국어원 온라인가나다 첫의 품사(326260), 이기도 하다의 보조 하다(324942), 노래를 부르다의 뜻 확인(313258). 조회 실패는 사전 부재와 구별하고 어의·문형 후보 및 세종·표준국어대사전의 품사 차이를 보존한다.",
    ]),
]
LINKS = [
    ("분리 형식형태소와 orphan의 현재 판정", "DETACHED_FUNCTION_REVIEW.md"),
    ("공통 구성 기준의 Penn 적용과 검증", "KLUE_POLICY_TRANSFER.md"),
    ("기존 다시 쓰는 한국어 UD 주석 지침", "https://jungyeul.github.io/k-ud-deprel/"),
    ("현재 HEAD와 기존 지침의 차이", "GUIDELINE_COMPARISON.md"),
    ("관계표지 판정과 수신자 216건의 근거", "DEPREL_ASSESSMENT.md"),
    ("그 밖의 재판정 기록과 실제 용례", "DEPREL_REASSESSMENT.md"),
    ("보조용언·띄어쓰기·분석 단위 기준", "AUXILIARY_GUIDELINES.md"),
    ("보조용언 2,968건의 재판정", "AUXILIARY_REJUDGMENT.md"),
    ("보조용언 2,774건의 채택 기준과 적용", "AUXILIARY_POLICY_PROPOSALS.md"),
    ("자료 형식과 재현", "INPUTS.md"),
    ("UD aux 정의", "https://universaldependencies.org/u/dep/aux_.html"),
    ("UD mark 정의", "https://universaldependencies.org/u/dep/mark.html"),
    ("UD xcomp 정의", "https://universaldependencies.org/u/dep/xcomp.html"),
    ("UD ccomp 정의", "https://universaldependencies.org/u/dep/ccomp.html"),
    ("UD xcomp의 명사 이차 서술", "https://universaldependencies.org/u/dep/xcomp.html"),
    ("UD nmod 정의", "https://universaldependencies.org/u/dep/nmod.html"),
    ("인용 내부 재판정과 사전 근거", "reports/quotation-rejudgment.json"),
    ("표준국어대사전 인용 조사 고", "https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=22665&searchKeywordTo=3"),
    ("표준국어대사전 인용 조사 라고", "https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=415352&searchKeywordTo=3"),
    ("UD punct 정의", "https://universaldependencies.org/u/dep/punct.html"),
    ("UD conj 정의", "https://universaldependencies.org/u/dep/conj.html"),
    ("UD parataxis 정의", "https://universaldependencies.org/u/dep/parataxis.html"),
    ("UD dep 정의", "https://universaldependencies.org/u/dep/dep.html"),
    ("UD iobj 정의", "https://universaldependencies.org/u/dep/iobj.html"),
]


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def collect(result, proposals, out, site):
    files = sorted((result / "data").glob("*.conllu"))
    before = {p.name: digest(p) for p in files}
    selected = {}; actual_edges = {}; sentence_rows = {}; labels = collections.Counter(); sentences = 0
    for p in files:
        for h, rows in blocks(p):
            sentences += 1; sentence_rows[h["source_sent_id"]] = rows
            for row in rows:
                assert len(row) == 12
                labels[row[11]] += 1
                actual_edges[h["source_sent_id"], int(row[0])] = (int(row[10]), row[1], row[11])
                if row[11] == "_":
                    key = h["source_sent_id"], int(row[0]); assert key not in selected
                    selected[key] = (int(row[10]), row[1])
    review = list(map(json.loads, (result / "review.jsonl").open()))
    keys = {(x["source_sent_id"], x["token_id"]) for x in review}
    assert len(review) == len(keys) == len(selected) and keys == set(selected)
    previous = json.loads((result / "summary.json").read_text())
    assert labels["_"] == previous["counts"]["context_review"] + previous["counts"]["policy_review"]
    proposal_map = {(p["source_sent_id"], p["token_id"]): p for p in map(json.loads, proposals.open())}
    assert len(proposal_map) == 2774
    adoption = previous.get("auxiliary_policy_adoption")
    pending_proposals = set(proposal_map) & keys
    if adoption:
        assert not pending_proposals and len(selected) == (previous["open_head_rejudgment"]["remaining"] if previous.get("open_head_rejudgment") else previous["residual_rejudgment"]["remaining"] if previous.get("residual_rejudgment") else 3773 if previous.get("quotation_rejudgment") else 5147)
        assert all(actual_edges[k] == (p["head"], p["form"], "ccomp") for k, p in proposal_map.items())
    else:
        assert len(pending_proposals) == 2774 and len(selected) == 7921
    for key, p in proposal_map.items():
        assert p["discussion_deprel"] == "ccomp" and p["proposal_status"] == "discussion_only_not_applied"
        assert actual_edges[key][:2] == (p["head"], p["form"])
    by_rule = collections.Counter(x["rule"] for x in review)
    known_rules = {r for _, rs, _ in GROUPS for r in rs}
    assert set(by_rule) <= known_rules
    names = {r["id"]: r["group"] for r in previous["rules"]}
    summary = {
        "title": "새로운 UD 가이드라인", "document_status": "living_draft_adopted_heads_and_separate_proposals",
        "counts": {"files": len(files), "sentences": sentences, "tokens": sum(labels.values()), "labels_recorded": sum(labels.values()) - labels["_"], "unassigned": labels["_"], "policy_review": previous["counts"]["policy_review"], "context_review": previous["counts"]["context_review"], "unassigned_with_discussion_proposal": len(pending_proposals), "adopted_auxiliary_ccomp": 2774 if adoption else 0, "other_unassigned": len(selected) - len(pending_proposals), "affected_sentences": len({s for s, _ in keys})},
        "groups": [{"name": name, "count": sum(by_rule[r] for r in rs), "rules": rs, "reason": why} for name, rs, why in GROUPS if any(by_rule[r] for r in rs)],
        "rules": [], "unassigned_by_split": dict(collections.Counter(x["split"] for x in review)),
        "existing_DEPREL_8_preserved": True, "current_HEAD_11_preserved": True, "proposal_DEPREL_12_changed": False,
        "existing_public_k_ud_guideline_modified": False, "new_decisions_applied": bool(adoption or previous.get("quotation_rejudgment")), "builder_changes_corpus": False,
    }
    out.mkdir(parents=True, exist_ok=True)
    fields = ["source_sent_id", "sent_id", "split", "token_id", "form", "head", "head_form", "current_deprel", "status", "rule", "group", "candidates", "discussion_proposal", "proposal_applied", "reason", "text"]
    with (out / "unassigned.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for x in review:
            key = x["source_sent_id"], x["token_id"]
            assert selected[key] == (x["head"], x["form"]) and x["proposed_deprel"] == "_"
            q = {k: x[k] for k in fields if k in x}
            q.update(current_deprel="_", candidates=";".join(x["candidates"]), discussion_proposal=proposal_map[key]["discussion_deprel"] if key in proposal_map else "", proposal_applied=False)
            w.writerow(q)
    for rule, n in by_rule.items():
        x = next(x for x in review if x["rule"] == rule)
        example = {k: x[k] for k in ["source_sent_id", "sent_id", "split", "token_id", "form", "head", "head_form", "reason", "candidates", "text"]}
        example["dictionary"] = x["dictionary"]
        example["existing_propbank"] = [{k: p[k] for k in ["roleset", "role", "span"] if k in p} for p in x["propbank"]]
        example["source_scope"] = x.get("auxiliary_rejudgment", {}).get("constituency", x["constituency"])
        summary["rules"].append({"rule": rule, "name": names[rule], "count": n, "example": example})
    if previous.get("residual_rejudgment"):
        public = json.loads((site / "reports/residual-rejudgment.json").read_text())
        summary["residual_rejudgment"] = public
        counts = collections.Counter(x["residual_rejudgment"]["group"] for x in review)
        summary["groups"] = [{"name": name, "count": n, "rules": [], "reason": "현재 HEAD와 원본의 지배 범위를 함께 유지하면서 관계표지를 확정하기 어려움"} for name, n in counts.items()]
        summary["rules"] = []
        for idx,(name,n) in enumerate(counts.items(),1):
            x = next(x for x in review if x["residual_rejudgment"]["group"] == name)
            example = {k:x[k] for k in ["source_sent_id","sent_id","split","token_id","form","head","head_form","reason","candidates","text","dictionary"]}
            example.update(existing_propbank=x["propbank"][:2],source_scope=x["residual_rejudgment"]["original_context"])
            summary["rules"].append({"rule":"residual_remaining_"+str(idx),"name":name,"count":n,"example":example})
    if previous.get("open_head_rejudgment"):
        summary["open_head_rejudgment"] = json.loads((site / "reports/open-head-rejudgment.json").read_text())
        summary["HEAD_changes_authorized_in_adjudication"] = True
    if (site / "reports/auxiliary-corpus-correspondence.json").exists():
        summary["auxiliary_corpus_correspondence"] = json.loads((site / "reports/auxiliary-corpus-correspondence.json").read_text())
    assert sum(g["count"] for g in summary["groups"]) == len(selected)
    assert {p.name: digest(p) for p in files} == before
    validation = {"passed": True, "all_unassigned_edges_read_from_actual_column_12": len(keys), "exact_review_coverage": True, "discussion_proposal_coverage": len(pending_proposals), "adopted_auxiliary_ccomp_verified": 2774 if adoption else 0, "existing_corpus_files_byte_identical": len(files), "no_new_HEAD_or_DEPREL_changes": True, "new_original_guideline_definitions_applied": bool(adoption), "guideline_builder_changes_corpus": False}
    validation["adopted_quotation_relations_verified"] = 1374 if previous.get("quotation_rejudgment") else 0
    quote_groups = {
        "verbal_finite": ("유한용언형 인용", ("302002.fid.utf8-s00014", 10)),
        "copular_nominal": ("명사 술어·계사형 인용", ("303011.fid.utf8-s00006", 21)),
        "source_supported_predication": ("원본이 지지하는 서술 인용", None),
        "nominal_complement": ("명명·평가 명사 보어", ("307000.fid.utf8-s00013", 27)),
        "nominal_name": ("이름·제목의 명사 수식", ("303006.fid.utf8-s00030", 17)),
    }
    quotes = [x for x in map(json.loads, (result / "token-decisions.jsonl").open()) if x["rule"] == "quotation_functional_head" or x.get("quotation_rejudgment")]
    assert len(quotes) == 1374
    summary["quotation_examples"] = []
    for kind, (name, preferred) in quote_groups.items():
        g = [x for x in quotes if x["unresolved_reassessment"]["facts"].get("quotation_kind") == kind]
        assert g
        e = next((x for x in g if (x["source_sent_id"], x["token_id"]) == preferred), g[0])
        rows = sentence_rows[e["source_sent_id"]]; marker = rows[e["head"] - 1]; outer = rows[int(marker[10]) - 1]
        assert marker[11] in {"ccomp", "xcomp", "nmod", "acl", "_"} and int(outer[0]) == int(marker[10])
        summary["quotation_examples"].append({"kind": kind, "name": name, "count": len(g), "source_sent_id": e["source_sent_id"], "sent_id": e["sent_id"], "text": e["text"], "outer": {"token_id": int(outer[0]), "form": outer[1]}, "marker": {"token_id": int(marker[0]), "form": marker[1], "head": int(marker[10]), "current_deprel": marker[11]}, "content": {"token_id": e["token_id"], "form": e["form"], "head": e["head"], "current_deprel": rows[e["token_id"] - 1][11]}})
    assert sum(x["count"] for x in summary["quotation_examples"]) == 1374
    summary["quotation_rejudgment"] = previous.get("quotation_rejudgment")
    summary["counts"]["adopted_quotation_relations"] = 1374 if previous.get("quotation_rejudgment") else 0
    summary["auxiliary_policy_adoption"] = adoption
    summary["enumeration_comma_revision"] = previous.get("enumeration_comma_revision")
    if previous.get("separated_marker_revision"):
        summary["separated_marker_revision"] = json.loads((site/"reports/separated-marker-revision.json").read_text())
    summary["validation"] = validation
    for path, obj in [(out / "summary.json", summary), (out / "validation.json", validation), (site / "reports/new-ud-guidelines.json", summary)]:
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
    render(summary, site)
    print(json.dumps({"counts": summary["counts"], "validation": validation}, ensure_ascii=False, indent=2))


def render(summary, site):
    title = summary["title"]; c = summary["counts"]
    intro = "작성 중인 통합 기록 문서입니다. 앞으로 새로 정의하거나 기존 「다시 쓰는 한국어 UD 주석 지침」에서 구분하지 못해 새로 제시하는 내용은 모두 여기에 포함합니다. 채택한 기준·자료에 기록한 판정·미적용 제안·미정 항목을 구별합니다."
    lines = ["# " + title, "", intro, ""]
    body = '<div class="hero"><p class="eyebrow">KOREAN DEPENDENCIES · LIVING GUIDELINE DRAFT</p><h1>' + title + '</h1><p>' + intro + '</p></div>'
    def section(heading, paragraphs):
        nonlocal body
        lines.extend(["## " + heading, ""]); body += '<section><h2>' + ui.esc(heading) + '</h2>'
        for p in paragraphs:
            lines.extend([p, ""]); body += '<p>' + ui.esc(p) + '</p>'
        body += '</section>'
    def table(headers, rows):
        nonlocal body
        lines.extend(["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"])
        body += '<div class="table-scroll"><table><thead><tr>' + ''.join('<th>' + ui.esc(h) + '</th>' for h in headers) + '</tr></thead><tbody>'
        for row in rows:
            lines.append("| " + " | ".join(str(v).replace("|", "/") for v in row) + " |")
            body += '<tr>' + ''.join('<td>' + ui.esc(str(v)) + '</td>' for v in row) + '</tr>'
        body += '</tbody></table></div>'; lines.append("")
    table(["상태", "의미", "자료 적용"], [
        ["채택한 HEAD 기준", "사용자가 확정한 핵 방향·범위", "현재 11열에 기록"],
        ["근거 일치 DEPREL 판정", "현재 증거로 부착 가능한 관계표지", "12열에 기록; 독립 정답률과 구별"],
        ["정의 확장 논의안", "새로 제시한 기준; 채택 미확정", "별도 제안 목록; 현재 12열에는 미적용"],
        ["미정", "표기 원칙 또는 문맥·구조의 추가 판정 필요", "12열 _와 사유 보존"],
    ])
    for heading, paragraphs in STATIC:
        section(heading, paragraphs)
    if summary.get("auxiliary_corpus_correspondence"):
        a = summary["auxiliary_corpus_correspondence"]
        section("보조용언 전체와 ccomp 채택 집합의 구별", [
            '현재 HEAD에서 확인된 보조용언 전체는 4,058쌍입니다. 앞서 DEPREL을 재판정한 2,968쌍은 이 전체와 같은 집합이 아닙니다. 실제 전체 표지는 ccomp 2,968쌍과 기존 xcomp 1,090쌍입니다.',
            '1,090쌍은 미부착이 아니라 현행 기능핵 ccomp 기준과 대응을 확인할 집합입니다. 기존 xcomp만으로 필수 통제를 확정하지 않으며, 1,090쌍 전체를 독립적으로 확인한 오류 건수로 해석하지 않습니다. 사전 어의·문형·원본의 보조 범위·기존 논항과 의미역을 대조한 뒤 개별 판정해야 합니다.',
            '이 차이는 새 지침과 실제 자료의 추가 대조에서 확인했습니다. 이번 문서 정리는 자료의 HEAD·DEPREL·토큰·기존 의미역을 변경하지 않습니다. 미부착 0건이라는 집계와 자료 전체의 현행 기준 일치를 구별합니다.'])
        table(["현재 표지", "쌍 수", "상태"], [["ccomp",2968,"채택 기준 적용"],["xcomp",1090,"기존 표지와 현행 기준의 대응 점검"],["미부착",0,"없음"]])
        for e in a["examples"]:
            section(e["head_form"]+'_'+str(e["head"])+" → "+e["form"]+'_'+str(e["token_id"])+" · 기존 xcomp", [e["text"],e["source_sent_id"],e["interpretation"]])
        lines += ["[보조용언 전체 대조 근거](reports/auxiliary-corpus-correspondence.json)", ""]
        body += '<p><a href="reports/auxiliary-corpus-correspondence.json">보조용언 전체 대조 근거</a></p>'
    if summary.get("residual_rejudgment"):
        r = summary["residual_rejudgment"]
        section("HEAD를 유지한 앞선 3,773건의 판정 기록", [f'세종사전의 가능한 술어·문형을 먼저 조회한 뒤 표준국어대사전, Penn 원본, 수정 PropBank의 기존 주석을 대조했습니다. {r["supported"]:,}건에 표지를 부착했고 {r["remaining"]:,}건은 그 단계의 HEAD 유지 조건에서 원본 관계를 확정하기 어려워 _로 보존했습니다. 후속 HEAD 재판정이 적용된 경우 현재 상태는 다음 절을 따릅니다. 그 단계의 범위 검사는 서로 다른 논항·부가어를 일반 nmod로 채우지 않도록 제한합니다.',
        '선택절과 부가절, 병렬 서술, 실제 의존명사 내부 관형절을 구별합니다. 필수 통제는 사전과 원본에서 적극적으로 확인하며 주어 생략만으로 xcomp를 부착하지 않습니다. 원본 NP-COMP 전체를 xcomp로 바꾸지 않고 수량·증감 정도를 obl로 구별합니다.',
        '하나의 비구조적 개체명은 첫 성분을 핵으로 한 flat으로 표현하고, 직함·국가·기관 소속의 명사 수식은 구별합니다. 원본의 복합 술어·명사 관계·병렬·동격·수량을 구별하며 붙여쓰기나 의미적 관련성만으로 compound를 사용하지 않습니다.',
        '한 어절 내부 보조 구성 171건은 현재 두 행을 유지한 내부 ccomp입니다. 별도 보조 구성 14건도 판정했습니다. 이전 인용 내부 1,374건과 보조용언 2,774건, 원래 11열·HEAD·헤더와 대상 밖 관계표지는 보존했습니다.',
        '현재 HEAD가 원본의 다른 논항·부가어·분리 조사·멀리 떨어진 명사를 가리키는 경우, nmod·advcl·conj·dep로 불일치를 숨기지 않습니다. 원본 범위·가능 사전 문형과 이유를 기록하고 HEAD 유지 조건에서 표지를 보류합니다.'])
        table(["최초 검토 유형","대상","부착","남음"], [[r["type_names"][name],f'{n["targets"]:,}',f'{n["supported"]:,}',f'{n["remaining"]:,}'] for name,n in r["by_initial_rule"].items()])
        table(["새 표지","건수"], [[name,f'{n:,}'] for name,n in sorted(r["by_relation"].items())])
        lines += ["[재판정 근거와 대표 예문](RESIDUAL_DEPREL_REJUDGMENT.md)", ""]
        body += '<p><a href="RESIDUAL_DEPREL_REJUDGMENT.md">재판정 근거와 대표 예문</a> · <a href="reports/residual-rejudgment.json">집계와 근거</a></p>'
    if summary.get("open_head_rejudgment"):
        r = summary["open_head_rejudgment"]
        section("마지막 113건의 HEAD·DEPREL 판정", [
            f'사용자가 HEAD 수정도 허가한 뒤 남은 113건 모두를 판정했습니다. 대상의 HEAD 수정은 {r["target_HEAD_changes"]}건이고 나머지 14건은 기존 핵을 유지했습니다. 연결의 일관성을 위한 동반 수정은 {r["companion_repairs"]}건이며 이 중 HEAD 수정은 {r["companion_HEAD_changes"]}건입니다. 현재 전체 미부착은 0건입니다.',
            '세종사전의 가능한 술어·문형을 먼저 확인한 뒤 표준국어대사전, Penn 원본, 수정 PropBank의 기존 주석을 대조했습니다. 원래 10열은 보존하고 수정 HEAD를 두 자료층의 11열에, 관계표지를 12열에 반영했습니다. 문서 생성 자체는 자료를 바꾸지 않습니다.',
            '원본에 술어가 비어 있고 핵심 논항이 남은 절은 명시된 주어, 주어가 없으면 명시된 목적어를 대표로 삼습니다. 대표는 마지막 명시 접속항의 현재 핵에 conj로, 나머지 직접 잔여 성분은 orphan으로 연결합니다. 잔여 명사구 내부 구조는 보존하며 빈 술어를 추가하지 않습니다. 실제 명사 술어는 생략절과 구별합니다.',
            '보고 내용이 병렬 S이면 conj이고 인용 표지가 직접 취하는 내용이면 ccomp입니다. 실제 접속 표지는 cc로 구별하며 마지막 인용 구성의 표지가 접속의 기술적 핵일 수 있습니다. -뿐만 아니라의 대등 기능은 아니다·뿐의 사전 기술과 문맥에 근거한 구성 해석으로 기록합니다.',
            '인명 내부의 첫 성분 flat, 직함·소속의 nmod, 선행 명칭에 붙는 약칭의 appos, 이전 직함을 한정하는 전의 det를 구별합니다. 신-구경제는 접속 생략으로 보되 생략된 경제 토큰을 만들지 않습니다. 가능하어지다의 조회용 원형과 구성 본용언 조회는 원래 형태소열의 수정과 구별합니다.',
            '원본 보존이 확정된 Penn 3건의 구구조·문법 기능·계층은 유지했습니다. 320005.fid.utf8-s00040에서는 명시된 목적어가 생략절 대표입니다. 독립적인 주석 정확도 100%를 주장하지 않습니다.'])
        table(["유형", "판정한 최초 미부착"], [[r["type_names"][name], n] for name,n in r["target_by_type"].items()])
        for e in r["examples"]:
            if e["kind"] not in {"gapping_preserved_source", "reported_coordination"} and not (e["form"] == "관련" and e["head_form"] == "기소됐다"):
                continue
            section(e["head_form"]+'_'+str(e["head"])+" → "+e["form"]+'_'+str(e["token_id"])+" · "+e["label"], [e["text"],e["source_sent_id"],e["reason"]])
        lines += ["[전체 판정 기준과 대표 근거](OPEN_HEAD_DEPREL_REJUDGMENT.md)", ""]
        body += '<p><a href="OPEN_HEAD_DEPREL_REJUDGMENT.md">전체 판정 기준과 대표 근거</a> · <a href="reports/open-head-rejudgment.json">집계와 검증</a></p>'
    if summary.get("separated_marker_revision"):
        r=summary["separated_marker_revision"]
        section("분리 표지의 누락 보완", ["분리 표지 66건 가운데 40건의 두 연결씩 80행을 수정하고 일반 case 26건은 보존했습니다. 보고_11 → 로_10 → 이단자_8이며 원래 10열과 내부 수식·인용부호는 그대로입니다."])
        lines += ["[실제 예문과 사전 근거](SEPARATED_MARKER_REVISION.md)", ""]
        body += '<p><a href="SEPARATED_MARKER_REVISION.md">실제 예문과 사전 근거</a> · <a href="reports/separated-marker-revision.json">집계와 검증</a></p>'
    section("현재 DEPREL이 부여되지 않은 항목", [
        f'실제 {c["files"]}파일·{c["sentences"]:,}문장·{c["tokens"]:,}토큰의 12열을 다시 읽었습니다. 관계표지가 기록된 것은 {c["labels_recorded"]:,}건, _인 것은 {c["unassigned"]:,}건입니다. 미부착 항목은 {c["affected_sentences"]:,}문장에 분포합니다. 한 건은 현재 HEAD에 대응하는 의존소 한 행입니다.',
        f'미부착 {c["unassigned"]:,}건 가운데 표기 원칙 검토는 {c["policy_review"]:,}건, 문맥·구조·단위 판정은 {c["context_review"]:,}건입니다. 보조용언 ccomp {c.get("adopted_auxiliary_ccomp", 0):,}건과 인용 내부 {c.get("adopted_quotation_relations", 0):,}건은 적용되어 미부착 합계에서 제외했습니다.',
    ])
    table(["유형", "미부착 건수", "현재 상태"], [[g["name"], f'{g["count"]:,}', g["reason"]] for g in summary["groups"]] + [["합계", f'{c["unassigned"]:,}', "모두 현재 12열 _"]])
    section("인용 기능핵 내부의 실제 예문", ["모든 화살표는 현재 HEAD 방향입니다. 표지 → 내용 핵의 관계표지를 실제 12열에서 읽었습니다. 내용절·명사 이차 서술·인용 발화 단편·이름 수식을 구별하며 원본의 범주와 현재 HEAD는 보존합니다."])
    table(["유형", "건수"], [[x["name"], f'{x["count"]:,}'] for x in summary.get("quotation_examples", [])])
    for e in summary.get("quotation_examples", []):
        chain = " → ".join(f'{e[k]["form"]}_{e[k]["token_id"]}' for k in ["outer", "marker", "content"])
        fact = "외부 핵과 표지 사이의 현재 표지: " + e["marker"]["current_deprel"] + "; 표지와 내용 핵 사이: " + e["content"]["current_deprel"]
        lines.extend(["### " + e["name"], "", e["text"], "", "**" + chain + "**", "", "`" + e["source_sent_id"] + "`", "", fact, ""])
        body += '<article class="example"><h3>' + ui.esc(e["name"]) + '</h3><p class="sentence">' + ui.esc(e["text"]) + '</p><p><strong>' + ui.esc(chain) + '</strong></p><p class="meta">' + e["source_sent_id"] + '</p><p>' + ui.esc(fact) + '</p></article>'
    section("미부착 유형의 세부 집계와 실제 예문", [("현재 미부착 항목이 없으므로 보류 유형과 대표 예문도 없습니다." if c["unassigned"] == 0 else "다음은 최종 재판정 뒤 실제로 남은 미부착 항목의 대표 예문입니다.") + " 이 문서 생성 자체는 관계표지를 바꾸지 않습니다. 사전 후보가 여러 개면 유일 어의가 확정된 것으로 표시하지 않습니다. 기존 의미역이 없는 경우 이를 새로 보충하지 않습니다."])
    table(["세부 판정 유형", "건수"], [[r["name"], f'{r["count"]:,}'] for r in summary["rules"]])
    for r in summary["rules"]:
        e = r["example"]
        heading = r["name"] + f' · {r["count"]:,}건'
        arrow = f'{e["head_form"]}_{e["head"]} → {e["form"]}_{e["token_id"]}'
        lines.extend(["### " + heading, "", e["text"], "", "**" + arrow + "** · 현재 `_`", "", "`" + e["source_sent_id"] + "` · " + e["split"], "", e["reason"], ""])
        body += '<article class="example"><h3>' + ui.esc(heading) + '</h3><p class="sentence">' + ui.esc(e["text"]) + '</p><p><strong>' + ui.esc(arrow) + '</strong> · 현재 <code>_</code></p><p class="meta">' + e["source_sent_id"] + ' · ' + e["split"] + '</p><p>' + ui.esc(e["reason"]) + '</p>'
        if e["candidates"]:
            p = "기존 후보: " + ", ".join(e["candidates"])
            lines.extend([p, ""]); body += '<p>' + ui.esc(p) + '</p>'
        for d in e["dictionary"]:
            p = "세종 조회 " + d["lemma"] + " · " + d["status"]
            lines.append("- " + p); body += '<p>' + ui.esc(p) + '</p>'
            for f in d.get("example_frames", [])[:2]:
                p = f["frame_id"] + " · " + f["pattern"]
                lines.append("- 후보 " + p); body += '<p>후보 <code>' + ui.esc(p) + '</code></p>'
        for p in e["existing_propbank"]:
            text = "기존 PropBank " + p.get("roleset", "") + " " + p.get("role", "") + " · " + str(p.get("span", []))
            lines.append("- " + text); body += '<p>' + ui.esc(text) + '</p>'
        body += '</article>'; lines.append("")
    section("미부착 목록과 보존 검증", [
        ('별도 출력의 unassigned.csv는 현재 자료 행 없이 열 이름만 있습니다.' if c["unassigned"] == 0 else f'별도 출력의 unassigned.csv에는 미부착 {c["unassigned"]:,}건의 원본·공개 문장 ID, split, 토큰·HEAD, 미정 사유·후보와 실제 문장을 기록했습니다.') + ' 보조용언 2,774건과 인용 내부 1,374건의 적용 원장·사전 근거는 별도로 보존합니다.',
        "이 집계는 실제 자료 12열의 모든 _와 기존 검토 기록의 일대일 일치를 확인했습니다. 열거 쉼표 HEAD 수정은 별도 적용 단계에서 검증했습니다. 이 문서 생성 단계는 입력을 읽기만 하며 토큰·HEAD·DEPREL을 추가로 변경하지 않습니다.",
    ])
    section("관련 문서와 참조 정의", [])
    body += '<ul>'
    for name, url in LINKS:
        lines.append("- [" + name + "](" + url + ")")
        body += '<li><a href="' + url + '">' + ui.esc(name) + '</a></li>'
    body += '</ul><p><a href="NEW_UD_GUIDELINES.md">GitHub 문서</a> · <a href="reports/new-ud-guidelines.json">현재 집계와 대표 예문</a></p>'
    (site / "NEW_UD_GUIDELINES.md").write_text(ui.markdown_document_links("\n".join(lines) + "\n"))
    ui.page(site, "new-ud-guidelines.html", title, body)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ["result", "proposals", "out"]:
        p.add_argument("--" + name, type=Path)
    p.add_argument("--site", type=Path, default=ROOT)
    a = p.parse_args()
    if a.result:
        assert a.proposals and a.out
        collect(a.result, a.proposals, a.out, a.site)
    else:
        render(json.loads((a.site / "reports/new-ud-guidelines.json").read_text()), a.site)


if __name__ == "__main__":
    main()
