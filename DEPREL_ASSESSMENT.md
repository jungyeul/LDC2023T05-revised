# 펜 한국어 관계표지 부착 가능성과 검토 대상

현재 확정한 HEAD를 우선하고, 공개 한국어 UD 지침의 관계표지를 사전·수정 PropBank·원본 및 통합 구구조와 대조한 결과입니다.

대상은 펜 한국어 112파일·5,010문장·132,041토큰입니다. 통합 Penn에 대응하는 4,990문장과 추가 보존 20문장을 포함하며 원래 파일명·분할·토큰 순서를 유지합니다. 다른 트리뱅크의 관계표지는 이번 작업에 포함하지 않습니다.

현재 HEAD가 공개 지침과 다르면 이미 확정한 핵 방향·구문 범위를 우선합니다. 공개 한국어 UD 지침 사이트는 변경하지 않았습니다. 여기서 지침의 기본 정의와 연구별 수록 예문을 구별합니다.

근거 일치는 정해진 판정 조건에서 하나의 표지를 제안할 수 있다는 뜻입니다. 독립 수작업 정답률이나 완성된 gold 주석을 뜻하지 않습니다. 원래 표지를 그대로 복사하지 않고 구조·형태·사전·기존 의미역의 적용 범위를 확인했습니다.

[공개 관계표지 정의](https://jungyeul.github.io/k-ud-deprel/) · [현재 HEAD와 지침의 차이](https://jungyeul.github.io/LDC2023T05-revised/guideline-comparison.html)

보조용언 후보 2,968건은 앞선 단계의 9건과 추가 채택 2,774건, 후속 185건을 거쳐 모두 부착됐습니다. 현재 집계와 마지막 미부착 판정은 새로운 UD 가이드라인에서 확인할 수 있습니다.

[보조용언 재판정 결과](https://github.com/jungyeul/LDC2023T05-revised/blob/main/AUXILIARY_REJUDGMENT.md)

[현재 기준과 미부착 집계](https://jungyeul.github.io/LDC2023T05-revised/new-ud-guidelines.html) · [마지막 113건의 판정](https://github.com/jungyeul/LDC2023T05-revised/blob/main/OPEN_HEAD_DEPREL_REJUDGMENT.md). 앞선 HEAD 유지 검사는 해당 시점의 기록입니다.

## 전체 분류

| 상태 | 토큰 수 | 비율 |
| --- | ---: | ---: |
| 근거 일치로 부착 가능한 제안 | 132,041 | 100.00% |
| 문맥·구조 검토 필요 | 0 | 0.00% |
| 현재 핵 방향에 맞는 표기 원칙 필요 | 0 | 0.00% |

근거 일치 제안 중 91,985개는 기존 표지를 유지하고, 40,056개는 다른 표지를 제안합니다. 모든 토큰은 위 세 상태 중 하나에만 속합니다. 문장 전체의 모든 토큰이 근거 일치인 경우는 5,010문장입니다.

## 판정 기준

사전에서 술어 원형·가능한 항목·문형·논항을 먼저 조회합니다. 어의 후보가 여러 개여도 구문 기능이 같으면 기본 관계표지를 제안할 수 있습니다. 어의의 유일한 확정과 관계표지의 부착 가능성을 구별합니다.

현행 NP-SBJ와 S-SBJ를 구별하여 nsubj와 csubj를 제안합니다. 명사화된 어절의 NOUN 표시만으로 주어절을 명사구 주어로 바꾸지 않습니다. 은/는이나 PropBank A0만으로 주어를 정하지 않습니다.

NP-OBJ는 명사구 목적어로, S-OBJ·S-COMP는 절의 내부 구조와 통제 조건을 따져 판정합니다. 독립 서술이나 자체 주어가 확인되는 선택된 절에는 ccomp를 제안하고, 내포 주어의 필수 통제가 불명확하면 ccomp/xcomp 검토 대상으로 남깁니다.

명사구의 선택된 사격 논항과 부가어에는 기본 obl을 사용할 수 있습니다. 수신자는 격조사만으로 iobj로 정하지 않습니다. 수여·소통 문형과 원본의 수신자 및 별도 대상·내용 논항을 대조하여 iobj를 제안합니다. 사전 미기재 문형 확장이나 기존 역할명의 파생 술어 불일치는 개별 판정에 명시합니다. 의미역 번호를 직접 변환하지 않습니다.

원본·현행 구조가 일치하는 일반명사 결합과 고유명사·동격·격 명사구를 구별합니다. 이름이라는 사실만으로 flat, 나란히 놓였다는 이유만으로 compound를 확정하지 않습니다. 기본 표지를 제안한 경우에도 모든 세부 하위 표지가 확정되었다는 뜻은 아닙니다.

현재 HEAD는 보조용언·인용 기능핵을 대표로 삼습니다. 기능핵이 본용언·인용 내용을 지배하는 내부 간선에 aux·mark를 방향만 뒤집어 붙이지 않습니다. 사전의 선택 문형·원본 범위·현재 주어 조건이 함께 확인되는 보충부에는 xcomp 또는 ccomp를 제안하며, 기존 정의로 정할 수 없는 나머지 내부 간선은 별도 원칙 결정으로 분리합니다. 외부 기능이 명확한 인용절의 표지 어절에는 그 절을 대표하는 ccomp를 제안할 수 있습니다.

마지막 접속항을 대표로 삼는 기존 접속 사슬에는 conj를 제안하되 공개 지침의 첫 접속항 기본 정의와 다른 방향임을 명시합니다. 명사 수식·계사·조사·인용 표지가 한 표면 토큰에 결합되어도 토큰을 나누거나 새 빈 노드를 만들지 않습니다.

## 수신자·사격 후보 216건의 재판정

기존 iobj/obl 검토 216건 모두에 가장 타당한 표지를 부착했습니다. 이 후보 집합의 남은 미결은 0건입니다. 이 수는 코퍼스 전체의 검토 수가 아니라 해당 후보 집합의 판정 결과입니다. 모든 현재 HEAD와 기존 11열·PropBank 주석을 보존했습니다.

| 제안 표지 | 건수 |
| --- | ---: |
| `iobj` | 132 |
| `obl:arg` | 73 |
| `obl:agent` | 4 |
| `obl` | 3 |
| `orphan` | 3 |
| `conj` | 1 |
| `_` | 0 |

사전의 논항이라는 사실만으로 iobj가 되지 않습니다. 현재 한국어 지침의 수신자와 별도 목적어·내용절 조건을 따르며, 출처·목표·경험자·경쟁 상대 등은 obl:arg로 구별했습니다. 관계절 선행사와 원본에서 확인한 공유 대상은 표면의 내용 논항으로 인정했습니다. 피동의 주어가 된 대상을 능동 목적어로 세지 않았으며, 별도 내용 목적어가 없는 청자는 선택된 사격 논항으로 기록했습니다. 이 정책은 의미역의 존재와 핵심 목적어 지위를 구별합니다.

### 해결된 대표 사례

**부여하고 (8) → 이스라엘인에게 (6)** · `iobj`

원본의 청자·수령자 NP-COMP와 별도로 실현된 대상·내용 논항을 사전 문형 및 기존 의미역과 대조했다. 관계절 선행사나 원본이 지지하는 공유 내용은 실제 표면 실현으로 확인하되 새 PropBank 역할은 추가하지 않는다.

`302000.fid.utf8-s00021`

**무궁화대훈장을 (10) → 대통령에게 (9)** · `orphan`

원본 VP의 빈 VV가 제거된 뒤 목적어 훈장이 현재 핵이다. 대통령에게는 그와 함께 남은 수신자 잔여 성분이다. 교환하다 문형을 먼저 조회한 뒤 원본 생략을 확인하여 orphan을 부착하고 빈 노드는 추가하지 않는다.

`303001.fid.utf8-s00038`

**받았다 (10) → 희망자에게는 (7)** · `obl:arg`

사전 문형 및 원본·기존 의미역에서 수령자가 아닌 사격 논항 또는 별도 목적어·내용절이 실현되지 않은 사격 참여자를 확인했다. 선택된 논항이라는 사실을 obl:arg로 보존하며 iobj와 구별한다.

`303008.fid.utf8-s00035`

**외면당하고 (9) → 조선족들에게 (8)** · `obl:agent`

사전의 파생 피동 문형과 원본·기존 의미역이 피동 사건의 행위자를 지지한다. 인간에게라는 격이나 A0 번호만으로 정하지 않고 실제 피동 형태와 논항 대응을 확인했다.

`303010.fid.utf8-s00040`

**창출해 (35) → 국가들에게 (32)** · `obl`

창출하다 항목에는 수신자 자리가 없고 PropBank는 AM-ADV이다. 창출해 주다 전체의 역외 국가 수혜 해석이지만 현재 HEAD는 창출해로 고정되어 있다. 어휘 창출하다의 선택 수신자로 새로 만들지 않고 기본 obl을 부착한다.

`317002.fid.utf8-s00050`

### 마지막 세 사례의 최종 판정

이를 위해 해커들이 컴퓨터망에 접근하기 위해 어떻게 사람들을 속이는지를 보여주는 비디오 테이프를 공무원과 민간기업 직원들에게 시청하게 하는 등 보안교육을 실시해야 한다고 그는 강조했다.

`303003.fid.utf8-s00016`

**시청하게 (17) → 직원들에게 (16)** · 판정 `obl:arg`

시청하다의 사전 X(MAG)는 시청자이고 Y(THM)는 프로그램이다. 사동 하다 5.1.3의 X=N0-이 Y=N1-에게 Z=S2-게|도록 문형은 인간 피사동자를 별도로 선택한다. Penn 원본은 직원들에게를 시청하게 VP 내부의 NP-COMP로 두며, 수정 PropBank도 이를 시청하다의 AM-DIR로, 시청하게 전체를 사동 하다(ha.04)의 A1(impelled action)로 보존한다. 의미상 시청자라는 사실을 문법적 주어 nsubj와 동일시하지 않고 원본의 사격 피사동자 실현을 우선하여 obl:arg로 판정한다. 현재 HEAD(직원들에게_16)=시청하게_17과 상위 사동 술어 하는_18은 유지한다. AM-DIR이라는 기존 표지를 일반 방향 부가어라는 결정적 근거로 삼지 않으며 PropBank 역할을 추가하거나 바꾸지 않는다.

- vv:시청하다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:하다:5.1.3.1 · X=N0-이 Y=N1-에게 Z=S2-게|도록 V
- 기존 PropBank si-cheong.01 AM-DIR · 역할 정의 미기재

실제 Penn .fid 원본과 보존 PARSE의 일치를 확인했습니다. 현재 HEAD를 유지한 최선의 판정이며 사전 문형의 정확한 일치나 PropBank 역할 전부의 정합성을 뜻하지 않습니다.

- 배제한 nsubj · 원본은 NP-SBJ가 아니라 사동 구성의 NP-COMP이며, 의미상 행위자와 문법적 주어를 동일시하지 않는다.
- 배제한 iobj · 물건·정보 수신자가 아니라 피사동자이다.
- 관련 술어 17 · si-cheong.01 A1 · TV program · 해커들이 컴퓨터망에 접근하기 위해 어떻게 사람들을 속이는지를 보여 주는 비디오 테이프를
- 관련 술어 17 · si-cheong.01 AM-DIR · 개별 역할 정의 미기재 · 공무원과 민간기업 직원들에게
- 관련 술어 18 · ha.04 A1 · impelled action · 해커들이 컴퓨터망에 접근하기 위해 어떻게 사람들을 속이는지를 보여 주는 비디오 테이프를 공무원과 민간기업 직원들에게 시청하게

라자 쿠레쉬 수석 검사는 이날 카라치 반 (반) 테러 법정에서 "법원은 피고인에게 기소된 범죄와 관련하여 법정 최고형을 선고해야 한다"고 말했다.

`320008.fid.utf8-s00041`

**기소된 (16) → 피고인에게 (15)** · 판정 `obl:arg`

세종사전 기소하다의 X(AGT)는 기소자, Y(THM)는 기소 대상인 사람, Z(INS)는 범죄·혐의이고, 기소되다의 X(THM)는 기소되는 사람이다. 원본 Penn은 피고인에게를 기소된의 NP-COMP로, 범죄를 그 관계절의 명사 핵으로 분석한다. 수정 PropBank ki-so.01은 범죄에 A2(crime)를 부여하지만 피고인에게에는 A0(prosecutor)를 남겨 두었다. 문맥의 피고인은 기소 대상이고 이를 기소자로 읽을 어휘·문맥 근거가 없으므로 A0를 피동 행위자의 증거로 채택하지 않는다. 원본의 사격 보충어 기능과 현재 HEAD를 우선하여 기소 대상의 비전형적 사격 실현에 obl:arg를 부착한다. 이것은 사전의 -이/-을 문형과 정확히 일치한다는 판정이 아니며, 피고인에게의 격 실현 및 기존 A0 역할의 충돌은 기록에 보존한다. FORM·HEAD·기존 PropBank 역할은 바꾸지 않는다.

- vv:기소되다:1.1.1.1 · X=N0-이 Y=N1-로 V
- vv:기소하다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-로 V
- 기존 PropBank ki-so.01 A0 · prosecutor

실제 Penn .fid 원본과 보존 PARSE의 일치를 확인했습니다. 현재 HEAD를 유지한 최선의 판정이며 사전 문형의 정확한 일치나 PropBank 역할 전부의 정합성을 뜻하지 않습니다.

- 배제한 obl:agent · 피고인은 이 문맥에서 기소 대상이며 기존 A0(prosecutor)와 충돌하므로 기소 행위자로 확정하지 않는다.
- 배제한 nsubj · 실제 표면형과 원본 NP-COMP를 유지하며 주어격이나 주어 구조로 고치지 않는다.
- 관련 술어 16 · ki-so.01 A0 · prosecutor · 피고인에게
- 관련 술어 16 · ki-so.01 A2 · crime · 범죄와

주 룽지 총리도 장 쩌민 총서기, 리 펑 전인대 상무위원장 및 자신이 김정일에게, 그리고 그가 홍성남 정무원 총리에게 전하는 정중한 안부인사를 백 외무상이 전달해달라고 요청했다.

`320008.fid.utf8-s00062`

**총리에게 (20) → 김정일에게 (14)** · 판정 `conj`

세종사전 전하다 1.3.1은 X=N0-이 Z=N2-에|에게 Y=N1-을 문형으로 발신자·수신자·전달 내용을 구별한다. 원본은 [장 쩌민 총서기·리 펑 상무위원장·자신이 김정일에게 (전하는)]와 [그가 홍성남 정무원 총리에게 전하는]을 그리고로 잇는 S 대 S 병렬로 분석한다. 앞 절의 술어와 공유 목적어는 빈 범주이고 두 수신자는 같은 Z(GOL) 자리에 대응한다. 수정 PropBank ceon-ha.01은 뒤 절 그가=A0, 총리에게=A2(report to)를 보존하며 앞 수신자의 역할을 새로 주석하지 않는다. 현재 그래프는 같은 기능의 병렬 수신자들을 마지막 수신자 총리에게_20을 핵으로 연결하고 원래 DEPREL도 conj이다. 이 동결 간선에는 두 대응 접속 성분을 잇는 conj를 채택한다. orphan은 한 생략절 안의 서로 다른 잔여 논항 사이에 쓰는 표지이므로 서로 다른 두 병렬절의 대응 수신자 간선에는 적용하지 않는다. 원본의 절 병렬을 NP 병렬로 다시 쓰거나 총리에게를 뒤 절 전체의 구구조 핵이라고 주장하지 않으며, HEAD(김정일에게_14)=총리에게_20을 유지한다.

- vv:전하다:1.3.1.1 · X=N0-이 Z=N2-에|에게 Y=N1-을 V

실제 Penn .fid 원본과 보존 PARSE의 일치를 확인했습니다. 현재 HEAD를 유지한 최선의 판정이며 사전 문형의 정확한 일치나 PropBank 역할 전부의 정합성을 뜻하지 않습니다.

- 배제한 orphan · 두 수신자는 하나의 생략절 안에 함께 남은 서로 다른 기능의 잔여 논항들이 아니라 서로 다른 병렬절에서 대응하는 성분들이다.
- 배제한 iobj · 현재 HEAD는 전달 술어가 아니라 다른 수신자이므로 이 간선은 술어-논항 관계가 아니다.
- 관련 술어 21 · ceon-ha.01 AM-DIS · 개별 역할 정의 미기재 · 그리고
- 관련 술어 21 · ceon-ha.01 A0 · agent · 그가
- 관련 술어 21 · ceon-ha.01 A2 · report to · 홍성남 정무원 총리에게

사전과 역할명의 불일치는 원문을 고쳐 숨기지 않았습니다. 지불하다·발송되다의 논항 변수 불일치, 안기다·보이다·알리다의 기저 동사 역할명과 파생 술어의 차이를 개별 근거에 남겼습니다. 공수하다 및 회람시키다/회람하다는 사전 부재를 확인한 후 원본·문맥으로 예측했다고 표시했습니다. 추가 PropBank 주석은 0건입니다.

[재판정 집계와 예문 근거](reports/recipient-rejudgment.json)

## 근거 일치로 부착 가능한 제안

| 유형 | 토큰 수 | 제안 표지 |
| --- | ---: | --- |
| 문장 루트 | 5,010 | root |
| 문장부호 | 13,783 | punct |
| 명사구 주어 | 11,583 | nsubj |
| 절 주어 | 69 | csubj |
| 명사구 목적어 | 9,292 | obj |
| 사격 명사구·명사구 부가어 | 15,770 | obl |
| 수신자 | 21 | iobj |
| 독립 서술의 선택된 보문 | 3,166 | ccomp |
| 명사 수식절 | 5,998 | acl |
| 원본·의미역으로 확인한 관계절 | 2,965 | acl:relcl |
| 형용사 수식 | 1,001 | amod |
| 비절 부사 수식 | 3,549 | advmod |
| 부가절 | 3,501 | advcl |
| 명사류의 관형 수식 | 5,272 | nmod |
| 구를 이루는 명사 수식 | 156 | nmod |
| 명사의 수량 수식 | 7,248 | nummod |
| 명사 한정 | 2,263 | det |
| 대등 접속어 | 334 | cc |
| 대등접속 성분 | 5,366 | conj |
| 일반명사 결합 | 11,137 | compound |
| 분리된 격·화제 표지 | 377 | case |
| 호격 | 1 | vocative |
| 괄호 약어의 동격 | 170 | appos |
| 수신자 재판정 | 132 | iobj |
| 선택된 사격 논항 재판정 | 73 | obl:arg |
| 피동 행위자 재판정 | 4 | obl:agent |
| 복합 술어 범위의 사격 성분 | 3 | obl |
| 생략 잔여 성분 재판정 | 3 | orphan |
| 병렬 수신자 대응 간선 | 1 | conj |
| 원본 명사구 내부의 명사 수식 | 9,722 | nmod |
| 원본으로 확인한 복합 명사 | 310 | compound |
| 띄어 쓴 이름·호칭 | 1,658 | flat |
| 명시적 수량과 단위 | 88 | nummod |
| 재명명·번역 동격 | 68 | appos |
| 분리된 실제 조사 | 380 | case |
| 분리된 실제 계사 | 2 | cop |
| 문법화된 수 있다·없다 내부 | 554 | fixed |
| 경동사 구성의 독립 목적어 | 31 | obj |
| 경동사 구성의 명사 주어 | 2 | nsubj |
| 사전과 원본이 지지하는 경동사 결합 | 16 | compound:lvc |
| 사전 문형의 선택된 사격 논항 | 339 | obl:arg |
| 통제되는 이차 서술 | 3 | xcomp |
| 사전·원본의 선택된 절 | 545 | ccomp |
| 선택·공유 주어가 확인된 열린 보충부 | 1,123 | xcomp |
| 명사 핵에 붙는 원본 관형절 | 904 | acl |
| 어휘 형용사 수식 | 3 | amod |
| 원본의 비선택 부가절 | 21 | advcl |
| 사전으로 확인한 본동사의 선택절 | 9 | ccomp |
| 채택한 기능핵의 서술 보충부 | 2,774 | ccomp |
| 인용 기능핵의 내용절 | 1,312 | ccomp |
| 명사형 인용 발화 단편 | 3 | ccomp |
| 명명·평가의 명사 이차 서술 | 6 | xcomp |
| 인용된 이름·제목의 명사 관계 | 53 | nmod |
| 원본 문맥의 개별 판정 | 2 | conj |
| 인명·직함과 소속 | 650 | flat |
| 비선택 배경·수단·조건 서술 | 612 | advcl |
| 선택된 내용절 | 191 | ccomp |
| 원본 사격·명사 수식 | 59 | nmod |
| 병렬 서술 | 200 | conj |
| 술어 연결 부가절 | 72 | advcl |
| 목적·수단·관련 서술 | 160 | advcl |
| 한 표면 어절 내부 보조 구성 | 171 | ccomp |
| 원본 명사 관계 | 366 | nmod |
| 명사 수량·서수 | 120 | nummod |
| 원본 명사구 내부 절 | 108 | acl |
| 원본 목적어 | 41 | ccomp |
| 의존명사 내부 관형절 | 189 | acl |
| 문법화된 추측 표현 | 17 | fixed |
| 시점 상한·하한 서술 | 12 | advcl |
| 원본 문맥의 개별 판정 | 1 | compound |
| 원본 목적어 | 5 | obj |
| 술어의 명사구 부가어 | 93 | obl |
| 인용 구성의 외적 관계 | 45 | ccomp |
| 관형사와 수량 한정 | 12 | det |
| 접속과 담화 부사 | 6 | advmod |
| 인명·직함과 소속 | 67 | nmod |
| 명사 핵의 명사 보충어 | 4 | nmod |
| 선택된 데·줄·바 명사구 | 21 | obl:arg |
| 무표지 명사 이차 서술 | 4 | xcomp |
| 존재 서술의 바 명사구 | 2 | nsubj |
| 접속과 담화 부사 | 8 | cc |
| 존재 서술의 명사 논항 | 23 | nsubj |
| 정도·증감·수량 | 12 | obl |
| 명사 병렬 | 37 | conj |
| 원본 주어 | 32 | nsubj |
| 명사형 내용과 중·뿐 | 20 | nmod |
| 원본의 복합 술어 내부 | 28 | compound |
| 원본 고유명 연쇄 | 10 | flat |
| 원본 사격·명사 수식 | 31 | obl |
| 기호·등급 표기 | 19 | flat |
| 존재 서술의 영역 | 7 | obl:arg |
| 어휘 부사 수식 | 11 | advmod |
| 원본 주어 | 1 | csubj |
| 격 미실현·분리된 선택 논항 | 8 | obl:arg |
| 결정·추측·대조 구성 | 14 | ccomp |
| 관형사와 수량 한정 | 9 | advmod |
| 원본 부가절 | 1 | advcl |
| 병렬 명사·수량 서술 | 32 | conj |
| 관형 서술·어휘 수식 | 2 | acl |
| 원본 평면 명사·수량 표현 | 1 | nmod |
| 원본 평면 명사·수량 표현 | 4 | nummod |
| 분리된 명사 파생 성분 | 12 | compound |
| 분리된 순수 계사 | 8 | cop |
| 분리된 복수·격 표지 | 2 | case |
| 열거 표현의 포함 범위 | 13 | advcl |
| 분리된 조사·관형 표지 | 2 | case |
| 원본 술어 생략의 잔여 구조 | 4 | conj |
| 실제 의존명사 결합 | 13 | nmod |
| 수량 근사 표현 | 1 | advmod |
| 인용 구성의 외적 관계 | 6 | xcomp |
| 원본 술어 생략의 잔여 구조 | 2 | advcl |
| 후치사적 부사의 명사 보충어 | 4 | obl:arg |
| 명사 술어의 영역 보충어 | 3 | obl:arg |
| 원본 문맥의 개별 판정 | 1 | xcomp |
| 원본 문맥의 개별 판정 | 1 | acl |
| 사전에서 선택한 사격 논항 | 7 | obl:arg |
| 괄호 안 부가절 | 2 | advcl |
| 원본 문맥의 개별 판정 | 3 | obl |
| 원본·의미역이 지지하는 목적어 | 3 | obj |
| 원본 문맥의 개별 판정 | 1 | compound:lvc |
| 존재 서술의 장소 | 1 | obl:arg |
| 원본 문맥의 개별 판정 | 2 | advcl |
| 분리된 용언 파생 성분 | 1 | compound:lvc |
| 계사가 결합한 병렬 명사 | 2 | conj |
| 목적 부가절 | 3 | advcl |
| 단위 비율 표지 | 1 | case |
| 추측 서술 보충부 | 1 | ccomp |
| 인용 구성의 외적 관계 | 1 | acl |
| 원본 문맥의 개별 판정 | 1 | nmod |
| 부가절의 지배 범위 | 33 | advcl |
| 원본의 술어 생략 | 18 | orphan |
| 원본의 술어 생략 | 15 | conj |
| 대등·상관접속 | 18 | conj |
| 명사형 부가어의 지배 범위 | 33 | obl |
| 실제 명사 술어 | 5 | obl |
| 관형절과 명사 핵 | 3 | acl |
| 범위 표현 | 1 | nmod |
| 부가절의 지배 범위 | 2 | obl |
| 대등·상관접속 | 3 | cc |
| 관형절과 명사 핵 | 1 | acl:relcl |
| 대등·상관접속 | 2 | punct |
| 대등·상관접속 | 1 | nmod |
| 인명·직함·약칭 | 2 | flat |
| 인명·직함·약칭 | 1 | det |
| 인명·직함·약칭 | 1 | nmod |
| 인명·직함·약칭 | 1 | appos |
| 대등·상관접속 | 1 | advcl |
| 실제 명사 술어 | 1 | advcl |
| 부가절의 지배 범위 | 1 | advmod |
| 원본 보존 생략절 | 1 | conj |
| 인용 내용의 병렬 | 1 | conj |
| 원본의 술어 생략 | 1 | cc |
| 명사 이차 서술 | 60 | xcomp |
| 명칭·자격 수식 | 12 | nmod |
| 범주명 결과 | 1 | obl |
| 범주명 결과 | 1 | nmod |
| 인용 내용 | 4 | ccomp |
| 원본 보존 생략절 | 1 | orphan |
| 원본 보존 생략절 | 1 | xcomp |

### 문장 루트

현재 HEAD=0인 문장 대표 핵이다.

[root](https://jungyeul.github.io/k-ud-deprel/root.html)

반면 피아트측은 논평을 거부했다.

`302003.fid.utf8-s00057` · penn-train-s150

**ROOT (0) → 거부했다 (4)** · root · 기존 `root`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>


</details>


### 문장부호

현재 구문 범위에 연결된 실제 문장부호이다.

[punct](https://jungyeul.github.io/k-ud-deprel/punct.html)

반면 피아트측은 논평을 거부했다.

`302003.fid.utf8-s00057` · penn-train-s150

**거부했다 (4) → . (5)** · punct · 기존 `punct`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [5]
- 현행 구구조 · PUNCT · 범위 [5]
- 거부하다 · 항목·문형 있음 · 후보 문형 2개
- vv:거부하다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을 V
- vv:거부하다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 명사구 주어

현행 구구조의 명사구 주어가 현재 술어에 연결된다. 은/는이나 PropBank A0만으로 판정하지 않는다.

[nsubj](https://jungyeul.github.io/k-ud-deprel/nsubj.html)

반면 피아트측은 논평을 거부했다.

`302003.fid.utf8-s00057` · penn-train-s150

**거부했다 (4) → 피아트측은 (2)** · nsubj · 기존 `nsubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-SBJ · 범위 [2]
- 현행 구구조 · NP-SBJ · 범위 [2]
- 거부하다 · 항목·문형 있음 · 후보 문형 2개
- vv:거부하다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을 V
- vv:거부하다:1.2.1.1 · X=N0-이 Y=N1-을 V
- PropBank keo-pu.01 · A0 · 범위 [2] · newswire:926

</details>


### 절 주어

현행 구구조의 주어절이다. 말단 UPOS가 NOUN이어도 절 내부 구조를 기준으로 구별한다.

[csubj](https://jungyeul.github.io/k-ud-deprel/csubj.html)

북한이 어떤 선택을 할지 주목된다.

`309009.fid.utf8-s00038` · penn-dev-s186

**주목된다 (5) → 할지 (4)** · csubj · 기존 `nsubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S-SBJ · 범위 [1, 2, 3, 4]
- 현행 구구조 · S-SBJ · 범위 [1, 2, 3, 4]
- 주목되다 · 항목·문형 있음 · 후보 문형 1개
- vv:주목되다:1.1.1.1 · X=N0-이 V
- PropBank cu-mok.01 · A1 · 범위 [1, 2, 3, 4] · newswire:13278

</details>


### 명사구 목적어

현행 구구조의 명사구 목적어가 해당 술어에 연결된다.

[obj](https://jungyeul.github.io/k-ud-deprel/obj.html)

반면 피아트측은 논평을 거부했다.

`302003.fid.utf8-s00057` · penn-train-s150

**거부했다 (4) → 논평을 (3)** · obj · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-OBJ · 범위 [3]
- 현행 구구조 · NP-OBJ · 범위 [3]
- 거부하다 · 항목·문형 있음 · 후보 문형 2개
- vv:거부하다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을 V
- vv:거부하다:1.2.1.1 · X=N0-이 Y=N1-을 V
- vv:거부하다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을 V · THM · 행위(재판\|증언\|진술\|대화)
- vv:거부하다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을 V · THM · S것\|S기
- PropBank keo-pu.01 · A1 · 범위 [3] · newswire:926

</details>


### 사격 명사구·명사구 부가어

술어에 붙는 명사구의 선택된 사격 논항 또는 부가어이다. 기본 obl에 논항과 부가어를 포함한다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html) · [obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

슈워츠 박사는 그 뒤 해고당했다.

`307010.fid.utf8-s00024` · penn-test-s342

**해고당했다 (5) → 뒤 (4)** · obl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [3, 4]
- 현행 구구조 · NP-ADV · 범위 [3, 4]
- 해고당하다 · 항목·문형 있음 · 후보 문형 1개
- vv:해고당하다:1.1.1.1 · X=N0-이 Y=N1-에게 V
- PropBank hae-ko.01 · AM-TMP · 범위 [3, 4] · newswire:9039

</details>


### 수신자

수여·소통 문형의 인간 GOL 수신자, 다른 목적어/내용절, 원본 범위와 기존 의미역이 함께 확인된다.

[iobj](https://jungyeul.github.io/k-ud-deprel/iobj.html)

영국의 스테픈 바이어스 무역산업장관은 BMW 측이 랜드로버를 매각할 계획임을 자신에게 밝혔다고 말했다.

`317003.fid.utf8-s00018` · penn-train-s3219

**밝혔다고 (11) → 자신에게 (10)** · iobj · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [10]
- 현행 구구조 · NP-COMP · 범위 [10]
- 밝히다 · 항목·문형 있음 · 후보 문형 10개
- vv:밝히다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:밝히다:1.1.2.1 · X=N0-이 Z=N2-로 Y=N1-을 V
- vv:밝히다:1.7.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V · GOL · 인간
- vv:밝히다:1.7.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V · GOL · 인간
- PropBank palk-hi.01 · A2 · 범위 [10] · newswire:19745

</details>


### 독립 서술의 선택된 보문

선택된 절 범위와 내부 주어 또는 종결형 서술이 확인된다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

문제는 그 시기가 언제인가 하는 것이다.

`309009.fid.utf8-s00035` · penn-dev-s183

**하는 (5) → 언제인가 (4)** · ccomp · 기존 `ccomp`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S-COMP · 범위 [2, 3, 4]
- 현행 구구조 · S-COMP · 범위 [2, 3, 4]
- 하다 · 항목·문형 있음 · 후보 문형 81개
- va:하다:1.1.1.1 · A-기는\|기야 Aaux
- va:하다:1.1.2.1 · A-기도 Aaux
- PropBank ha.01 · A1 · 범위 [2, 3, 4] · newswire:13266

</details>


### 명사 수식절

명사류를 수식하는 절 범위와 관형형이 확인된다. 관계절 공지시가 확인되지 않으면 기본 acl만 제시한다.

[acl](https://jungyeul.github.io/k-ud-deprel/acl.html)

첫번째는 한국경제를 글로벌화하는 것이다.

`307008.fid.utf8-s00016` · penn-train-s1396

**것이다 (4) → 글로벌화하는 (3)** · acl · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [2, 3]
- 현행 구구조 · S · 범위 [2, 3]

</details>


### 원본·의미역으로 확인한 관계절

명사 수식절과 선행 명사의 내부 논항 대응이 기존 PropBank 및 원본 범위에서 함께 확인된다.

[acl:relcl](https://jungyeul.github.io/k-ud-deprel/acl-relcl.html)

이후 이에 대한 묵묵부답은 지금까지 이어지고 있다.

`309009.fid.utf8-s00027` · penn-dev-s175

**묵묵부답은 (4) → 대한 (3)** · acl:relcl · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [2, 3]
- 현행 구구조 · S · 범위 [2, 3]

</details>


### 형용사 수식

현행 ADJP가 명사류를 수식하고 자체 주어절을 이루지 않는다.

[amod](https://jungyeul.github.io/k-ud-deprel/amod.html)

D 램의 수출가격이 이달 들어 큰 폭으로 하락했다.

`316001.fid.utf8-s00030` · penn-train-s2681

**폭으로 (7) → 큰 (6)** · amod · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [6]
- 현행 구구조 · ADJP · 범위 [6]

</details>


### 비절 부사 수식

현행 ADVP의 비절 부사 표현이 실제 수식 대상에 붙는다.

[advmod](https://jungyeul.github.io/k-ud-deprel/advmod.html)

반면 피아트측은 논평을 거부했다.

`302003.fid.utf8-s00057` · penn-train-s150

**거부했다 (4) → 반면 (1)** · advmod · 기존 `advmod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADCP · 범위 [1]
- 현행 구구조 · ADVP · 범위 [1]
- 거부하다 · 항목·문형 있음 · 후보 문형 2개
- vv:거부하다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을 V
- vv:거부하다:1.2.1.1 · X=N0-이 Y=N1-을 V
- PropBank keo-pu.01 · AM-DIS · 범위 [1] · newswire:926

</details>


### 부가절

선택된 논항절과 구별되는 부가절 범위가 원본·현행 구조에서 확인된다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

D 램의 수출가격이 이달 들어 큰 폭으로 하락했다.

`316001.fid.utf8-s00030` · penn-train-s2681

**하락했다 (8) → 들어 (5)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [4, 5]
- 현행 구구조 · S · 범위 [4, 5]
- 하락하다 · 항목·문형 있음 · 후보 문형 2개
- vv:하락하다:1.1.1.1 · X=N0-이 V
- vv:하락하다:1.2.1.1 · X=N0-이 V
- PropBank ha-rak.01 · AM-TMP · 범위 [4, 5] · newswire:16574

</details>


### 명사류의 관형 수식

의로 표시된 명사류 수식이 같은 명사구 내부의 명사류 핵에 연결된다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

빌게이츠의 총 재산은 820 억달러.

`308009.fid.utf8-s00019` · penn-dev-s133

**재산은 (3) → 빌게이츠의 (1)** · nmod · 기존 `nmod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [1]
- 현행 구구조 · NP · 범위 [1]

</details>


### 구를 이루는 명사 수식

원본과 현행 구조가 명사류 수식구를 보존하며 술어의 논항이 아니다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

뉴욕에 최근 "향기 향수 박물관"이란 새로운 박물관이 개관했다.

`307005.fid.utf8-s00016` · penn-train-s1225

**박물관이 (10) → 이란 (8)** · nmod · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [3, 4, 5, 6, 7, 8]
- 현행 구구조 · NP · 범위 [3, 4, 5, 6, 7, 8]

</details>


### 명사의 수량 수식

수 표현이 명사류의 수량을 나타내며 현재 명사구 안의 명사류 핵에 연결된다.

[nummod](https://jungyeul.github.io/k-ud-deprel/nummod.html)

빌게이츠의 총 재산은 820 억달러.

`308009.fid.utf8-s00019` · penn-dev-s133

**억달러 (5) → 820 (4)** · nummod · 기존 `nummod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [4]
- 현행 구구조 · NUM · 범위 [4]

</details>


### 명사 한정

실제 한정사가 명사구의 명사류 핵을 한정한다.

[det](https://jungyeul.github.io/k-ud-deprel/det.html)

슈워츠 박사는 그 뒤 해고당했다.

`307010.fid.utf8-s00024` · penn-test-s342

**뒤 (4) → 그 (3)** · det · 기존 `det`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [3]
- 현행 구구조 · DET · 범위 [3]

</details>


### 대등 접속어

접속어와 그것이 도입하는 접속항 및 현재 HEAD가 확인된다.

[cc](https://jungyeul.github.io/k-ud-deprel/cc.html)

법무장관 및 재무, 공보장관은 유임됐다.

`302005.fid.utf8-s00004` · penn-train-s224

**재무 (3) → 및 (2)** · cc · 기존 `cc`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADCP · 범위 [2]
- 현행 구구조 · CCONJ · 범위 [2]

</details>


### 대등접속 성분

원본·통합 구구조로 확인한 접속항 경로이다. 마지막 접속항 핵과 기존 내부 사슬을 우선한다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

법무장관 및 재무, 공보장관은 유임됐다.

`302005.fid.utf8-s00004` · penn-train-s224

**재무 (3) → 법무장관 (1)** · conj · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [1]
- 현행 구구조 · NP · 범위 [1]

</details>


### 일반명사 결합

기존 compound 분석과 원본·현행 명사구의 비격 일반명사 결합이 일치한다. 고유명사·동격·격 명사구는 제외한다.

[compound](https://jungyeul.github.io/k-ud-deprel/compound.html)

결의안은 그러나 법적 구속력은 없다.

`309004.fid.utf8-s00014` · penn-train-s1908

**구속력은 (4) → 법적 (3)** · compound · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [3]
- 현행 구구조 · NOUN · 범위 [3]

</details>


### 분리된 격·화제 표지

순수 조사 토큰이 해당 명사류에 연결된다. 인용·명명 표지와 단어 파편은 제외한다.

[case](https://jungyeul.github.io/k-ud-deprel/case.html)

유럽 조선업계가 한국을 상대로 무역장벽해소조치(TBR)를 취할 가능성이 높아졌다.

`317006.fid.utf8-s00039` · penn-train-s3354

**무역장벽해소조치 (5) → 를 (9)** · case · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [9]
- 현행 구구조 · ADP · 범위 [9]

</details>


### 호격

현행 NP-VOC의 호격 기능과 현재 외부 연결을 확인한다.

[vocative](https://jungyeul.github.io/k-ud-deprel/vocative.html)

그의 이러한 판단은 최근 선거자금법 개혁과 관련, "우리는 말과 행동이 전혀 다른 사람에게 농락당하지 않을 것"이라면서 "고어씨, 나는 당신이 그렇게 하도록 놔두지 않을 것"이라고 말한 데서 잘 드러나고 있다.

`316007.fid.utf8-s00036` · penn-train-s3041

**놔두지 (28) → 고어씨 (22)** · vocative · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-VOC · 범위 [22]
- 현행 구구조 · NP-VOC · 범위 [22]
- 놔두다 · 항목·문형 있음 · 후보 문형 3개
- vv:놔두다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-에 V
- vv:놔두다:1.2.1.1 · X=N0-이 Y=N1-을 V
- PropBank nwa-tu.01 · AM-DIS · 범위 [22] · newswire:18396

</details>


### 괄호 약어의 동격

원본 appos와 PRN, 한 성분의 대문자 약어, 바로 앞 명칭을 HEAD로 하는 괄호 범위가 일치한다.

[appos](https://jungyeul.github.io/k-ud-deprel/appos.html)

유럽 조선업계가 한국을 상대로 무역장벽해소조치(TBR)를 취할 가능성이 높아졌다.

`317006.fid.utf8-s00039` · penn-train-s3354

**무역장벽해소조치 (5) → TBR (7)** · appos · 기존 `appos`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · PRN · 범위 [6, 7, 8]
- 현행 구구조 · PRN · 범위 [6, 7, 8]

</details>


### 수신자 재판정

사전 수여·소통 문형을 먼저 조회한 뒤 원본의 수신자와 별도 대상·내용 논항을 확인했다. 사전 미기재 확장·관계 선행사·공유 논항은 개별 근거에 구별해 기록한다.

[iobj](https://jungyeul.github.io/k-ud-deprel/iobj.html)

나는 여러분에게 한국에 투자하기를 자신있게 권하고 싶다.

`307008.fid.utf8-s00028` · penn-train-s1408

**권하고 (7) → 여러분에게 (2)** · iobj · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [2]
- 현행 구구조 · NP-COMP · 범위 [2]
- 권하다 · 항목·문형 있음 · 후보 문형 5개
- vv:권하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V
- vv:권하다:1.2.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V
- vv:권하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V · GOL · 인간
- vv:권하다:1.2.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V · GOL · 인간
- PropBank kweon-ha.01 · A2 · 범위 [2] · newswire:8536

</details>


### 선택된 사격 논항 재판정

출처·목표·경험자·경쟁 상대·피해 대상·피사동자 또는 별도 목적어가 없는 청자를 선택된 사격 논항으로 구별한다. 의미역 번호나 에게만으로 판정하지 않는다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

또 전범자들은 또 이들에게 집안의 가사노동을 시키기도 했다.

`320005.fid.utf8-s00015` · penn-train-s3700

**시키기도 (7) → 이들에게 (4)** · obl:arg · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [4]
- 현행 구구조 · NP-COMP · 범위 [4]
- 시키다 · 항목·문형 있음 · 후보 문형 17개
- vv:시키다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을 V
- vv:시키다:1.2.1.1 · X=N0-이 Y=N1-을 Z=N2-을 V
- vv:시키다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을 V · GOL · 인간\|상업건물
- vv:시키다:1.4.1.1 · X=N0-이 Z=N2-에게\|을 Y=S1-라고\|도록\|게 V · GOL · 인간\|짐승
- PropBank si-khi.01 · A2 · 범위 [4] · newswire:22787

</details>


### 피동 행위자 재판정

파생 피동 형태와 사전 문형, 원본 및 기존 의미역이 피동 사건의 사격 행위자를 지지한다.

[obl:agent](https://jungyeul.github.io/k-ud-deprel/obl-agent.html)

중국 국경지역의 탈북자들이 거짓말, 도둑질 등으로 조선족들에게 외면당하고 있는 것으로 알려졌다.

`303010.fid.utf8-s00040` · penn-test-s143

**외면당하고 (9) → 조선족들에게 (8)** · obl:agent · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [8]
- 현행 구구조 · NP-COMP · 범위 [8]
- 외면당하다 · 항목·문형 있음 · 후보 문형 1개
- vv:외면당하다:1.1.1.1 · X=N0-이 Y=N1-에게\|에게서\|로부터 V
- vv:외면당하다:1.1.1.1 · X=N0-이 Y=N1-에게\|에게서\|로부터 V · MAG · 인간\|단체
- PropBank oe-myeon.01 · A0 · 범위 [8] · newswire:3815

</details>


### 복합 술어 범위의 사격 성분

현재 계사·본용언 HEAD를 유지하면서 사격 성분이라는 관계를 확인했다. 어휘 술어의 직접 선택이나 iobj를 강제하지 않고 기본 obl을 제안한다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

이와 함께 중국의 세계무역기구 (WTO) 가입을 위한 중국과의 합의에 대해 의회의 승인을 얻어내려는 클린턴 대통령에게는 경상수지 적자 확대가 큰 부담으로 작용할 전망이다.

`316000.fid.utf8-s00007` · penn-test-s539

**전망이다 (25) → 대통령에게는 (18)** · obl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP-1 · 범위 [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
- 현행 구구조 · NP-COMP · 범위 [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
- 작용하다 · 항목·문형 있음 · 후보 문형 2개
- vv:작용하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:작용하다:1.1.2.1 · X=N0-이 Y=N1-로 V

</details>


### 생략 잔여 성분 재판정

원본의 빈 술어가 제거되어 현재 명사 HEAD와 함께 남은 성분이다. 생략된 술어를 추가하지 않고 실제 간선에 orphan을 부착한다.

[orphan](https://jungyeul.github.io/k-ud-deprel/orphan.html)

한편 만찬이 이날 시작되기 직전 김 대통령은 참피 대통령에게 무궁화대훈장을, 참피 대통령은 김 대통령에게 대십자 기사훈장을 각각 교환한 뒤 사진촬영을 함께 했다.

`303001.fid.utf8-s00038` · penn-train-s287

**무궁화대훈장을 (10) → 대통령에게 (9)** · orphan · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [8, 9]
- 현행 구구조 · NP-COMP · 범위 [8, 9]
- 교환하다 · 항목·문형 있음 · 후보 문형 6개
- vv:교환하다:1.1.1.1 · X=N0-이 Z=N2-와 (서로) Y=N1-을 V
- vv:교환하다:1.1.2.1 · X+Z=N0-이 (서로) Y=N1-을 V

</details>


### 병렬 수신자 대응 간선

원본의 병렬절에서 같은 수신자 자리에 대응하는 성분들을 현재 마지막 수신자 HEAD에 연결한 간선이다. 절 내부 생략 잔여 성분의 orphan과 구별한다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

주 룽지 총리도 장 쩌민 총서기, 리 펑 전인대 상무위원장 및 자신이 김정일에게, 그리고 그가 홍성남 정무원 총리에게 전하는 정중한 안부인사를 백 외무상이 전달해달라고 요청했다.

`320008.fid.utf8-s00062` · penn-train-s3875

**총리에게 (20) → 김정일에게 (14)** · conj · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [14]
- 현행 구구조 · NP-COMP · 범위 [14]
- 전하다 · 항목·문형 있음 · 후보 문형 5개
- vv:전하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:전하다:1.1.2.1 · X=S0-고 Y=N1-에 V

</details>


### 원본 명사구 내부의 명사 수식

원본의 명사 수식 범위와 현재 명사류 핵을 확인했다. 무표지 고유명사·단위 명사 수식을 복합어 또는 동격으로 일괄 처리하지 않는다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

폭스 TV 방송은 1 명이 사망했다고 전했다.

`302001.fid.utf8-s00009` · penn-train-s9

**방송은 (3) → 폭스 (1)** · nmod · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [1]
- 현행 구구조 · PROPN · 범위 [1]

</details>


### 원본으로 확인한 복합 명사

무표지 일반명사 결합과 원래 compound, 원본의 같은 명사구 범위가 일치한다. 고유명사·실제 격 성분·접속·주어/목적어는 제외한다.

[compound](https://jungyeul.github.io/k-ud-deprel/compound.html)

그는 또 총통 취임일인 "5 월 20 일 이전에 중국을 친선방문하고 싶다"고 밝혔다.

`320000.fid.utf8-s00005` · penn-test-s670

**취임일인 (4) → 총통 (3)** · compound · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [3]
- 현행 구구조 · NOUN · 범위 [3]
- 이다 · grammatical_copula_lexical_homographs_excluded · 후보 문형 0개

</details>


### 띄어 쓴 이름·호칭

원본과 형태 정보가 이름·호칭의 비구조적 연쇄를 지지한다. 현재 기술적 HEAD를 유지하며 공개 지침의 첫 요소 HEAD 기본값과의 차이를 기록한다.

[flat](https://jungyeul.github.io/k-ud-deprel/flat.html)

슈워츠 박사는 그 뒤 해고당했다.

`307010.fid.utf8-s00024` · penn-test-s342

**박사는 (2) → 슈워츠 (1)** · flat · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [1]
- 현행 구구조 · PROPN · 범위 [1]

</details>


### 명시적 수량과 단위

원본에서 수 표현이 실제 수량 단위·명사에 연결되며 삽입 괄호 안에서도 같은 관계를 보존한다.

[nummod](https://jungyeul.github.io/k-ud-deprel/nummod.html)

지난 98 년의 시점과 지금은 2 년이라는 시간적인 간격이 있고 주변환경과 정세가 많이 달라졌다.

`309009.fid.utf8-s00028` · penn-dev-s176

**년이라는 (7) → 2 (6)** · nummod · 기존 `nummod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [6]
- 현행 구구조 · NUM · 범위 [6]
- None · 기능형태 또는 원형 미복원 · 후보 문형 0개

</details>


### 재명명·번역 동격

원본 PRN과 현재 연결이 바로 앞 명칭의 번역·약칭·재명명을 지지한다. 길이·나이·소속 설명과 다른 명사에 잘못 연결된 약칭은 제외한다.

[appos](https://jungyeul.github.io/k-ud-deprel/appos.html)

그리스가 9 일 유럽연합(EU)의 단일통화인 유로 가맹을 신청했다.

`310004.fid.utf8-s00001` · penn-train-s2373

**유럽연합 (4) → EU (6)** · appos · 기존 `appos`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · PRN · 범위 [5, 6, 7]
- 현행 구구조 · PRN · 범위 [5, 6, 7]

</details>


### 분리된 실제 조사

명사·인용 표현 뒤에 분리된 순수 격·관형·화제·접속 조사가 자신의 명사류 핵에 연결된다. 파생 접사와 인용 표지는 제외한다.

[case](https://jungyeul.github.io/k-ud-deprel/case.html)

그리스가 9 일 유럽연합(EU)의 단일통화인 유로 가맹을 신청했다.

`310004.fid.utf8-s00001` · penn-train-s2373

**유럽연합 (4) → 의 (8)** · case · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [8]
- 현행 구구조 · ADP · 범위 [8]

</details>


### 분리된 실제 계사

계사와 그 굴절 어미만으로 된 토큰이 현재 명사류 서술 핵에 종속된다. 명사·용언 내용 성분에 cop를 거꾸로 붙이지 않는다.

[cop](https://jungyeul.github.io/k-ud-deprel/cop.html)

그는 일본의 지원이 아시아 위기국들의 회복에 중요한 역할을 했다면서 미야자와 플랜이 "매우 효과적"인 것으로 판단한다고 덧붙였다.

`303003.fid.utf8-s00003` · penn-train-s349

**효과적 (14) → 인 (16)** · cop · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [16]
- 현행 구구조 · VERB · 범위 [16]

</details>


### 문법화된 수 있다·없다 내부

원본 VX 단위가 가능성 표현 수 있다/없다를 하나의 보조용언으로 묶는다. 자유로운 명사 수와 구별하고 현재 기술적 HEAD를 우선한다.

[fixed](https://jungyeul.github.io/k-ud-deprel/fixed.html)

북한영화를 지방에서도 수시로 감상할 수 있게 됐다.

`306010.fid.utf8-s00001` · penn-test-s209

**있게 (6) → 수 (5)** · fixed · 기존 `fixed`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [5]
- 현행 구구조 · NOUN · 범위 [5]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A

</details>


### 경동사 구성의 독립 목적어

원본 NP-OBJ의 명사구·대격 실현과 사전의 목적어/술어명사 문형, 기존 의미역이 일치한다. LV 표지만으로 compound:lvc를 강제하지 않는다.

[obj](https://jungyeul.github.io/k-ud-deprel/obj.html)

A 구간의 경우 5 천만달러 이하로는 공사를 하기가 어렵다.

`306000.fid.utf8-s00040` · penn-test-s200

**하기가 (8) → 공사를 (7)** · obj · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-OBJ-LV · 범위 [7]
- 현행 구구조 · NP-OBJ · 범위 [7]
- 하다 · 항목·문형 있음 · 후보 문형 81개
- va:하다:1.1.1.1 · A-기는\|기야 Aaux
- va:하다:1.1.2.1 · A-기도 Aaux
- vv:하다:1.1.5.1 · X=N0-이 Y=N1-을 Z=N2-처럼\|대로 V · THM · 구체물\|추상적대상
- vv:하다:1.1.6.1 · X=N0-이 Y=N1-을 ADV V · THM · 구체물\|추상적대상
- PropBank ha.01 · A1 · 범위 [7] · newswire:4105

</details>


### 경동사 구성의 명사 주어

원본 NP-SBJ의 명사구와 주격 실현을 보존한다. 의미역 번호를 csubj로 변환하지 않는다.

[nsubj](https://jungyeul.github.io/k-ud-deprel/nsubj.html)

보고서에 따르면 탈북자들은 객관적인 사실에 대해서는 비교적 솔직하지만 자신의 경력 등에 대해 거짓말을 많이 하고 있으며 심지어는 도움을 주는 중국내 친척들에게도 금방 탄로가 날 거짓말을 한다.

`303010.fid.utf8-s00044` · penn-test-s147

**날 (24) → 탄로가 (23)** · nsubj · 기존 `csubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-SBJ-LV · 범위 [23]
- 현행 구구조 · NP-SBJ · 범위 [23]
- 나다 · 항목·문형 있음 · 후보 문형 43개
- vv:나다:1.1.1.1 · X=N0-이 Y=N1-에서 V
- vv:나다:1.2.1.1 · Y=N1-에 X=N0-이 V
- vv:나다:1.1.1.1 · X=N0-이 Y=N1-에서 V · THM · 구체물
- vv:나다:1.2.1.1 · Y=N1-에 X=N0-이 V · THM · (상처\|자국)\|(여드름\|종기)\|(털\|이)
- PropBank na.01 · C-A1 · 범위 [23] · newswire:3846

</details>


### 사전과 원본이 지지하는 경동사 결합

원본의 명시적 LV와 사전 Npr 또는 대응 파생 술어를 확인했다. 독립 격 명사구와 구별되는 내용 명사·약한 동사의 결합이다.

[compound:lvc](https://jungyeul.github.io/k-ud-deprel/compound-lvc.html)

뉴욕타임스는 5 일 두 후보가 표방하는 외교정책의 특징을 비교하면서 '조언과 본능의 차이'로 구분지었다.

`306002.fid.utf8-s00048` · penn-train-s709

**지었다 (17) → 구분 (16)** · compound:lvc · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-OBJ-LV · 범위 [16]
- 현행 구구조 · NP-OBJ · 범위 [16]
- 구분짓다 · 항목·문형 있음 · 후보 문형 4개
- vv:구분짓다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-와 V
- vv:구분짓다:1.1.2.1 · X=N0-이 Y+Z=N1-을 V
- PropBank cis.01 · C-A1 · 범위 [16] · newswire:4572

</details>


### 사전 문형의 선택된 사격 논항

실제 조사 또는 같은 명사구에 붙은 분리 조사를 사전 논항 자리와 대조했다. 원본 NP-COMP와 기존 의미역의 범위를 함께 확인한다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

D 램의 수출가격이 이달 들어 큰 폭으로 하락했다.

`316001.fid.utf8-s00030` · penn-train-s2681

**들어 (5) → 이달 (4)** · obl:arg · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [4]
- 현행 구구조 · NP-COMP · 범위 [4]
- 들다 · 항목·문형 있음 · 후보 문형 35개
- vv:들다:1.1.1.1 · X=N0-이 Y=N1-에\|로 V
- vv:들다:1.2.1.1 · X=N0-이 Y=N1-에\|로 V
- PropBank teul.02 · A2 · 범위 [4] · newswire:16572

</details>


### 통제되는 이차 서술

사전의 결과·서술 보충어 자리와 원본 NP/S-COMP를 확인하고, 현재 상위 주어·목적어가 그 서술의 대상을 정하는 경우에만 적용한다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

로스 차관보는 "아시아에 대한 미국의 이해 관계가 너무 커서 어떤 대통령도 아시아를 우선시할 것"이라고 강조하면서 아시아 정책에서 미국과 중국의 관계가 수년내 "핵심 요소"가 될 것이라고 덧붙였다.

`306000.fid.utf8-s00047` · penn-test-s207

**될 (30) → 요소 (27)** · xcomp · 기존 `csubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [25, 26, 27, 28, 29]
- 현행 구구조 · NP-COMP · 범위 [25, 26, 27, 28, 29]
- 되다 · 항목·문형 있음 · 후보 문형 50개
- va:되다:1.1.1.1 · Y=N1-에게\|이 X=N0-이 A
- va:되다:2.1.1.1 · X=N0-이 A
- PropBank toe.01 · A2 · 범위 [25, 26, 27, 28, 29] · newswire:4136

</details>


### 사전·원본의 선택된 절

원본의 선택된 명사화·내용절과 사전의 절 논항 문형을 확인했다. 무주어라는 이유만으로 xcomp를 부착하지 않는다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

지난 1960 년부터 남자들도 향기 향수 사용자가 되기 시작했다.

`307005.fid.utf8-s00029` · penn-train-s1238

**시작했다 (9) → 되기 (8)** · ccomp · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S-OBJ · 범위 [5, 6, 7, 8]
- 현행 구구조 · S-OBJ · 범위 [5, 6, 7, 8]
- 시작하다 · 항목·문형 있음 · 후보 문형 4개
- vv:시작하다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:시작하다:1.1.2.1 · X=N0-이 Y=S것1-을 V
- PropBank si-cak.01 · A1 · 범위 [5, 6, 7, 8] · newswire:7761

</details>


### 선택·공유 주어가 확인된 열린 보충부

사전의 보조·개시·결과 구성과 주어 공유 조건을 확인했다. 현재 하위 술어에 독립된 명시적 주어가 있으면 적용하지 않는다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

북한영화를 지방에서도 수시로 감상할 수 있게 됐다.

`306010.fid.utf8-s00001` · penn-test-s209

**됐다 (7) → 있게 (6)** · xcomp · 기존 `aux`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [1, 2, 3, 4, 5, 6]
- 현행 구구조 · VP · 범위 [5, 6]
- 되다 · 항목·문형 있음 · 후보 문형 50개
- va:되다:1.1.1.1 · Y=N1-에게\|이 X=N0-이 A
- va:되다:2.1.1.1 · X=N0-이 A

</details>


### 명사 핵에 붙는 원본 관형절

원본의 관형 서술과 현재 명사류 핵을 확인한다. 독립 명사 핵이 있는 관형절과 선택된 명사화절을 구별한다.

[acl](https://jungyeul.github.io/k-ud-deprel/acl.html)

검찰은 또 이들과 별도로 270 명을 내사 중이다.

`306003.fid.utf8-s00032` · penn-train-s771

**중이다 (8) → 내사 (7)** · acl · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [2, 3, 4, 5, 6, 7]
- 현행 구구조 · VP · 범위 [2, 3, 4, 5, 6, 7]
- 이다 · grammatical_copula_lexical_homographs_excluded · 후보 문형 0개

</details>


### 어휘 형용사 수식

native 형용사·관형형과 통합 ADJP, 명사류 핵을 확인한다. 자체 주어가 있는 관형 서술은 제외한다.

[amod](https://jungyeul.github.io/k-ud-deprel/amod.html)

코언 장관은 서한에서 미국 방산업체인 레이시언에 대한 자신의 지지를 강조하면서 보잉사가 참여하는 메테오르 컨소시엄이 미국과 유럽간 진정한 협력의 표상이라는 논리에 이의를 제기했다.

`310003.fid.utf8-s00042` · penn-train-s2355

**표상이라는 (19) → 진정한 (17)** · amod · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [17]
- 현행 구구조 · ADJP · 범위 [17]
- None · 기능형태 또는 원형 미복원 · 후보 문형 0개

</details>


### 원본의 비선택 부가절

원본의 부가 범위와 용언 연결형을 확인하며, 선택된 절이나 기존 핵심 의미역과 충돌하는 경우는 제외한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

이들 두 후보를 비교하면, 고어 부통령이 노력을 통해 확신을 얻는 성격이라면 부시 지사는 본능적인 판단에 의지하는 스타일이다.

`316007.fid.utf8-s00043` · penn-train-s3048

**스타일이다 (18) → 성격이라면 (12)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [6, 7, 8, 9, 10, 11, 12]
- 현행 구구조 · NP · 범위 [6, 7, 8, 9, 10, 11, 12]
- 이다 · grammatical_copula_lexical_homographs_excluded · 후보 문형 0개

</details>


### 사전으로 확인한 본동사의 선택절

하다의 결정·인용 본동사 어의, 선택된 명사화·질문절과 현재 하위 주어 연결을 확인했다. 단순 보조용언 전체를 ccomp로 바꾼 것이 아니다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

대한항공은 서울-뉴욕 노선도 115 만원에서 127 만원으로 인상하고 서울-홍콩 노선은 50 만원에서 54 만원으로 올리기로 했다.

`303007.fid.utf8-s00013` · penn-train-s531

**했다 (20) → 올리기로 (19)** · ccomp · 기존 `root`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
- 현행 구구조 · VP · 범위 [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
- 하다 · 항목·문형 있음 · 후보 문형 81개
- va:하다:1.1.1.1 · A-기는\|기야 Aaux
- va:하다:1.1.2.1 · A-기도 Aaux
- vv:하다:2.25.1.1 · X=N0-이 Z=N2-로 Y=N1-을 V · INS · 자연음식물
- vv:하다:2.26.1.1 · X=N0-이 Y=N1-을 Z=N2-로 V · FNS · 온

</details>


### 채택한 기능핵의 서술 보충부

사용자가 채택한 기능핵 서술 보충부 기준을 적용했다. 기존 두 사전·원본 판정을 보존하고 현재 HEAD와 본용언 논항을 이동하지 않은 채 ccomp를 부착한다. 표준 UD의 aux를 역방향 부착한 것이 아니라 ccomp의 프로젝트별 정의 확장이다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

그러나 이들은 모두 혐의사실을 부인하고 있다.

`320008.fid.utf8-s00044` · penn-train-s3857

**있다 (6) → 부인하고 (5)** · ccomp · 기존 `root`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [3, 4, 5]
- 현행 구구조 · VP · 범위 [4, 5]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A

</details>


### 인용 기능핵의 내용절

세종사전의 가능한 문형, 표준국어대사전의 인용 기능, Penn 원본의 서술 범위를 대조한 내용절이다. 현재 표지가 지배하는 서술 보충부에 채택한 ccomp 확장 기준을 적용한다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

대변인은 "EU가 협상 재개 준비를 갖추고 있다"고 덧붙였다.

`310004.fid.utf8-s00012` · penn-train-s2384

**고 (10) → 있다 (8)** · ccomp · 기존 `aux`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [4, 5, 6, 7, 8]
- 현행 구구조 · ADJP · 범위 [4, 5, 6, 7, 8]
- 덧붙이다 · 항목·문형 있음 · 후보 문형 3개
- vv:덧붙이다:1.1.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V
- vv:덧붙이다:1.2.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V

</details>


### 명사형 인용 발화 단편

원본 NP-COMP를 보존하는 명사형 발화 단편이다. 외부 술어의 내용 인용 용법을 확인하며 필수 통제나 빈 계사를 가정하지 않는다. 인용 발화 단편을 포함하는 ccomp와 현재 기능핵 방향을 함께 적용한다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

프랑스의 시라크 총리는 김 대통령에게 "도덕적 스승이자 길잡이"라고 했고, 요하네스 라우 독일 대통령은 "한국 민주주의의 아버지"라고 표현했다.

`310007.fid.utf8-s00017` · penn-train-s2554

**라고 (23) → 아버지 (21)** · ccomp · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [21]
- 현행 구구조 · NP · 범위 [21]
- 표현하다 · 항목·문형 있음 · 후보 문형 5개
- vv:표현하다:1.1.1.1 · X=N0-이 Z=N2-에게\|에 Y=N1-을 V
- vv:표현하다:1.1.2.1 · X=N0-이 Y=N1-을 ADV V

</details>


### 명명·평가의 명사 이차 서술

원본 목적어 또는 원본 관계절의 목적어 공백에 대응하는 대상을 확인한 명사 이차 서술이다. 명사 보어를 독립 절로 바꾸지 않고 현재 중개 표지 아래에서 xcomp로 기록한다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

한나라당 이회창 총재는 이날 대전동구 지구당 정기대회에 참석, "이번 선거가 끝나면 민주당과 자민련은 다시 손잡을 것"이라며 자민련을 `사이비 야당'이라고 비난했다.

`316009.fid.utf8-s00046` · penn-dev-s308

**이라고 (26) → 야당 (24)** · xcomp · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [24]
- 현행 구구조 · NOUN · 범위 [24]
- 비난하다 · 항목·문형 있음 · 후보 문형 3개
- vv:비난하다:1.1.1.1 · X=N0-이 Y=N1-을\|에대해 V
- vv:비난하다:1.1.2.1 · X=N0-이 Y=N1-을\|에대해 V

</details>


### 인용된 이름·제목의 명사 관계

원본은 이름·제목을 포함하는 명사 수식 구성이다. 현재 인용 표지가 명사구를 대표하는 방향을 유지하여 내부 이름 핵을 nmod로 연결한다. 표지를 명사로 재태깅하거나 이름 전체를 절로 만들지 않는다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

뉴욕에 최근 "향기 향수 박물관"이란 새로운 박물관이 개관했다.

`307005.fid.utf8-s00016` · penn-train-s1225

**이란 (8) → 박물관 (6)** · nmod · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [6]
- 현행 구구조 · NOUN · 범위 [6]
- 개관하다 · 항목·문형 있음 · 후보 문형 4개
- vv:개관하다:1.1.1.1 · X=N0-이 Y=N1-을\|에대해 V
- vv:개관하다:1.1.2.1 · X=N0-이 Y=N1-을\|에대해 Z=S2-고 V

</details>


### 원본 문맥의 개별 판정

원본의 문부상 겸 과학기술청 장관은 겸으로 이어진 동일 인물의 병렬 직함이다. 인명 flat과 구별한다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

문용린 교육부 장관과 일본 나카소네 히로후미 (중회근 홍문) 문부상 겸 과학기술청 장관은 20 일 오전 서울 정부중앙청사 16 층 교육부 회의실에서 양국간 교육현안을 논의했다.

`320004.fid.utf8-s00007` · penn-train-s3635

**장관은 (14) → 문부상 (11)** · conj · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [11]
- 현행 구구조 · PROPN · 범위 [11]
- 논의하다 · 항목·문형 있음 · 후보 문형 4개
- vv:논의하다:1.1.1.1 · X=N0-이 Z=N2-와 (서로) Y=N1-에대해\|을 V
- vv:논의하다:1.1.2.1 · X+Z=N0-이 (서로) Y=N1-에대해\|을 V

</details>


### 인명·직함과 소속

원본의 고유명사·직함 범위와 명사 수식을 대조했다. 사람 이름·직함 연쇄는 현재 대표 핵을 유지한 flat, 국가·기관 소속은 nmod로 구별한다.

[flat](https://jungyeul.github.io/k-ud-deprel/flat.html)

라칭거 추기경은 이 문건을 마련한 국제신학위원회의 의장직을 맡고 있다.

`308003.fid.utf8-s00041` · penn-train-s1594

**추기경은 (2) → 라칭거 (1)** · flat · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [1]
- 현행 구구조 · PROPN · 범위 [1]
- 맡다 · 항목·문형 있음 · 후보 문형 3개
- vv:맡다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:맡다:2.1.1.1 · X=N0-이 Npr1-을 V

</details>


### 비선택 배경·수단·조건 서술

원본의 비선택 서술 범위이며 현재 외부 술어의 논항절로 분석할 근거가 없다. 수단·조건·배경 등의 부가 관계로 기록한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

자본금은 1 억 5 천만엔으로, 3 사가 균등 분할한다.

`309009.fid.utf8-s00076` · penn-dev-s224

**분할한다 (10) → 천만엔으로 (5)** · advcl · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [1, 2, 3, 4, 5]
- 현행 구구조 · S · 범위 [1, 2, 3, 4, 5]
- 분할하다 · 항목·문형 있음 · 후보 문형 1개
- vv:분할하다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-로 V
- vv:분할하다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-로 V · FNS · 수
- PropBank pun-hal.01 · AM-DIS · 범위 [1, 2, 3, 4, 5] · newswire:13448

</details>


### 선택된 내용절

원본 S-COMP/S-OBJ 또는 사전의 선택절 범위를 확인했다. 명시적 주어가 없다는 이유로 필수 통제를 추정하지 않고 내용절로 기록한다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

또 연료전지에 화석 연료를 사용하기에는 고질적 문제가 도사리고 있었다.

`316006.fid.utf8-s00043` · penn-train-s2980

**도사리고 (8) → 사용하기에는 (5)** · ccomp · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S-COMP-1 · 범위 [1, 2, 3, 4, 5]
- 현행 구구조 · S-COMP · 범위 [1, 2, 3, 4, 5]
- 도사리다 · 항목·문형 있음 · 후보 문형 2개
- vv:도사리다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:도사리다:1.2.1.1 · X=N0-이 Y=N1-을 V
- PropBank to-sa-ri.01 · A2 · 범위 [1, 2, 3, 4, 5] · newswire:18113

</details>


### 원본 사격·명사 수식

원본의 비절 명사구 부가 범위와 현재 술어/명사 핵을 구별했다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

이 관계자는 "르노, 현대 외에도 인수의사를 표시한 유럽 업체가 하나 더 있다"고 덧붙였다.

`317001.fid.utf8-s00003` · penn-train-s3115

**더 (13) → 하나 (12)** · nmod · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [12]
- 현행 구구조 · NP-ADV · 범위 [12]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A

</details>


### 병렬 서술

원본의 병렬 서술 범위와 보존한 접속항 경로 및 대등 연결형이 일치한다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

발표문에 따르면 실내 정치집회는 개최할 수 있으나 확성기는 사용할 수 없다.

`316002.fid.utf8-s00005` · penn-train-s2708

**사용할 (9) → 있으나 (7)** · conj · 기존 `aux`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [3, 4, 5, 6, 7]
- 현행 구구조 · S · 범위 [3, 4, 5, 6, 7]
- 사용하다 · 항목·문형 있음 · 후보 문형 1개
- vv:사용하다:1.1.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V

</details>


### 술어 연결 부가절

원본의 비선택 술어 연결과 현재 외부 술어의 범위를 보존한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

이탈리아는 모잠비크의 부채 약 5 억달러를 탕감해 주기로 했다고 총리실 관계자가 밝혔다.

`303003.fid.utf8-s00042` · penn-train-s387

**했다고 (9) → 주기로 (8)** · advcl · 기존 `aux`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [2, 3, 4, 5, 6, 7, 8]
- 현행 구구조 · VP · 범위 [2, 3, 4, 5, 6, 7, 8]
- 하다 · 항목·문형 있음 · 후보 문형 81개
- va:하다:1.1.1.1 · A-기는\|기야 Aaux
- va:하다:1.1.2.1 · A-기도 Aaux
- vv:하다:2.25.1.1 · X=N0-이 Z=N2-로 Y=N1-을 V · INS · 자연음식물
- vv:하다:2.26.1.1 · X=N0-이 Y=N1-을 Z=N2-로 V · FNS · 온
- PropBank ha.05 · A1 · 범위 [2, 3, 4, 5, 6, 7, 8] · newswire:2398

</details>


### 목적·수단·관련 서술

두 사전과 원본에서 목적·대상·수단·포함·관련 범위를 나타내는 관계 술어를 확인했다. 원본 S-COMP만으로 외부 술어의 내용절을 강제하지 않고 내부 명사 논항을 보존한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

그렇지만 특사파견에 대해서는 여전히 함구했다.

`309009.fid.utf8-s00026` · penn-dev-s174

**함구했다 (5) → 대해서는 (3)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [2, 3]
- 현행 구구조 · S · 범위 [2, 3]
- 함구하다 · 항목·문형 있음 · 후보 문형 1개
- vv:함구하다:1.1.1.1 · X=N0-이 Y=N1-에대해 V
- PropBank ham-ku.01 · A1 · 범위 [2, 3] · newswire:13231

</details>


### 한 표면 어절 내부 보조 구성

두 사전과 원본에서 이미 확인한 보조 구성이다. 현재 두 행을 유지하므로 채택한 기능핵 서술 보충부 ccomp를 내부 간선에 기록한다. 어절 병합 시 이 내부 간선은 없어지며 붙여쓰기만으로 compound를 부착하지 않는다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

IMF 총재는 전통적으로 유럽인사가 맡아왔다.

`303002.fid.utf8-s00031` · penn-train-s332

**왔다 (6) → 맡아 (5)** · ccomp · 기존 `root`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [5]
- 현행 구구조 · VP · 범위 [5]
- 오다 · 항목·문형 있음 · 후보 문형 21개
- vv:오다:1.1.1.1 · X=N0-이 V
- vv:오다:1.2.1.1 · X=N0-이 V

</details>


### 원본 명사 관계

현재 명사 핵과 원본의 명사 성분 범위가 확인된다. 병렬·수량·인명·동격이 아닌 기본 명사 수식 관계를 기록한다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

한국은 지난해 말 세계 7 대 순채권국가가 되었다.

`307008.fid.utf8-s00012` · penn-train-s1392

**순채권국가가 (7) → 대 (6)** · nmod · 기존 `fixed`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [6]
- 현행 구구조 · NOUN · 범위 [6]
- 되다 · 항목·문형 있음 · 후보 문형 50개
- va:되다:1.1.1.1 · Y=N1-에게\|이 X=N0-이 A
- va:되다:2.1.1.1 · X=N0-이 A

</details>


### 명사 수량·서수

현재 명사류 핵의 수량·측정 또는 시각을 나타내는 원본 수 표현이다.

[nummod](https://jungyeul.github.io/k-ud-deprel/nummod.html)

금년 영화제에서는 모두 1 만 8 천여 관객이 출품작들을 감상한 것으로 집계됐다.

`320001.fid.utf8-s00008` · penn-train-s3501

**관객이 (8) → 천여 (7)** · nummod · 기존 `nummod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [7]
- 현행 구구조 · NOUN · 범위 [7]
- 감상하다 · 항목·문형 있음 · 후보 문형 1개
- vv:감상하다:1.1.1.1 · X=N0-이 Y=N1-을 V

</details>


### 원본 명사구 내부 절

원본의 절·서술이 명사구 내부의 실제 명사 핵을 수식한다. 명사 핵과 내부 논항 범위를 보존한다.

[acl](https://jungyeul.github.io/k-ud-deprel/acl.html)

라아드 변호사의 피살과 샤리프 전 총리의 재판이 관련이 있는지 여부는 아직 알려지지 않았다.

`310010.fid.utf8-s00007` · penn-test-s484

**여부는 (10) → 있는지 (9)** · acl · 기존 `ccomp`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [1, 2, 3, 4, 5, 6, 7, 8, 9]
- 현행 구구조 · S · 범위 [1, 2, 3, 4, 5, 6, 7, 8, 9]
- 알리다 · 항목·문형 있음 · 후보 문형 8개
- vv:알리다:1.1.1.1 · X=N0-이 Z=N2-에\|에게 Y=N1-을\|에대해 V
- vv:알리다:1.1.2.1 · X=N0-이 Z=N2-에게\|에 Y=S1-고 V
- 알려지다 · 항목·문형 있음 · 후보 문형 1개
- vv:알려지다:1.1.1.1 · X=N0-이 Y=N1-에\|에게 V

</details>


### 원본 목적어

원본 목적어의 범주와 현재 지배 술어를 확인했다. 절 목적어와 명사구 목적어를 구별한다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

나는 여러분에게 한국에 투자하기를 자신있게 권하고 싶다.

`307008.fid.utf8-s00028` · penn-train-s1408

**권하고 (7) → 투자하기를 (4)** · ccomp · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S-OBJ · 범위 [3, 4]
- 현행 구구조 · S-OBJ · 범위 [3, 4]
- 권하다 · 항목·문형 있음 · 후보 문형 5개
- vv:권하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V
- vv:권하다:1.2.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V
- vv:권하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V · THM · 음식\|알콜음료(술)\|담배
- vv:권하다:1.2.1.1 · X=N0-이 Z=N2-에게 Y=N1-을 V · THM · 구체물
- PropBank kweon-ha.01 · A1 · 범위 [3, 4] · newswire:8536

</details>


### 의존명사 내부 관형절

사전에서 확인한 실제 의존명사 핵과 원본의 관형 서술 범위이다. 인용문의 마지막 핵으로 사용되더라도 의존명사의 내부 절을 보존한다.

[acl](https://jungyeul.github.io/k-ud-deprel/acl.html)

OECD는 그러나 이 방안이 아직도 `잠정적인' 것이며 추가 검토를 거쳐 변경될 수 있다고 밝혔다.

`316003.fid.utf8-s00050` · penn-train-s2811

**것이며 (9) → 잠정적인 (7)** · acl · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [6, 7, 8]
- 현행 구구조 · VP · 범위 [6, 7, 8]
- 변경되다 · 항목·문형 있음 · 후보 문형 1개
- vv:변경되다:1.1.1.1 · X=N0-이 Y=N1-로 V

</details>


### 문법화된 추측 표현

원본 VX의 것 같다 추측 구성이며 자유로운 지시 명사와 구별된다. 현재 기능핵을 기술적 대표로 유지한 문법화 단위의 내부 성분이다.

[fixed](https://jungyeul.github.io/k-ud-deprel/fixed.html)

북한이 즉각 긍정적인 호응을 할 것 같지는 않다는 관측은 바로 이런 맥락에서이다.

`309009.fid.utf8-s00030` · penn-dev-s178

**같지는 (7) → 것 (6)** · fixed · 기존 `fixed`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [6]
- 현행 구구조 · NOUN · 범위 [6]
- 같다 · 항목·문형 있음 · 후보 문형 11개
- va:같다:1.1.1.1 · X=N0-이 Y=N1-와 (서로) A
- va:같다:1.1.2.1 · X+Y=N0-이 (서로) A

</details>


### 시점 상한·하한 서술

사전의 이르다·빠르다·늦다와 원본 문맥에서 시점의 상한·하한을 정하는 조건 서술이다. 실제 시간 표현을 수식하는 현재 HEAD를 유지한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

이르면 내년부터 일본의 수능시험인 `센타 시험'에 한국어가 제 2 외국어로 포함될 전망이다.

`320004.fid.utf8-s00005` · penn-train-s3633

**내년부터 (2) → 이르면 (1)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [1]
- 현행 구구조 · S · 범위 [1]
- 포함되다 · 항목·문형 있음 · 후보 문형 1개
- vv:포함되다:1.1.1.1 · X=N0-이 Y=N1-에 V

</details>


### 원본 문맥의 개별 판정

세종사전 상관없다와 표준국어대사전 상관-없다의 형용사 항목 및 원본의 상관없다 문맥을 확인했다. 현재 한 어절을 두 행으로 분석한 내부 결합이며 명사 주어를 새로 가정하지 않는다. HEAD와 토큰은 유지한다.

[compound](https://jungyeul.github.io/k-ud-deprel/compound.html)

그는 "이 여성이 유럽인이 아니거나 공공분야에서 경력이 없다 해도 상관없다"고 덧붙였다.

`302001.fid.utf8-s00022` · penn-train-s22

**없다 (12) → 상관 (11)** · compound · 기존 `nsubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [11]
- 현행 구구조 · NP-COMP · 범위 [11]
- 없다 · 항목·문형 있음 · 후보 문형 18개
- va:없다:1.1.1.1 · X=N0-이 A
- va:없다:1.1.2.1 · Y=N1-에 X=N0-이 A
- PropBank eops.01 · A2 · 범위 [11] · newswire:305

</details>


### 원본 목적어

원본 목적어의 범주와 현재 지배 술어를 확인했다. 절 목적어와 명사구 목적어를 구별한다.

[obj](https://jungyeul.github.io/k-ud-deprel/obj.html)

외국인 관광객을 대상으로 한 대규모 할인행사인 제 2 차 `코리아 그랜드 세일'이 내달 7 일부터 한달간 전국 주요 도시 및 관광지에서 열린다.

`302001.fid.utf8-s00051` · penn-train-s51

**한 (4) → 관광객을 (2)** · obj · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-OBJ · 범위 [1, 2]
- 현행 구구조 · NP-OBJ · 범위 [1, 2]
- 하다 · 항목·문형 있음 · 후보 문형 81개
- va:하다:1.1.1.1 · A-기는\|기야 Aaux
- va:하다:1.1.2.1 · A-기도 Aaux
- vv:하다:1.1.5.1 · X=N0-이 Y=N1-을 Z=N2-처럼\|대로 V · THM · 구체물\|추상적대상
- vv:하다:1.1.6.1 · X=N0-이 Y=N1-을 ADV V · THM · 구체물\|추상적대상
- PropBank ha.01 · A1 · 범위 [1, 2] · newswire:446

</details>


### 술어의 명사구 부가어

현재 술어에 붙는 원본 명사구 범위를 확인했다. 명시된 핵심 주어·목적어·선택절과 구별되는 사격 또는 명사구 부가어이다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

양측은 오후 1 시께 정회한 뒤 3 시 30 분부터 5 시까지 추가회의를 갖고 산회했다.

`309003.fid.utf8-s00012` · penn-train-s1890

**갖고 (14) → 분부터 (10)** · obl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [7, 8, 9, 10, 11, 12]
- 현행 구구조 · NP-ADV · 범위 [7, 8, 9, 10, 11, 12]
- 갖다 · 항목·문형 있음 · 후보 문형 6개
- vv:갖다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:갖다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 인용 구성의 외적 관계

이미 사전·원본으로 판정한 인용 내부 관계와 그 외적 논항·명사 수식 범위를 확인했다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

민주당은 "대만 지역의 민주화 과정은 돌이킬 수 없으며 중국 민주화의 문을 여는 것"이라고 덧붙였다.

`320007.fid.utf8-s00034` · penn-train-s3813

**덧붙였다 (17) → 이라고 (16)** · ccomp · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
- 현행 구구조 · NP-COMP · 범위 [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
- 덧붙이다 · 항목·문형 있음 · 후보 문형 3개
- vv:덧붙이다:1.1.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V
- vv:덧붙이다:1.2.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V

</details>


### 관형사와 수량 한정

원본의 관형사·수량 한정 기능을 확인했다. 수량의 근사·총량 수식과 명사 한정을 구별한다.

[det](https://jungyeul.github.io/k-ud-deprel/det.html)

그는 "이 PD가 자신이 목격한 사실을 한 젊은 악어 전문가와 논의했으며 악어 전문가는 그 이유를 찾는 데 관심을 가질 만하다고 동의했다"고 말했다.

`320004.fid.utf8-s00021` · penn-train-s3649

**PD가 (4) → 이 (3)** · det · 기존 `det`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [3]
- 현행 구구조 · DET · 범위 [3]
- 논의하다 · 항목·문형 있음 · 후보 문형 4개
- vv:논의하다:1.1.1.1 · X=N0-이 Z=N2-와 (서로) Y=N1-에대해\|을 V
- vv:논의하다:1.1.2.1 · X+Z=N0-이 (서로) Y=N1-에대해\|을 V

</details>


### 접속과 담화 부사

원본의 명사 접속과 절·담화 연결 부사 범위를 구별한다.

[advmod](https://jungyeul.github.io/k-ud-deprel/advmod.html)

일간 `가제타 슈키프타레', `세쿨리', `알바니아' 및 ATA 통신, 그리고 ATN 등 TV 채널들도 하루동안 제작을 여성 기자들에게 맡겼다.

`309002.fid.utf8-s00018` · penn-train-s1863

**ATN (19) → 그리고 (18)** · advmod · 기존 `cc`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADCP · 범위 [18]
- 현행 구구조 · CCONJ · 범위 [18]
- 맡기다 · 항목·문형 있음 · 후보 문형 1개
- vv:맡기다:1.1.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V

</details>


### 인명·직함과 소속

원본의 고유명사·직함 범위와 명사 수식을 대조했다. 사람 이름·직함 연쇄는 현재 대표 핵을 유지한 flat, 국가·기관 소속은 nmod로 구별한다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

일본측 수석대표에는 이미 다카노 고지로(고야행이랑) 전 사우디아라비아 주재 대사가 임명됐다.

`309004.fid.utf8-s00004` · penn-train-s1898

**대사가 (12) → 사우디아라비아 (10)** · nmod · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [10]
- 현행 구구조 · PROPN · 범위 [10]
- 임명되다 · 항목·문형 있음 · 후보 문형 1개
- vv:임명되다:1.1.1.1 · X=N0-이 Y=N1-에\|로 V

</details>


### 명사 핵의 명사 보충어

원본의 명사 보충어가 실제 명사·의존명사 핵에 붙는다. 술어의 xcomp를 명사 내부에 강제하지 않는다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

스위스 프리부르주의 주도인 프리부르는 지난 86 년 이후 모두 14 번의 영화제를 개최하면서 남반구 출신 감독들의 등용문으로 명성을 쌓아 오고 있다.

`320001.fid.utf8-s00007` · penn-train-s3500

**명성을 (18) → 등용문으로 (17)** · nmod · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [14, 15, 16, 17]
- 현행 구구조 · NP-ADV · 범위 [14, 15, 16, 17]
- 쌓다 · 항목·문형 있음 · 후보 문형 5개
- vv:쌓다:1.1.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V
- vv:쌓다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 선택된 데·줄·바 명사구

원본에서 선택된 명사 보충어를 실제 의존명사 핵과 함께 보존한다. 해당 절을 의존명사의 내부에서 별도로 분석한다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

인도네시아 당국은 지금까지는 농장주들의 허가를 취소할 것이라고 으름장을 놓는 데 그치고 있다.

`310007.fid.utf8-s00032` · penn-train-s2569

**그치고 (11) → 데 (10)** · obl:arg · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [4, 5, 6, 7, 8, 9, 10]
- 현행 구구조 · NP-COMP · 범위 [4, 5, 6, 7, 8, 9, 10]
- 그치다 · 항목·문형 있음 · 후보 문형 7개
- vv:그치다:1.1.1.1 · X=N0-이 V
- vv:그치다:1.2.1.1 · X=N0-이 V
- PropBank keu-chi.01 · A2 · 범위 [4, 5, 6, 7, 8, 9, 10] · newswire:15393

</details>


### 무표지 명사 이차 서술

사전의 서술·결과 자리와 원본 NP-COMP 및 외부 서술 대상을 대조했다. 표면에 격이 없는 명사 서술을 위한 원본 대응이며 격의 문자 일치를 주장하지 않는다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

앞서 지난 4 일 짐바브웨 세관은 수도 하레레 인근의 공항에 도착한 외교행낭에 `고감도의 통신장비'가 들어 있는 것을 문제삼아 압류한 뒤 이날 강제로 개봉했다.

`310001.fid.utf8-s00033` · penn-train-s2234

**삼아 (22) → 문제 (21)** · xcomp · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [21]
- 현행 구구조 · NP-COMP · 범위 [21]
- 삼다 · 항목·문형 있음 · 후보 문형 5개
- vv:삼다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:삼다:2.1.1.1 · X=N0-이 Y=N1-을 Z=N2-로 V
- PropBank sam.01 · A2 · 범위 [21] · newswire:13761

</details>


### 존재 서술의 바 명사구

원본의 실제 의존명사 바와 그 내부 명사화 서술을 보존한다. 존재 서술의 명사 논항이며 독립 통제절로 바꾸지 않는다.

[nsubj](https://jungyeul.github.io/k-ud-deprel/nsubj.html)

중국도 지난달 22 일 외교부 성명을 통해 "G8 혹은 이와 유사한 성격의 회동에 참석할 의향이 없다"는 점을 분명히 한 바 있다.

`302003.fid.utf8-s00037` · penn-train-s130

**있다 (24) → 바 (23)** · nsubj · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]
- 현행 구구조 · NP-COMP · 범위 [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A
- PropBank iss.01 · A2 · 범위 [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23] · newswire:827

</details>


### 접속과 담화 부사

원본의 명사 접속과 절·담화 연결 부사 범위를 구별한다.

[cc](https://jungyeul.github.io/k-ud-deprel/cc.html)

러시아는 현재 NMD 및 TMD 체제 개발에 반대하면서 범세계적인 새로운 안보체제를 수립해야 한다고 주장하고 있다.

`317007.fid.utf8-s00016` · penn-train-s3381

**TMD (5) → 및 (4)** · cc · 기존 `cc`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADCP · 범위 [4]
- 현행 구구조 · CCONJ · 범위 [4]
- 반대하다 · 항목·문형 있음 · 후보 문형 1개
- vv:반대하다:1.1.1.1 · X=N0-이 Y=N1-에\|을 V

</details>


### 존재 서술의 명사 논항

사전 존재·소유 서술의 명사 논항 자리와 원본 NP-COMP를 대조했다. 피서술 명사 논항을 명사 이차 서술로 강제하지 않는다.

[nsubj](https://jungyeul.github.io/k-ud-deprel/nsubj.html)

나는 여러분에게 한국에 투자하기를 자신있게 권하고 싶다.

`307008.fid.utf8-s00028` · penn-train-s1408

**있게 (6) → 자신 (5)** · nsubj · 기존 `nsubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [5]
- 현행 구구조 · NP-COMP · 범위 [5]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A

</details>


### 정도·증감·수량

원본 NP-COMP의 정도·증감·수량 명사이다. 직접 목적어나 이차 서술로 강제하지 않는다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

양사는 좌석난이 심각한 서울-도쿄 노선도 48 만 5 천 800 원에서 51 만 1 천 200 원으로 5.2 퍼센트 인상할 계획이다.

`303007.fid.utf8-s00016` · penn-train-s534

**인상할 (22) → 퍼센트 (21)** · obl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [20, 21]
- 현행 구구조 · NP-COMP · 범위 [20, 21]
- 인상하다 · 항목·문형 있음 · 후보 문형 1개
- vv:인상하다:1.1.1.1 · X=N0-이 Y=N1-을 W=N3-에서 Z=N2-로 V
- PropBank in-sang.01 · C-A1 · 범위 [20, 21] · newswire:3039

</details>


### 명사 병렬

원본의 같은 명사구 안에서 접속 조사와 병렬 명사 성분을 확인했다. 마지막 접속항 핵을 유지한다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

이로써 양키 네츠는 메이저리그와 NBA, NHL을 포괄하는 거대 스포츠 기업으로 성장하게 됐다.

`317004.fid.utf8-s00014` · penn-train-s3257

**NBA (5) → 메이저리그와 (4)** · conj · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [4]
- 현행 구구조 · NP · 범위 [4]
- 포괄하다 · 항목·문형 있음 · 후보 문형 1개
- vv:포괄하다:1.1.1.1 · X=N0-이 Y=N1-을 V

</details>


### 원본 주어

원본의 명시적 주어 범위를 현재 HEAD와 대조했다. 은/는이나 의미역 번호만으로 주어를 정하지 않는다.

[nsubj](https://jungyeul.github.io/k-ud-deprel/nsubj.html)

이에 반해 방글라데시는 56 퍼센트, 인도는 53 퍼센트가 체중미달이다.

`306004.fid.utf8-s00038` · penn-train-s810

**체중미달이다 (10) → 인도는 (7)** · nsubj · 기존 `nsubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-SBJ · 범위 [7]
- 현행 구구조 · NP · 범위 [7]

</details>


### 명사형 내용과 중·뿐

원본 보조 투사의 중·뿐 구성에서 실제 명사형 내용을 의존명사 핵과 구별한다. 명사형 내용을 독립 동사로 만들지 않고 현재 기술적 핵을 유지한다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

국내에서 운영중인 벤처캐피털사는 모두 100 개에 달한 것으로 조사됐다.

`307002.fid.utf8-s00008` · penn-train-s1058

**중인 (3) → 운영 (2)** · nmod · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [1, 2]
- 현행 구구조 · VP · 범위 [1, 2]
- 달하다 · 항목·문형 있음 · 후보 문형 4개
- vv:달하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:달하다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 원본의 복합 술어 내부

원본 CV 또는 하나의 VV 투사 내부가 복합 술어의 결합을 명시한다. 의미상 가까움만으로 compound를 확대하지 않고 원본의 형태통사적 결합과 현재 HEAD를 유지한다.

[compound](https://jungyeul.github.io/k-ud-deprel/compound.html)

학생과 교장은 모두 머리에 생명이 위독할 정도의 상처를 입고 헬리콥터로 병원으로 실려갔다.

`317002.fid.utf8-s00035` · penn-train-s3183

**갔다 (13) → 실려 (12)** · compound · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [12]
- 현행 구구조 · VERB · 범위 [12]
- 가다 · 항목·문형 있음 · 후보 문형 36개
- vv:가다:1.1.1.1 · X=N0-이 Y=N1-로 V
- vv:가다:1.1.2.1 · X=N0-이 Y=N1-에 V

</details>


### 원본 고유명 연쇄

원본의 명칭 영역과 비구조적 고유명 연쇄를 유지한다. 현재 대표 핵 방향을 보존한다.

[flat](https://jungyeul.github.io/k-ud-deprel/flat.html)

`루키' 김선우(23. 보스턴 레드삭스)가 올시즌 메이저리그 진출에 파란불을 밝혔다.

`308004.fid.utf8-s00060` · penn-train-s1665

**레드삭스 (9) → 보스턴 (8)** · flat · 기존 `flat`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [8]
- 현행 구구조 · PROPN · 범위 [8]
- 밝히다 · 항목·문형 있음 · 후보 문형 10개
- vv:밝히다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:밝히다:1.1.2.1 · X=N0-이 Z=N2-로 Y=N1-을 V

</details>


### 원본 사격·명사 수식

원본의 비절 명사구 부가 범위와 현재 술어/명사 핵을 구별했다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

주한미군은 현재 PAC-3보다 성능이 낮은 패트리어트 미사일 1 개 대대를 운용하고 있다.

`320006.fid.utf8-s00033` · penn-train-s3772

**낮은 (5) → PAC-3보다 (3)** · obl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [3]
- 현행 구구조 · NP-ADV · 범위 [3]
- 낮다 · 항목·문형 있음 · 후보 문형 8개
- va:낮다:1.1.1.1 · X=N0-이 A
- va:낮다:1.2.1.1 · X=N0-이 A
- PropBank nac.01 · AM-EXT · 범위 [3] · newswire:23101

</details>


### 기호·등급 표기

원본의 기호·등급·수치 표기 내부 관계이다. 내용 명사의 일반 수식이나 생략 술어를 가정하지 않고 현재 기술적 대표 핵을 유지한다.

[flat](https://jungyeul.github.io/k-ud-deprel/flat.html)

미국인 전체가 지난 99 년 4/4 분기에 보유한 주식의 가치는 13 조 3300 억 달러에 달하는 것으로 나타났다.

`317013.fid.utf8-s00001` · penn-train-s3483

**분기에 (9) → / (7)** · flat · 기존 `punct`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [7]
- 현행 구구조 · SYM · 범위 [7]
- 보유하다 · 항목·문형 있음 · 후보 문형 2개
- vv:보유하다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-에 V
- vv:보유하다:1.1.2.1 · X=N0-이 Y=N1-을 V

</details>


### 존재 서술의 영역

원본에 실현된 다른 주어·화제를 보존하고 데로 표시한 영역·처소를 존재 서술의 선택된 사격으로 기록한다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

첸 부총리는 로빈슨 고등판무관에게 인권을 증진하고 보호하는 데 있어서 행동이 말보다 더 중요하다는 점을 지적했다고 관영 신화통신이 전했다.

`303002.fid.utf8-s00042` · penn-train-s343

**있어서 (9) → 데 (8)** · obl:arg · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [5, 6, 7, 8]
- 현행 구구조 · NP-COMP · 범위 [5, 6, 7, 8]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A
- PropBank iss.01 · A2 · 범위 [5, 6, 7, 8] · newswire:2189

</details>


### 어휘 부사 수식

원본의 비절 부사 수식 범위와 현재 수식 대상을 확인했다.

[advmod](https://jungyeul.github.io/k-ud-deprel/advmod.html)

나스닥 지수는 지난 3 일간의 폭락세로 모두 465 포인트가 빠져 최고치 5,048.62 포인트 대비 9.23 퍼센트의 하락률을 보이고 있다.

`316001.fid.utf8-s00050` · penn-train-s2701

**포인트가 (9) → 모두 (7)** · advmod · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADVP · 범위 [7]
- 현행 구구조 · ADVP · 범위 [7]
- 빠지다 · 항목·문형 있음 · 후보 문형 38개
- vv:빠지다:1.1.1.1 · X=N0-이 Z=N2-에서 Y=N1-로 V
- vv:빠지다:1.1.2.1 · X=N0-이 Y=N1-에 V

</details>


### 원본 주어

원본의 명시적 주어 범위를 현재 HEAD와 대조했다. 은/는이나 의미역 번호만으로 주어를 정하지 않는다.

[csubj](https://jungyeul.github.io/k-ud-deprel/csubj.html)

영국은 4 대의 헬리콥터와 100 대의 모터보트 및 구명 뗏목, 스페인은 5 대의 헬리콥터를 각각 현지에 보낼 것이라고 발표했다.

`303003.fid.utf8-s00044` · penn-train-s389

**보낼 (18) → 영국은 (1)** · csubj · 기존 `nsubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-SBJ · 범위 [1]
- 현행 구구조 · NP-SBJ · 범위 [1]
- 보내다 · 항목·문형 있음 · 후보 문형 9개
- vv:보내다:1.1.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V
- vv:보내다:1.2.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V

</details>


### 격 미실현·분리된 선택 논항

원본의 선택된 명사 보충어와 사전의 가능한 명사 논항 자리를 대조했다. 격 미실현·분리 표지를 유일 문형의 문자 일치로 취급하지 않는다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

PC 통신으로 시작한 유니텔이 본사인 삼성 SDS로부터 분리, 종합 인터넷서비스업체로 새롭게 출발했다.

`303004.fid.utf8-s00020` · penn-train-s413

**분리 (8) → SDS로부터 (7)** · obl:arg · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [5, 6, 7]
- 현행 구구조 · NP-COMP · 범위 [5, 6, 7]
- 분리하다 · 항목·문형 있음 · 후보 문형 4개
- vv:분리하다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-로 V
- vv:분리하다:1.1.2.1 · X=N0-이 Y=N1-을 Z=N2-와 (서로) V

</details>


### 결정·추측·대조 구성

사전에 기술된 결정·추측·대조 구성의 서술 보충부를 원본에서 확인했다. 현재 기능핵 기준을 적용하며 명시적으로 입증되지 않은 주어 통제를 추가하지 않는다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

반면 예정에 없던 돌출 사건이 발생하는가 하면 의전상의 허술함, 보좌진의 의욕과잉등은 옥에 티로 꼽혔다.

`310007.fid.utf8-s00020` · penn-train-s2557

**하면 (7) → 발생하는가 (6)** · ccomp · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [6]
- 현행 구구조 · VP · 범위 [6]
- 하다 · 항목·문형 있음 · 후보 문형 81개
- va:하다:1.1.1.1 · A-기는\|기야 Aaux
- va:하다:1.1.2.1 · A-기도 Aaux

</details>


### 관형사와 수량 한정

원본의 관형사·수량 한정 기능을 확인했다. 수량의 근사·총량 수식과 명사 한정을 구별한다.

[advmod](https://jungyeul.github.io/k-ud-deprel/advmod.html)

영국 정부는 학생들의 학업성적이 바닥권인 중등학교의 교육수준 개선을 위해 연봉 20 만파운드(약 2 억원)의 '슈퍼교장'을 채용할 계획이다.

`303004.fid.utf8-s00047` · penn-train-s440

**억원 (16) → 약 (14)** · advmod · 기존 `amod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [14]
- 현행 구구조 · DET · 범위 [14]
- 채용하다 · 항목·문형 있음 · 후보 문형 2개
- vv:채용하다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:채용하다:1.1.2.1 · X=N0-이 Y=N1-을 Z=N2-로 V

</details>


### 원본 부가절

원본의 부가 범위가 독립 서술을 포함하며 현재 외부 핵에 연결된다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

미국의 전자상거래 및 일반경영 컨설팅 회사인 BCG는 2 일 공개된 보고서에서 아시아 지역의 인터넷 소매는 놀라운 성장잠재력에도 불구하고 지금까지 미국이나 유럽에 비해 낮은 수준이었다고 말했다.

`303005.fid.utf8-s00014` · penn-train-s457

**수준이었다고 (24) → 지금까지 (19)** · advcl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [19]
- 현행 구구조 · NP-ADV · 범위 [19]
- 말하다 · 항목·문형 있음 · 후보 문형 8개
- vv:말하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을\|에대해 V
- vv:말하다:1.1.2.1 · X=N0-이 Z=N2-에게 Y=S1-고 V

</details>


### 병렬 명사·수량 서술

원본의 병렬 S가 수량·명사 서술을 이루고 각 절의 주어·화제와 나열된 값이 대응한다. 빈 계사를 추가하지 않고 현재 명사 서술 핵들 사이의 병렬 관계를 기록한다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

99 년 미국의 온라인 소매는 360 억달러, 유럽은 35 억달러였다.

`303005.fid.utf8-s00016` · penn-train-s459

**억달러였다 (11) → 억달러 (7)** · conj · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [3, 4, 5, 6, 7]
- 현행 구구조 · S · 범위 [3, 4, 5, 6, 7]

</details>


### 관형 서술·어휘 수식

원본의 서술·수식 범위와 실제 명사 핵을 확인했다. 어휘 형용사와 절 수식을 구별한다.

[acl](https://jungyeul.github.io/k-ud-deprel/acl.html)

강간을 전쟁범죄 리스트의 상위로 올려놓은 유고전범재판소의 판사중 반은 여성이며, 포차 사건을 다루는 3 명의 판사중 한 명도 여성이다.

`320005.fid.utf8-s00021` · penn-train-s3706

**판사중 (17) → 다루는 (14)** · acl · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [12, 13, 14, 15, 16]
- 현행 구구조 · NP · 범위 [12, 13, 14, 15, 16]

</details>


### 원본 평면 명사·수량 표현

원본이 S 안에 직접 늘어놓은 명사·수량 표현이다. 원본 문맥의 인구 수식 범위와 현재 명사 핵을 확인했고 빈 술어를 가정하지 않는다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

짐바브웨는 전체 1 천 200 만 인구 가운데 약 8 만명이 백인이며 이들중 농민 4 천명이 전체 농지의 30 퍼센트를 차지하고 있다.

`303009.fid.utf8-s00017` · penn-dev-s17

**인구 (7) → 전체 (2)** · nmod · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [2]
- 현행 구구조 · NOUN · 범위 [2]
- 차지하다 · 항목·문형 있음 · 후보 문형 4개
- vv:차지하다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:차지하다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 원본 평면 명사·수량 표현

원본이 S 안에 직접 늘어놓은 명사·수량 표현이다. 원본 문맥의 인구 수식 범위와 현재 명사 핵을 확인했고 빈 술어를 가정하지 않는다.

[nummod](https://jungyeul.github.io/k-ud-deprel/nummod.html)

짐바브웨는 전체 1 천 200 만 인구 가운데 약 8 만명이 백인이며 이들중 농민 4 천명이 전체 농지의 30 퍼센트를 차지하고 있다.

`303009.fid.utf8-s00017` · penn-dev-s17

**인구 (7) → 1 (3)** · nummod · 기존 `nummod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [3]
- 현행 구구조 · NUM · 범위 [3]
- 차지하다 · 항목·문형 있음 · 후보 문형 4개
- vv:차지하다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:차지하다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 분리된 명사 파생 성분

명칭·괄호·인용 경계 뒤에 노출된 명사 파생 성분이다. 원본 형태 분석을 보존하고 현재 명사 결합의 내부 성분으로 기록한다.

[compound](https://jungyeul.github.io/k-ud-deprel/compound.html)

포항제철도 내년부터 스톡옵션(주식매수청구권)제를 도입한다.

`317008.fid.utf8-s00019` · penn-train-s3426

**스톡옵션 (3) → 제를 (7)** · compound · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [7]
- 현행 구구조 · ADP · 범위 [7]
- 도입하다 · 항목·문형 있음 · 후보 문형 2개
- vv:도입하다:1.1.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V
- vv:도입하다:1.2.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V

</details>


### 분리된 순수 계사

분리된 순수 계사와 굴절 어미가 현재 명사 내용 핵에 붙는다.

[cop](https://jungyeul.github.io/k-ud-deprel/cop.html)

카다피 역시 실질적인 국가 통치자로서의 권력을 행사하고 있지만 직책은 단순히 `혁명지도자'일 뿐이다.

`303010.fid.utf8-s00030` · penn-test-s133

**혁명지도자 (12) → 일 (14)** · cop · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [14]
- 현행 구구조 · VERB · 범위 [14]

</details>


### 분리된 복수·격 표지

분리된 복수 접미사와 격·화제 조사의 결합 토큰이다. 실제 명사류에 붙은 문법 표지 묶음이며 철자 오류 goeswith와 구별한다.

[case](https://jungyeul.github.io/k-ud-deprel/case.html)

경기청은 또 이들 이른바 `경제 관측자'들을 대상으로 2-3 개월 뒤의 경기에 대한 전망을 물은 결과를 나타내는 경기전망지수도 54.6으로, 1 월의 51.1에 비해 크게 올랐다고 밝혔다.

`317004.fid.utf8-s00026` · penn-train-s3269

**관측자 (7) → 들을 (9)** · case · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [9]
- 현행 구구조 · ADP · 범위 [9]
- 묻다 · 항목·문형 있음 · 후보 문형 13개
- vv:묻다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:묻다:1.2.1.1 · X=N0-이 Y=N1-에 V

</details>


### 열거 표현의 포함 범위

사전 비롯하다의 포함 범위와 원본의 열거 명사구를 대조했다. 앞선 대상을 포함하는 범위 서술이 실제 열거 표현에 붙는 현재 간선을 유지한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

러시아 외무부에서 한국을 비롯해 아시아, 태평양 지역을 담당하는 차관이 교체됐다.

`307011.fid.utf8-s00018` · penn-train-s1465

**태평양 (7) → 비롯해 (4)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [3, 4]
- 현행 구구조 · S · 범위 [3, 4]
- 담당하다 · 항목·문형 있음 · 후보 문형 1개
- vv:담당하다:1.1.1.1 · X=N0-이 Y=N1-을 V

</details>


### 분리된 조사·관형 표지

내용 핵이 실제 분리된 조사·관형 표지를 지배한다. 현재 내용어 핵 방향에서 그 기능을 기록한다.

[case](https://jungyeul.github.io/k-ud-deprel/case.html)

또 교통단속방법을 선별적이고 과학적으로 전환하겠다는 방침에 대해 절대다수가 찬성하고 있지만 `실제로 이행되고 있는가'에 대한 긍정적인 답변은 일반시민의 46 퍼센트, 여론주도층의 38 퍼센트에 그쳤다.

`309007.fid.utf8-s00039` · penn-train-s2115

**이행되고 (13) → 에 (16)** · case · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [16]
- 현행 구구조 · ADP · 범위 [16]
- 이행되다 · 항목·문형 있음 · 후보 문형 1개
- vv:이행되다:1.1.1.1 · X=N0-이 V

</details>


### 원본 술어 생략의 잔여 구조

원본의 생략 술어와 현재 승격된 잔여 성분을 확인했다. 병렬 절은 conj, 실제 배경·대조 부가절은 advcl로 보존하고 빈 술어를 출력에 추가하지 않는다. orphan을 일반 부가절에 확대하지 않는다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

단기외채중 국내금융기관이 129 억달러로 14.2 퍼센트 늘어났으며 외국은행지점은 100 억달러, 민간부문은 170 억달러로 각각 44.9 퍼센트, 40.5 퍼센트 증가했다.

`316006.fid.utf8-s00054` · penn-train-s2991

**억달러 (10) → 늘어났으며 (7)** · conj · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [2, 3, 4, 5, 6, 7]
- 현행 구구조 · S · 범위 [2, 3, 4, 5, 6, 7]
- 증가하다 · 항목·문형 있음 · 후보 문형 1개
- vv:증가하다:1.1.1.1 · X=N0-이 V

</details>


### 실제 의존명사 결합

원본의 실제 명사 핵 또는 명사화된 표현 내부의 명사 관계이다. 일괄 fixed 대신 현재 성분 범위에 따른 명사 관계를 보존한다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

이 당국자는 "김 총비서 겸 국방위원장의 중국대사관 방문은 이런 측면에서도 의미를 부여할 수 있을 것"이라고 덧붙였다.

`306007.fid.utf8-s00024` · penn-train-s952

**것 (16) → 수 (14)** · nmod · 기존 `fixed`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [12, 13, 14, 15]
- 현행 구구조 · VP · 범위 [12, 13, 14, 15]
- 덧붙이다 · 항목·문형 있음 · 후보 문형 3개
- vv:덧붙이다:1.1.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V
- vv:덧붙이다:1.2.1.1 · X=N0-이 Z=N2-에 Y=N1-을 V

</details>


### 수량 근사 표현

수량을 어림하는 정도의 접미 성분이다. 현재 수량 명사 핵을 유지해 수량 근사 수식으로 기록한다.

[advmod](https://jungyeul.github.io/k-ud-deprel/advmod.html)

6 일 주한일본대사관에 따르면 최근 통계인 작년 7 월 1 일 현재 일본에 머물고 있는 남한 출신의 '불법체류자' 수는 6 만 3 천 848 명으로 이는 6 개월 전인 1 월에 비해 1 천 2 백여명 가량 늘어났다.

`306002.fid.utf8-s00074` · penn-train-s735

**백여명 (38) → 가량 (39)** · advmod · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [39]
- 현행 구구조 · PART · 범위 [39]
- 늘어나다 · 항목·문형 있음 · 후보 문형 2개
- vv:늘어나다:1.1.1.1 · X=N0-이 V
- vv:늘어나다:1.2.1.1 · X=N0-이 V

</details>


### 인용 구성의 외적 관계

이미 사전·원본으로 판정한 인용 내부 관계와 그 외적 논항·명사 수식 범위를 확인했다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

한나라당 이회창 총재는 이날 대전동구 지구당 정기대회에 참석, "이번 선거가 끝나면 민주당과 자민련은 다시 손잡을 것"이라며 자민련을 `사이비 야당'이라고 비난했다.

`316009.fid.utf8-s00046` · penn-dev-s308

**비난했다 (27) → 이라고 (26)** · xcomp · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [22, 23, 24, 25, 26]
- 현행 구구조 · NP-COMP · 범위 [22, 23, 24, 25, 26]
- 비난하다 · 항목·문형 있음 · 후보 문형 3개
- vv:비난하다:1.1.1.1 · X=N0-이 Y=N1-을\|에대해 V
- vv:비난하다:1.1.2.1 · X=N0-이 Y=N1-을\|에대해 V

</details>


### 원본 술어 생략의 잔여 구조

원본의 생략 술어와 현재 승격된 잔여 성분을 확인했다. 병렬 절은 conj, 실제 배경·대조 부가절은 advcl로 보존하고 빈 술어를 출력에 추가하지 않는다. orphan을 일반 부가절에 확대하지 않는다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

이에 반해 방글라데시는 56 퍼센트, 인도는 53 퍼센트가 체중미달이다.

`306004.fid.utf8-s00038` · penn-train-s810

**퍼센트 (5) → 반해 (2)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [1, 2]
- 현행 구구조 · S · 범위 [1, 2]

</details>


### 후치사적 부사의 명사 보충어

원본 ADVP의 명사 보충어와 후치사적 부사 핵의 범위를 확인했다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

인도 주재 미국 대사관측에 따르면 클린턴 대통령은 오는 20 일의 방글라데시 방문에 하루 앞서 인도에 도착할 예정이다.

`308001.fid.utf8-s00022` · penn-train-s1527

**앞서 (14) → 하루 (13)** · obl:arg · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [13]
- 현행 구구조 · NP-COMP · 범위 [13]
- 도착하다 · 항목·문형 있음 · 후보 문형 4개
- vv:도착하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:도착하다:2.1.1.1 · X=N0-이 Z=S2-러 Y=N1-에 V

</details>


### 명사 술어의 영역 보충어

원본 NP-COMP의 데 명사구가 명사+계사 서술의 대상·영역을 보충한다. 순수 계사와 명사 술어 전체를 구별한다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

세계은행은 마지막으로 국가개입은 정부관리들을 일반적으로 신뢰하지 않는 극빈층의 부담을 제거하는 데 비효율적이었다고 결론내렸다.

`316004.fid.utf8-s00021` · penn-train-s2849

**비효율적이었다고 (12) → 데 (11)** · obl:arg · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [4, 5, 6, 7, 8, 9, 10, 11]
- 현행 구구조 · NP-COMP · 범위 [4, 5, 6, 7, 8, 9, 10, 11]
- 내리다 · 항목·문형 있음 · 후보 문형 28개
- vv:내리다:1.1.1.1 · X=N0-이 V
- vv:내리다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 원본 문맥의 개별 판정

GPS라고 불리는 위성유도체제에서 원본 NP-COMP는 위성유도체제의 이름을 서술한다. 불리다·부르다의 명명 문형과 원본 관계절 주어 공백을 확인했다. 원본 공백은 근거로만 읽고 새 빈 노드나 의미역을 추가하지 않는다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

이 신문은 코소보 공습당시 악천후로 영국 공군기들은 공습을 포기하고 미사일을 모두 장착한 채 기지로 귀환했다면서 당초 영국 공군은 장기적으로 폭격기들을 GPS라고 불리는 위성유도체제를 갖추도록 할 계획이었으나 코소보 사태 이후 1 천기의 재고 미사일부터 우선 전환하기로 결정했다고 전했다.

`306009.fid.utf8-s00035` · penn-dev-s68

**불리는 (22) → GPS라고 (21)** · xcomp · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [21]
- 현행 구구조 · NP-COMP · 범위 [21]
- 불리다 · 항목·문형 있음 · 후보 문형 9개
- vv:불리다:1.1.1.1 · X=N0-이 V
- vv:불리다:1.1.2.1 · X=N0-이 Y=N1-에게 V
- PropBank pu-reu.02 · A2 · 범위 [21] · newswire:6067

</details>


### 원본 문맥의 개별 판정

완결형 북한영화정보 인터넷에서 얻는다는 실제 기사의 제목으로 쓰인다. 원본 NP와 후속 의를 확인했으며 기사 명사를 수식하는 인용 절로 기록한다.

[acl](https://jungyeul.github.io/k-ud-deprel/acl.html)

통일부 북한자료센터는 6 일 연합뉴스가 이날 보도한 `북한영화정보 인터넷에서 얻는다'의 기사 가운데 '부산, 광주, 대구, 전주 등 지방에서도 일반시민들을 대상으로 분기에 1 회 이상 북한영화를 상영한다'는 내용은 지난 98 년까지의 시행했던 것이라며 "올해부터는 지방에서도 수시로 영화를 감상할 수 있게 됐다"고 밝혔다.

`306010.fid.utf8-s00002` · penn-test-s210

**기사 (14) → 얻는다 (11)** · acl · 기존 `nmod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [8, 9, 10, 11, 12, 13]
- 현행 구구조 · NP · 범위 [8, 9, 10, 11, 12, 13]
- 밝히다 · 항목·문형 있음 · 후보 문형 10개
- vv:밝히다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:밝히다:1.1.2.1 · X=N0-이 Z=N2-로 Y=N1-을 V

</details>


### 사전에서 선택한 사격 논항

원본 NP-COMP와 사전의 실제 격 논항 자리가 대응한다. 선택된 사격 논항을 이차 서술로 강제하지 않는다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

도쿄(동경) 조선고급학교는 오는 18 일 열리는 `제 10 회 이겨라배 조-일 고교선수권대회'에 미국 플로리다 주립 스탠턴 대 부속고등학교 축구팀을 초청, 친선시합을 갖는다고 조총련이 6 일 밝혔다.

`306010.fid.utf8-s00024` · penn-test-s232

**초청 (28) → 고교선수권대회 (18)** · obl:arg · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
- 현행 구구조 · NP-COMP · 범위 [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
- 초청하다 · 항목·문형 있음 · 후보 문형 1개
- vv:초청하다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-에\|로 V

</details>


### 괄호 안 부가절

원본 괄호 안의 조건·목적·대조 서술이 실제 외부 술어를 수식한다. 괄호라는 이유만으로 명사 동격을 부착하지 않는다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

그는 또 `전심'을 잡기 위한 정치권 인사들의 잇단 면담요청과 관련, "대한민국 국민이면 누구든지 만날 것"이라며 "여든 야든 언제든지 (찾아오면) 상의 대상은 될 수 있다"고 말했다.

`310010.fid.utf8-s00011` · penn-test-s488

**될 (32) → 찾아오면 (28)** · advcl · 기존 `appos`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · PRN · 범위 [27, 28, 29]
- 현행 구구조 · PRN · 범위 [27, 28, 29]
- 되다 · 항목·문형 있음 · 후보 문형 50개
- va:되다:1.1.1.1 · Y=N1-에게\|이 X=N0-이 A
- va:되다:2.1.1.1 · X=N0-이 A
- PropBank toe.01 · AM-CND · 범위 [27, 28, 29] · newswire:16004

</details>


### 원본 문맥의 개별 판정

2퍼센트 이상 빠지며의 원본 NP-COMP는 증감 정도이다. 빠지다의 다른 어의·문형에 명사 자리가 있다는 이유로 선택 논항으로 바꾸지 않는다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

이는 종전까지 금리인상 우려가 제기될 때마다 구경제 종목을 매도하고 첨단 기술주로 옮겨가던 것과는 정반대 현상으로 다우지수가 3 퍼센트 이상 상승하고 나스닥지수는 2 퍼센트 이상 빠지며 두 지수간에 급등락이 엇갈린 것은 87 년 10 월 20 일 이후 처음이다.

`316001.fid.utf8-s00045` · penn-train-s2696

**상승하고 (20) → 이상 (19)** · obl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [17, 18, 19]
- 현행 구구조 · NP-COMP · 범위 [17, 18, 19]
- 상승하다 · 항목·문형 있음 · 후보 문형 2개
- vv:상승하다:1.1.1.1 · X=N0-이 Y=N1-로 V
- vv:상승하다:1.1.2.1 · X=N0-이 V
- PropBank sang-seung.01 · AM-EXT · 범위 [17, 18, 19] · newswire:16638

</details>


### 원본·의미역이 지지하는 목적어

실제 대격과 원본·기존 의미역의 대상 범위가 현재 술어와 대응한다.

[obj](https://jungyeul.github.io/k-ud-deprel/obj.html)

알리 로드리게스 베네수엘라 에너지부 장관은 이날 OPEC의 원유증산 결정이 내려질 경우 베네수엘라의 하루 원유 생산량을 최소 12 만 5 천 배럴을 늘리기를 희망하고 있다고 말했다.

`316000.fid.utf8-s00011` · penn-test-s543

**늘리기를 (22) → 생산량을 (15)** · obj · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-OBJ · 범위 [12, 13, 14, 15, 16, 17, 18, 19, 20, 21]
- 현행 구구조 · NP-OBJ · 범위 [12, 13, 14, 15, 16, 17, 18, 19, 20, 21]
- 늘리다 · 항목·문형 있음 · 후보 문형 4개
- vv:늘리다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:늘리다:1.2.1.1 · X=N0-이 Y=N1-을 V
- vv:늘리다:1.1.1.1 · X=N0-이 Y=N1-을 V · THM · 구체물(엿가락\|고무줄)\|추상적대상
- vv:늘리다:1.2.1.1 · X=N0-이 Y=N1-을 V · THM · 장소(아파트\|공장\|회사)
- PropBank neul.01 · A1 · 범위 [12, 13, 14, 15] · newswire:16315

</details>


### 원본 문맥의 개별 판정

중국은 재통일 될 것에서 재통일은 되다의 수량·목표 보어가 아니라 피동적 사건 명사이다. 두 사전의 되다 문법과 표준국어대사전 -되다의 명사 뒤 피동 파생 기능을 대조했다. 원본 NP-COMP와 native VV는 보존하고 현재 두 토큰의 약술어 결합만 기록한다.

[compound:lvc](https://jungyeul.github.io/k-ud-deprel/compound-lvc.html)

그는 "중국은 위대하기 때문에 결국에는 재통일 될 것"이라고 말했으나 대만 독립이 구체적으로 어떤 상황을 의미하며, 또 통일협상의 마감시한이 언제인지를 묻는 기자들의 질문에는 "구체적인 부분까지 거론하고 싶지 않다"며 답변을 회피했다.

`308011.fid.utf8-s00006` · penn-train-s1812

**될 (8) → 재통일 (7)** · compound:lvc · 기존 `nsubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [7]
- 현행 구구조 · NP-COMP · 범위 [7]
- 되다 · 항목·문형 있음 · 후보 문형 50개
- va:되다:1.1.1.1 · Y=N1-에게\|이 X=N0-이 A
- va:되다:2.1.1.1 · X=N0-이 A
- PropBank toe.01 · A2 · 범위 [7] · newswire:11091

</details>


### 존재 서술의 장소

원본의 존재 서술과 장소·위치 명사 보충어를 확인했다.

[obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html)

쿠웨이트 의회 대외관계위원회 대변인 압둘모센 자말 의원은 이라크가 사담 후세인 현 대통령의 체제 아래 있건 없건 그 나라와 관계를 어떻게 유지하고 대처해 나가야 하는지를 심포지엄에서 논의하게 될 것이라고 말했다.

`316002.fid.utf8-s00023` · 316002.fid-s23

**없건 (16) → 아래 (14)** · obl:arg · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [9, 10, 11, 12, 13, 14]
- 없다 · 항목·문형 있음 · 후보 문형 18개
- va:없다:1.1.1.1 · X=N0-이 A
- va:없다:1.1.2.1 · Y=N1-에 X=N0-이 A
- PropBank eops.01 · A2 · 범위 [9, 10, 11, 12, 13, 14] · newswire:16769

</details>


### 원본 문맥의 개별 판정

원본 VP의 진행중 서술은 손실보전을 위해의 목적 부가절을 포함한다. 세종사전 진행하다 문형과 위하다를 먼저 조회하고 명사형 서술의 현재 핵 진행을 유지한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

한편 클라크 사령관은 이탈리아와 프랑스가 세르비아의 분쟁지역인 코소보주에 대한 추가 파병을 약속했다면서 코소보에 나토군을 증원토록 요청하는 문제를 검토 중이라고 밝혔다.

`316002.fid.utf8-s00041` · penn-train-s2743

**검토 (18) → 약속했다면서 (12)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [4, 5, 6, 7, 8, 9, 10, 11, 12]
- 현행 구구조 · S · 범위 [4, 5, 6, 7, 8, 9, 10, 11, 12]
- 밝히다 · 항목·문형 있음 · 후보 문형 10개
- vv:밝히다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:밝히다:1.1.2.1 · X=N0-이 Z=N2-로 Y=N1-을 V

</details>


### 분리된 용언 파생 성분

인용 경계 뒤에 노출된 파생 용언 성분과 앞의 술어명사가 원본의 한 서술을 이룬다. 현재 내용 명사 핵을 유지한다.

[compound:lvc](https://jungyeul.github.io/k-ud-deprel/compound-lvc.html)

프리이트 포이클릭 에스토니아 정부 대변인은 FSB가 이 간첩사건에 에스토니아 첩보기관이 "직접 관련"됐다고 비난한 데 대해 "우리는 이 문제에 대해 어떤 논평도 내놓을 것이 없다"고 말했다.

`316004.fid.utf8-s00004` · penn-train-s2832

**관련 (13) → 됐다고 (15)** · compound:lvc · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [15]
- 현행 구구조 · ADP · 범위 [15]
- 관련하다 · 항목·문형 있음 · 후보 문형 2개
- vv:관련하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:관련하다:1.1.2.1 · X=N0-이 Y=N1-와 V

</details>


### 계사가 결합한 병렬 명사

원본의 병렬 명사구와 접속 조사를 확인했다. 마지막 명사 접속항에 포함된 계사와 현재 HEAD를 유지한다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

거래량과 거래대금은 각각 2 억 4 천 446 만주와 4 조 3 천 335 억원이었다.

`316008.fid.utf8-s00042` · penn-train-s3104

**억원이었다 (15) → 만주와 (9)** · conj · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [4, 5, 6, 7, 8, 9]
- 현행 구구조 · NP · 범위 [4, 5, 6, 7, 8, 9]

</details>


### 목적 부가절

원본의 목적 부가 범위와 위해의 내부 동사 분석을 보존한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

서 소장은 특히 "남북한 정부는 과거 일방적인 통일방안을 내놓고 독선적으로 자신들의 제의 관철만을 고집해 왔다"면서 "이제 통일을 논하기에 앞서 먼저 민족의 화해와 화합을 이룩해야 한다"고 강조했다.

`320005.fid.utf8-s00039` · penn-train-s3724

**앞서 (23) → 논하기에 (22)** · advcl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S-COMP · 범위 [21, 22]
- 현행 구구조 · S-COMP · 범위 [21, 22]
- 이룩하다 · 항목·문형 있음 · 후보 문형 2개
- vv:이룩하다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:이룩하다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 단위 비율 표지

단위당 비율을 나타내는 문법 성분이며 현재 단위 명사 핵에 붙는다.

[case](https://jungyeul.github.io/k-ud-deprel/case.html)

의사당 앞에 집결한 트럭운전사들은 현재 갤런(약 3.8)당 2 달러(약 2 천 300 원)를 넘어선 디젤유 가격때문에 앞으로 식품 및 기타 생필품 값이 오르는 등 자신들의 생계를 위협하게 될 것이라고 주장했다.

`317005.fid.utf8-s00032` · penn-train-s3309

**갤런 (6) → 당 (11)** · case · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [11]
- 현행 구구조 · PART · 범위 [11]
- 넘어서다 · 항목·문형 있음 · 후보 문형 4개
- vv:넘어서다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:넘어서다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 추측 서술 보충부

사전의 추측 구성과 원본의 서술 범위를 확인했다. 현재 기능핵 아래의 서술 보충부를 보존한다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

윤양의 아버지 윤영기씨는 16 일 "아는 건 많을지 몰라도 비열하기 짝이 없는 미국인에게 딸이 당한 것을 생각하면 가슴이 찢어질 것 같다"면서도 "그러나 얼굴도 잘 모르는 이웃 주민들의 헌신적인 도움은 정말 감격스럽다"고 말했다.

`317007.fid.utf8-s00007` · penn-train-s3372

**같다 (22) → 찢어질 (20)** · ccomp · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [20]
- 현행 구구조 · VP · 범위 [20]
- 같다 · 항목·문형 있음 · 후보 문형 11개
- va:같다:1.1.1.1 · X=N0-이 Y=N1-와 (서로) A
- va:같다:1.1.2.1 · X+Y=N0-이 (서로) A

</details>


### 인용 구성의 외적 관계

이미 사전·원본으로 판정한 인용 내부 관계와 그 외적 논항·명사 수식 범위를 확인했다.

[acl](https://jungyeul.github.io/k-ud-deprel/acl.html)

실제, 앨런 그린스펀 연준위의장은 이같은 현상에 주목, "과열된 경기가 진정 기미를 보일 때까지 지속적으로 이자율을 올릴 방침"이라는 경고 메시지를 수 차례에 걸쳐 언론을 통해 발표하기도 했다.

`317013.fid.utf8-s00007` · penn-train-s3489

**메시지를 (24) → 이라는 (22)** · acl · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]
- 현행 구구조 · NP · 범위 [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]
- 발표하다 · 항목·문형 있음 · 후보 문형 2개
- vv:발표하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을\|에대해 V
- vv:발표하다:1.1.2.1 · X=N0-이 Z=N2-에게 Y=S1-다고 V

</details>


### 원본 문맥의 개별 판정

원본 NP 안에서 인용한 사자는 주식 매수 주문의 명칭으로 세를 수식한다. 독립적인 주어·목적어를 보충하거나 새 통제절로 만들지 않는다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

이날 주가는 개장초 외국인 투자자들의 `사자'세에 프로그램 매수세까지 들어오면서 강세로 출발해 한때 11 포인트 이상 오르며 지수 870 선에 접근하기도 했다.

`320007.fid.utf8-s00016` · penn-train-s3795

**세에 (9) → 사자 (7)** · nmod · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [7]
- 현행 구구조 · VERB · 범위 [7]
- 들어오다 · 항목·문형 있음 · 후보 문형 11개
- vv:들어오다:1.1.1.1 · X=N0-이 V
- vv:들어오다:1.2.1.1 · X=N0-이 Y=N1-에 V

</details>


### 부가절의 지배 범위

원본 방문에 맞춰 S와 있다의 AM-DIS를 확인했다. 호주에서는 장소 명사 대신 시위가 있었다에 시간·상황 대응절을 연결한다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

뒤마 전 장관은 엘프 그룹의 부정사건과 관련 사기 등 혐의로 기소됐다.

`303001.fid.utf8-s00002` · penn-train-s251

**기소됐다 (11) → 관련 (7)** · advcl · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [4, 5, 6, 7]
- 현행 구구조 · S · 범위 [4, 5, 6, 7]
- 관련하다 · 항목·문형 있음 · 후보 문형 2개
- vv:관련하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:관련하다:1.1.2.1 · X=N0-이 Y=N1-와 V
- 기소되다 · 항목·문형 있음 · 후보 문형 1개
- vv:기소되다:1.1.1.1 · X=N0-이 Y=N1-로 V

</details>


### 원본의 술어 생략

원본 첫 S는 김정일 총비서가와 수신자 명사구만 남고 목적어·VV가 비어 있다. 원본 주어 총비서가를 대표로 승격하고 마지막 수신자 총리를 orphan으로 연결한다. 첫 수신자 명사구 내부 접속 사슬은 유지한다.

[orphan](https://jungyeul.github.io/k-ud-deprel/orphan.html)

경기선행지수는 3 개월 연속, 동행지수는 4 개월 연속 증가세를 나타낸 것이라고 컨퍼런스 보드는 덧붙였다.

`303003.fid.utf8-s00031` · penn-train-s376

**경기선행지수는 (1) → 연속 (4)** · orphan · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [2, 3, 4]
- 현행 구구조 · NP-ADV · 범위 [2, 3, 4]
- 나타내다 · 항목·문형 있음 · 후보 문형 7개
- vv:나타내다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:나타내다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 원본의 술어 생략

첫 생략절의 대표 주어를 마지막 명시 술어 전하는에 연결한다. 뒤 절 주어 홍성남 총리가를 지배소로 삼지 않는다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

경기선행지수는 3 개월 연속, 동행지수는 4 개월 연속 증가세를 나타낸 것이라고 컨퍼런스 보드는 덧붙였다.

`303003.fid.utf8-s00031` · penn-train-s376

**나타낸 (11) → 경기선행지수는 (1)** · conj · 기존 `csubj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-SBJ · 범위 [1]
- 현행 구구조 · NP-SBJ · 범위 [1]
- 나타내다 · 항목·문형 있음 · 후보 문형 7개
- vv:나타내다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:나타내다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 대등·상관접속

원본 NP의 질병치료시스템과 전 사회의 문제는 나아가로 범위를 넓히는 병렬 명사 표현이다. 부사 나아가 대신 마지막 명사·서술 토큰 문제라고에 연결한다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

카다피 역시 실질적인 국가 통치자로서의 권력을 행사하고 있지만 직책은 단순히 `혁명지도자'일 뿐이다.

`303010.fid.utf8-s00030` · penn-test-s133

**뿐이다 (15) → 있지만 (8)** · conj · 기존 `aux`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [1, 2, 3, 4, 5, 6, 7, 8]
- 현행 구구조 · S · 범위 [1, 2, 3, 4, 5, 6, 7, 8]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A

</details>


### 명사형 부가어의 지배 범위

원본 전체 S의 20일과 인하다·마감되다의 AM-TMP를 대조했다. 주식시장 명사 대신 마감됐다에 공통 시간을 연결한다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

쿠웨이트에선 이날 여성의 참정권을 인정하지 않는 현행법 개정을 요구하며 일단의 여성들이 법정에서 투쟁을 벌였다.

`309002.fid.utf8-s00021` · penn-train-s1866

**벌였다 (14) → 쿠웨이트에선 (1)** · obl · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [1]
- 현행 구구조 · NP-ADV · 범위 [1]
- 벌이다 · 항목·문형 있음 · 후보 문형 6개
- vv:벌이다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:벌이다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 실제 명사 술어

원본 하한가가 달하는 등 NP-ADV는 내린 종목이 376개라는 명사 서술을 예시한다. 개는 실제 명사 술어의 핵이므로 HEAD를 유지해 obl을 부착한다. 빈 계사는 추가하지 않는다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

99 년 미국의 온라인 소매는 360 억달러, 유럽은 35 억달러였다.

`303005.fid.utf8-s00016` · penn-train-s459

**억달러였다 (11) → 년 (2)** · obl · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [1, 2]
- 현행 구구조 · NP-ADV · 범위 [1, 2]

</details>


### 관형절과 명사 핵

원본의 기부할 수 있는 정치자금인 관형 서술은 인용된 명사 소프트 머니를 한정한다. 분리된 에 대신 실제 명사 핵 머니에 연결한다.

[acl](https://jungyeul.github.io/k-ud-deprel/acl.html)

밀스는 93 년 경찰 모터사이클에 치여 왼쪽 무릎밑 다리를 잘라내는 아픔을 겪으면서 장애인 돕는 일에 앞장섰는데 작년 장애인들을 위한 자선 공연인 '보이스'를 매카트니가 도와주면서 두사람의 관계가 발전했다.

`316000.fid.utf8-s00033` · penn-test-s564

**보이스 (24) → 공연인 (22)** · acl · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [19, 20, 21, 22]
- 현행 구구조 · S · 범위 [19, 20, 21, 22]
- 돕다 · 항목·문형 있음 · 후보 문형 3개
- vv:돕다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:돕다:1.1.2.1 · X=N0-이 Z=N2-와 서로 Y=N1-을 V

</details>


### 범위 표현

원본의 제1회 회담부터와 제6회 회담까지는은 하나의 시간 범위를 이룬다. 시작점 회담부터를 종점 회담까지는에 연결하고 원본의 관형절 시작된은 보존한다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

양국 수교협상의 북한측 수석대표는 지난 91 년 1 월에 시작된 제 1 회 회담부터 제 6 회 회담까지는 전인철 당시 외무성 부상이, 이후 회담이 결렬된 92 년 11 월 제 8 차 회담까지는 리삼로(이삼로) 대사가 맡았었다.

`309004.fid.utf8-s00003` · penn-train-s1897

**회담까지는 (18) → 회담부터 (14)** · nmod · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
- 현행 구구조 · NP-ADV · 범위 [5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
- 맡다 · 항목·문형 있음 · 후보 문형 3개
- vv:맡다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:맡다:2.1.1.1 · X=N0-이 Npr1-을 V

</details>


### 부가절의 지배 범위

같은 원본 ADVP의 15년 사이에는 실제 시간 명사구이다. 불과를 지배소로 삼지 않고 멸종된에 연결한다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

또 국내의 재래작물품종은 지난 85 년에 비해 불과 15 년 사이에 74 퍼센트 가량이 멸종된 것으로 파악됐다.

`317001.fid.utf8-s00024` · penn-train-s3136

**멸종된 (15) → 사이에 (11)** · obl · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [9, 10, 11]
- 현행 구구조 · NP-ADV · 범위 [9, 10, 11]
- 멸종되다 · 항목·문형 있음 · 후보 문형 1개
- vv:멸종되다:1.1.1.1 · X=N0-이 V

</details>


### 대등·상관접속

혹은은 실제 대안 접속 표지이므로 마지막 접속항의 핵 의해에 cc로 연결한다.

[cc](https://jungyeul.github.io/k-ud-deprel/cc.html)

그는 특히 "정부 기구들이 약해졌든지 아니면 소연방 해체 이후 충분한 힘을 찾지 못했기 때문에 CIS 국가들이 현재 테러의 최대 목표가 되고 있다"면서 CIS가 국제테러와의 전쟁을 위해 공동전선을 구축할 것을 촉구했다.

`310010.fid.utf8-s00036` · penn-test-s513

**못했기 (14) → 아니면 (7)** · cc · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADCP · 범위 [7]
- 현행 구구조 · ADVP · 범위 [7]
- 못하다 · 항목·문형 있음 · 후보 문형 9개
- va:못하다:1.1.1.1 · X=N0-이 Y=N1-에 A
- va:못하다:1.2.1.1 · X=N0-이 Y=N1-에 A

</details>


### 관형절과 명사 핵

원본 WHNP-2를 가진 관계절은 구애작전 명사를 한정한다. 위한의 사전 용법과 목적 구성을 확인해 에 대신 구애작전에 연결한다. 원본 관계절 공백은 증거로만 읽고 새 빈 노드는 만들지 않는다.

[acl:relcl](https://jungyeul.github.io/k-ud-deprel/acl-relcl.html)

매케인 의원이 지난 7 일 `슈퍼 화요일' 예비선거에서 참패한 후 경선을 포기하자 온건 노선의 공화당원과 무소속, 일부 민주당원 등 그를 지지하던 중도파 유권자들이 주요 변수로 떠오름에 따라 부시 지사와 고어 부통령은 이들을 끌어들이기 위한 `구애작전'에 열을 올리고 있다.

`316000.fid.utf8-s00038` · penn-test-s569

**구애작전 (39) → 위한 (37)** · acl:relcl · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [35, 36, 37]
- 현행 구구조 · S · 범위 [35, 36, 37]
- 위하다 · 항목·문형 있음 · 후보 문형 3개
- vv:위하다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:위하다:1.2.1.1 · X=N0-이 Y=N1-을 V
- 올리다 · 항목·문형 있음 · 후보 문형 23개
- vv:올리다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:올리다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 대등·상관접속

새로 확인한 명사 병렬의 쉼표는 뒤 접속항의 핵 문제라고에 연결한다. 기존 앞 접속항 부착을 보존하지 않는다.

[punct](https://jungyeul.github.io/k-ud-deprel/punct.html)

미국 뉴욕증시에서 15 일(현지시간) 첨단 기술주에서 자금이 빠져 `구경제' 종목으로 옮겨가면서 다우존스 산업평균 주가지수는 폭등을 하고 나스닥 지수는 사흘째 폭락세를 지속하며 신-구경제 종목간 폭등락이 엇갈렸다.

`316001.fid.utf8-s00044` · penn-train-s2695

**구경제 (29) → - (28)** · punct · 기존 `punct`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [28]
- 현행 구구조 · PUNCT · 범위 [28]
- 엇갈리다 · 항목·문형 있음 · 후보 문형 8개
- vv:엇갈리다:1.1.1.1 · X=N0-이 Y=N1-와 (서로) V
- vv:엇갈리다:1.1.2.1 · X+Y=N0-이 (서로) V

</details>


### 대등·상관접속

신-구경제가 분류하는 것은 종목간의 명사 범위이다. 구경제 접속항을 종목간에 연결해 폭등락의 직접 복합 성분으로 처리하지 않는다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

미국 뉴욕증시에서 15 일(현지시간) 첨단 기술주에서 자금이 빠져 `구경제' 종목으로 옮겨가면서 다우존스 산업평균 주가지수는 폭등을 하고 나스닥 지수는 사흘째 폭락세를 지속하며 신-구경제 종목간 폭등락이 엇갈렸다.

`316001.fid.utf8-s00044` · penn-train-s2695

**종목간 (30) → 구경제 (29)** · nmod · 기존 `compound`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [29]
- 현행 구구조 · NOUN · 범위 [29]
- 엇갈리다 · 항목·문형 있음 · 후보 문형 8개
- vv:엇갈리다:1.1.1.1 · X=N0-이 Y=N1-와 (서로) V
- vv:엇갈리다:1.1.2.1 · X+Y=N0-이 (서로) V

</details>


### 인명·직함·약칭

휴버트와 나이스는 한 인명의 구성 성분이다. 내부 nmod를 flat으로 구별하며 기존 이름 사슬은 유지한다.

[flat](https://jungyeul.github.io/k-ud-deprel/flat.html)

한국을 비롯해 금융 위기를 겪은 아시아 5 개국은 올해 확고한 경제 회복세를 보이며 내년에도 그 추세가 유지될 것이라고 휴버트 나이스 전 국제통화기금(IMF) 아시아, 태평양국장이 16 일 전망했다.

`316009.fid.utf8-s00001` · penn-dev-s263

**나이스 (20) → 휴버트 (19)** · flat · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [19]
- 현행 구구조 · PROPN · 범위 [19]
- 전망하다 · 항목·문형 있음 · 후보 문형 2개
- vv:전망하다:1.1.1.1 · X=N0-이 Y=N1-을 ADV V
- vv:전망하다:1.1.2.1 · X=N0-이 Y=S1-다고 V

</details>


### 인명·직함·약칭

전은 기관 자체가 아니라 과거의 직함을 한정한다. 태평양국장이에 관형 한정을 연결한다.

[det](https://jungyeul.github.io/k-ud-deprel/det.html)

한국을 비롯해 금융 위기를 겪은 아시아 5 개국은 올해 확고한 경제 회복세를 보이며 내년에도 그 추세가 유지될 것이라고 휴버트 나이스 전 국제통화기금(IMF) 아시아, 태평양국장이 16 일 전망했다.

`316009.fid.utf8-s00001` · penn-dev-s263

**태평양국장이 (28) → 전 (21)** · det · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [21]
- 현행 구구조 · DET · 범위 [21]
- None · 기능형태 또는 원형 미복원 · 후보 문형 0개
- 전망하다 · 항목·문형 있음 · 후보 문형 2개
- vv:전망하다:1.1.1.1 · X=N0-이 Y=N1-을 ADV V
- vv:전망하다:1.1.2.1 · X=N0-이 Y=S1-다고 V

</details>


### 인명·직함·약칭

국제통화기금은 아시아라는 지역 명사를 한정하는 것이 아니라 직함의 소속 기관이다. 최종 직함 핵에 연결한다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

한국을 비롯해 금융 위기를 겪은 아시아 5 개국은 올해 확고한 경제 회복세를 보이며 내년에도 그 추세가 유지될 것이라고 휴버트 나이스 전 국제통화기금(IMF) 아시아, 태평양국장이 16 일 전망했다.

`316009.fid.utf8-s00001` · penn-dev-s263

**태평양국장이 (28) → 국제통화기금 (22)** · nmod · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [22]
- 현행 구구조 · NOUN · 범위 [22]
- 전망하다 · 항목·문형 있음 · 후보 문형 2개
- vv:전망하다:1.1.1.1 · X=N0-이 Y=N1-을 ADV V
- vv:전망하다:1.1.2.1 · X=N0-이 Y=S1-다고 V

</details>


### 인명·직함·약칭

괄호의 IMF는 국제통화기금의 약칭이다. 두 괄호의 기존 핵 IMF는 유지하고 기관 명사에 appos로 연결한다.

[appos](https://jungyeul.github.io/k-ud-deprel/appos.html)

한국을 비롯해 금융 위기를 겪은 아시아 5 개국은 올해 확고한 경제 회복세를 보이며 내년에도 그 추세가 유지될 것이라고 휴버트 나이스 전 국제통화기금(IMF) 아시아, 태평양국장이 16 일 전망했다.

`316009.fid.utf8-s00001` · penn-dev-s263

**국제통화기금 (22) → IMF (24)** · appos · 기존 `appos`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · PRN · 범위 [23, 24, 25]
- 현행 구구조 · PRN · 범위 [23, 24, 25]
- 전망하다 · 항목·문형 있음 · 후보 문형 2개
- vv:전망하다:1.1.1.1 · X=N0-이 Y=N1-을 ADV V
- vv:전망하다:1.1.2.1 · X=N0-이 Y=S1-다고 V

</details>


### 대등·상관접속

원본 ADVP는 스스로와 외부 영향력에 의해를 혹은으로 잇는다. 마지막 접속항의 실제 술어 의해를 착수한에 연결하고 첫 접속항은 그 아래에 둔다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

나이스 전국장은 이들 국가가 위기 타개를 위해 97 년 중반부터 스스로 혹은 외부의 영향력에 의해 착수한 많은 구조개혁 노력이 이제 돌이킬 수 없는 것이 됐다면서 그러나 "(개혁 노력에서) 일시적인 지연이나 후퇴가 있을 수 있다"고 지적했다.

`316009.fid.utf8-s00004` · penn-dev-s266

**착수한 (16) → 의해 (15)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADVP · 범위 [11, 12, 13, 14, 15]
- 현행 구구조 · ADVP · 범위 [11, 12, 13, 14, 15]
- 의하다 · 항목·문형 있음 · 후보 문형 1개
- vv:의하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- 착수하다 · 항목·문형 있음 · 후보 문형 1개
- vv:착수하다:1.1.1.1 · X=N0-이 Y=N1-에\|을 V

</details>


### 실제 명사 술어

원본 최소 S에서 베트남 참전군인 수와 LH 조사 대상 수를 비교한다. 명으로는 대상은 1300명이라는 실제 명사 서술의 핵이다. 현재 HEAD를 유지해 비교절을 advcl로 부착하고 빈 계사를 추가하지 않는다.

[advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html)

그동안 미 의회와 일부 언론들은 베트남전 참전 군인이 340 만명인 데 비해 LH 연구사업의 조사 대상은 1 천 300 명으로 규모가 너무 작으며 연구방법에도 문제가 있어 공군이 아닌 독립적인 단체가 연구를 맡아야 한다고 지적해 왔다.

`316010.fid.utf8-s00020` · penn-test-s591

**명으로 (20) → 비해 (12)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [6, 7, 8, 9, 10, 11, 12]
- 현행 구구조 · S · 범위 [6, 7, 8, 9, 10, 11, 12]
- 비하다 · 항목·문형 있음 · 후보 문형 2개
- vv:비하다:1.1.1.1 · X=N0-이 Y=N1-을 Z=N2-에 V
- vv:비하다:1.2.1.1 · X=N1-에 V
- 작다 · 항목·문형 있음 · 후보 문형 24개
- va:작다:1.1.1.1 · X=N0-이 A
- va:작다:1.1.2.1 · X=N0-이 Y=N1-에게 A

</details>


### 부가절의 지배 범위

불과는 15년 사이의 짧은 기간을 한정하는 부사이다. 시간 명사구의 핵 사이에에 연결한다.

[advmod](https://jungyeul.github.io/k-ud-deprel/advmod.html)

또 국내의 재래작물품종은 지난 85 년에 비해 불과 15 년 사이에 74 퍼센트 가량이 멸종된 것으로 파악됐다.

`317001.fid.utf8-s00024` · penn-train-s3136

**사이에 (11) → 불과 (8)** · advmod · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADVP · 범위 [8]
- 현행 구구조 · ADVP · 범위 [8]
- 멸종되다 · 항목·문형 있음 · 후보 문형 1개
- vv:멸종되다:1.1.1.1 · X=N0-이 V
- PropBank myeol-cong.01 · AM-TMP · 범위 [8, 9, 10, 11] · newswire:19361

</details>


### 원본 보존 생략절

원본 첫 생략절의 목적어 대표를 마지막 인용 구성의 핵 고에 연결한다. 뒤 절 내부 논항 정치체제에를 지배소로 삼지 않는다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

그는 북한의 현 정부를 "구세대와 신세대 지도자들의 조화가 잘된 정부"로, 정치체제에 대해서는 "내용적으로는 1 인 독재체제이나 구조상으로는 집단지도 또는 집체적 지도정치로 볼 수 있다"고 말했다.

`320005.fid.utf8-s00040` · penn-train-s3725

**고 (31) → 정부를 (4)** · conj · 기존 `obj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-OBJ · 범위 [2, 3, 4]
- 현행 구구조 · NP-OBJ · 범위 [2, 3, 4]
- 말하다 · 항목·문형 있음 · 후보 문형 8개
- vv:말하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을\|에대해 V
- vv:말하다:1.1.2.1 · X=N0-이 Z=N2-에게 Y=S1-고 V

</details>


### 인용 내용의 병렬

원본 S-COMP는 꾸몄다면서 S와 뒤 직접 인용 S를 병렬 내용으로 묶는다. 현재 라고는 마지막 인용 구성의 대표 핵이므로 HEAD를 유지하고 conj를 부착한다. 첫 S를 라고 자신의 내용 보충부 ccomp로 처리하지 않는다.

[conj](https://jungyeul.github.io/k-ud-deprel/conj.html)

쿠레쉬 수석 검사는 샤리프 전 총리가 이슬라마마바드에 있는 총리 관저에서 다른 피고인들과 함께 음모를 꾸몄다면서 "피고인들이 모의 당시 현장에 있었음이 입증됐으며 범죄 실행에 전적으로 연루된 상태"라고 말했다.

`320008.fid.utf8-s00048` · penn-train-s3861

**라고 (29) → 꾸몄다면서 (15)** · conj · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
- 현행 구구조 · S · 범위 [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
- 꾸미다 · 항목·문형 있음 · 후보 문형 8개
- vv:꾸미다:1.1.1.1 · X=N0-이 Y=N1-을 ADV V
- vv:꾸미다:1.2.1.1 · X=N0-이 Z=N2-에\|에서 Y=N1-을 V
- 말하다 · 항목·문형 있음 · 후보 문형 8개
- vv:말하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을\|에대해 V
- vv:말하다:1.1.2.1 · X=N0-이 Z=N2-에게 Y=S1-고 V

</details>


### 원본의 술어 생략

그리고는 원본에서 두 S를 잇는 접속 표지이다. 마지막 접속항의 핵 전하는에 연결해 실제 대등관계를 표시한다.

[cc](https://jungyeul.github.io/k-ud-deprel/cc.html)

백 외무상은 김정일 (김정일) 총비서가 장 쩌민 (강택민) 총서기, 리펑 (이붕) 전국인민대표대회 (전인대. 의회격) 상무위원장, 주 총리, 그리고 홍성남 정무원 총리가 주 총리에게 전하는 정중한 안부인사들도 전달했다.

`320008.fid.utf8-s00061` · penn-train-s3874

**전하는 (36) → 그리고 (30)** · cc · 기존 `cc`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · ADCP · 범위 [30]
- 현행 구구조 · ADVP · 범위 [30]
- 전하다 · 항목·문형 있음 · 후보 문형 5개
- vv:전하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:전하다:1.1.2.1 · X=S0-고 Y=N1-에 V
- PropBank ceon-ha.01 · AM-DIS · 범위 [30] · newswire:23560

</details>


### 명사 이차 서술

두 사전의 명사 보충·표지 용법과 원본의 명사 술어 및 서술 대상, 기존 의미역을 대조했다. 표지의 외부 선택과 내부 명사 서술을 구별해 중개 경로로 연결한다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

많은 공화당원들은 아직도 매케인을 조직에서 이탈한 `이단자'로 보고 있기 때문이다.

`302002.fid.utf8-s00029` · penn-train-s82

**로 (10) → 이단자 (8)** · xcomp · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [5, 6, 7, 8, 9, 10]
- 보다 · 항목·문형 있음 · 후보 문형 39개
- vv:보다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:보다:1.2.1.1 · X=N0-이 Y=N1-을 V
- PropBank po.02 · C-A1 · 범위 [5, 6, 7, 8, 9, 10] · newswire:575

</details>


### 명칭·자격 수식

원본의 명칭·설명 명사구와 후행 명사를 대조했다. 괄호 풀이가 사이에 있어도 뒤 표지가 앞 명칭을 중개한다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

선데이 타임스에 따르면, 이들 주인공은 DC 코믹스의 한 부서가 제작한 "권위"(Authority)란 제목의 만화를 통해 내달 독자들에게 첫 선을 보이게 된다.

`308004.fid.utf8-s00050` · penn-train-s1655

**란 (18) → 권위 (13)** · nmod · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP · 범위 [12, 13, 14, 15, 16, 17, 18]

</details>


### 범주명 결과

적극 매수는 투자등급의 새 범주명이다. 원본 NP-ADV와 기존 목적지·결과 범위를 보존해 외부 obl을 유지하고 표지가 범주명 내용을 nmod로 취한다. 수치·비율의 일반 변화량과 구별한다.

[obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

모건스탠리 증권 서울지점은 3 일 모건스탠리 딘위터 증권이 지난 2 일자 '아시아 태평양 투자 보고서'에서 삼성전자와 현대전자의 투자등급을 '실적호전(Outperform)'에서 '적극 매수(Strong buy)'로 높였다고 밝혔다.

`303006.fid.utf8-s00002` · penn-train-s485

**높였다고 (38) → 로 (37)** · obl · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [29, 30, 31, 32, 33, 34, 35, 36, 37]
- 높이다 · 항목·문형 있음 · 후보 문형 3개
- vv:높이다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:높이다:1.2.1.1 · X=N0-이 Y=N1-을 V

</details>


### 범주명 결과

적극 매수는 투자등급의 새 범주명이다. 원본 NP-ADV와 기존 목적지·결과 범위를 보존해 외부 obl을 유지하고 표지가 범주명 내용을 nmod로 취한다. 수치·비율의 일반 변화량과 구별한다.

[nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html)

모건스탠리 증권 서울지점은 3 일 모건스탠리 딘위터 증권이 지난 2 일자 '아시아 태평양 투자 보고서'에서 삼성전자와 현대전자의 투자등급을 '실적호전(Outperform)'에서 '적극 매수(Strong buy)'로 높였다고 밝혔다.

`303006.fid.utf8-s00002` · penn-train-s485

**로 (37) → buy (34)** · nmod · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-ADV · 범위 [29, 30, 31, 32, 33, 34, 35, 36, 37]
- 높이다 · 항목·문형 있음 · 후보 문형 3개
- vv:높이다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:높이다:1.2.1.1 · X=N0-이 Y=N1-을 V
- PropBank noph.01 · A3 · 범위 [29, 30, 31, 32, 33, 34, 35, 36, 37] · newswire:2852

</details>


### 인용 내용

인용 안 이들 대화는과 두 철로와 같은 것이라는 내용의 자체 주어·서술을 원본에서 확인했다. 비유하다 문형과 기존 A2를 대조하되 실현되지 않은 통제 목적어를 새로 만들지 않고 인용 발화 내용 ccomp로 판정한다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

대만 신문들은 "리 원장이 특정 후보 지지를 선언할 경우 적어도 3-7 퍼센트의 유권자 표를 끌어올 수 있을 것"으로 보고 있다.

`306006.fid.utf8-s00005` · penn-train-s880

**으로 (21) → 것 (19)** · ccomp · 기존 `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]
- 보다 · 항목·문형 있음 · 후보 문형 39개
- vv:보다:1.1.1.1 · X=N0-이 Y=N1-을 V
- vv:보다:1.2.1.1 · X=N0-이 Y=N1-을 V
- PropBank po.05 · A1 · 범위 [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21] · newswire:5389

</details>


### 원본 보존 생략절

사용자 확정 원본 보존 문장이다. 원본의 목적어 정부를과 명사 보충어 정부로를 유지한다. 생략절 대표 정부를 아래 로를 orphan으로 두고 로→정부는 xcomp로 연결한다. 구구조·문법 기능·계층을 바꾸거나 빈 술어를 추가하지 않는다.

[orphan](https://jungyeul.github.io/k-ud-deprel/orphan.html)

그는 북한의 현 정부를 "구세대와 신세대 지도자들의 조화가 잘된 정부"로, 정치체제에 대해서는 "내용적으로는 1 인 독재체제이나 구조상으로는 집단지도 또는 집체적 지도정치로 볼 수 있다"고 말했다.

`320005.fid.utf8-s00040` · penn-train-s3725

**정부를 (4) → 로 (13)** · orphan · 기존 `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [5, 6, 7, 8, 9, 10, 11, 12, 13]

</details>


### 원본 보존 생략절

사용자 확정 원본 보존 문장이다. 원본의 목적어 정부를과 명사 보충어 정부로를 유지한다. 생략절 대표 정부를 아래 로를 orphan으로 두고 로→정부는 xcomp로 연결한다. 구구조·문법 기능·계층을 바꾸거나 빈 술어를 추가하지 않는다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

그는 북한의 현 정부를 "구세대와 신세대 지도자들의 조화가 잘된 정부"로, 정치체제에 대해서는 "내용적으로는 1 인 독재체제이나 구조상으로는 집단지도 또는 집체적 지도정치로 볼 수 있다"고 말했다.

`320005.fid.utf8-s00040` · penn-train-s3725

**로 (13) → 정부 (11)** · xcomp · 기존 `conj`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [5, 6, 7, 8, 9, 10, 11, 12, 13]

</details>

## 문맥·구조 검토 필요

| 유형 | 토큰 수 | 제안 표지 |
| --- | ---: | --- |
## 현재 핵 방향에 맞는 표기 원칙 필요

| 유형 | 토큰 수 | 제안 표지 |
| --- | ---: | --- |
## 확정 HEAD와 표지 미결의 구별

아래 HEAD는 모두 확정되어 있습니다. 미확정은 관계표지에 한정합니다.

| 의존소 | 현재 HEAD | 제안 표지 | 상태 |
| --- | --- | --- | --- |
| 북한당국은 (1) | 인식하고 (9) | nsubj | 근거 일치로 부착 가능한 제안 |
| 인식하고 (9) | 있다 (10) | ccomp | 근거 일치로 부착 가능한 제안 |
| 있다 (10) | 고 (12) | ccomp | 근거 일치로 부착 가능한 제안 |
| 고 (12) | 설명했다 (14) | ccomp | 근거 일치로 부착 가능한 제안 |
| 보고서는 (13) | 설명했다 (14) | nsubj | 근거 일치로 부착 가능한 제안 |
| 설명했다 (14) | ROOT (0) | root | 근거 일치로 부착 가능한 제안 |
| . (15) | 설명했다 (14) | punct | 근거 일치로 부착 가능한 제안 |

## 공개 관계표지 66개의 검토 범위

0은 코퍼스 부재가 아니라 이번 판정에서 해당 표지를 확정하지 않았음을 뜻합니다. 검토 유형의 참조는 최종 후보 확정과 구별합니다.

| 표지 | 제안 수 | 검토 유형에서 참조 |
| --- | ---: | --- |
| [acl](https://jungyeul.github.io/k-ud-deprel/acl.html) | 7,206 | 별도 확정 없음 |
| [acl:relcl](https://jungyeul.github.io/k-ud-deprel/acl-relcl.html) | 2,966 | 별도 확정 없음 |
| [advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html) | 4,436 | 별도 확정 없음 |
| [advcl:relcl](https://jungyeul.github.io/k-ud-deprel/advcl-relcl.html) | 0 | 별도 확정 없음 |
| [advmod](https://jungyeul.github.io/k-ud-deprel/advmod.html) | 3,577 | 별도 확정 없음 |
| [advmod:emph](https://jungyeul.github.io/k-ud-deprel/advmod-emph.html) | 0 | 별도 확정 없음 |
| [advmod:lmod](https://jungyeul.github.io/k-ud-deprel/advmod-lmod.html) | 0 | 별도 확정 없음 |
| [amod](https://jungyeul.github.io/k-ud-deprel/amod.html) | 1,004 | 별도 확정 없음 |
| [appos](https://jungyeul.github.io/k-ud-deprel/appos.html) | 239 | 별도 확정 없음 |
| [aux](https://jungyeul.github.io/k-ud-deprel/aux.html) | 0 | 별도 확정 없음 |
| [aux:pass](https://jungyeul.github.io/k-ud-deprel/aux-pass.html) | 0 | 별도 확정 없음 |
| [case](https://jungyeul.github.io/k-ud-deprel/case.html) | 762 | 별도 확정 없음 |
| [cc](https://jungyeul.github.io/k-ud-deprel/cc.html) | 346 | 별도 확정 없음 |
| [cc:preconj](https://jungyeul.github.io/k-ud-deprel/cc-preconj.html) | 0 | 별도 확정 없음 |
| [ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html) | 8,276 | 별도 확정 없음 |
| [clf](https://jungyeul.github.io/k-ud-deprel/clf.html) | 0 | 별도 확정 없음 |
| [compound](https://jungyeul.github.io/k-ud-deprel/compound.html) | 11,488 | 별도 확정 없음 |
| [compound:lvc](https://jungyeul.github.io/k-ud-deprel/compound-lvc.html) | 18 | 별도 확정 없음 |
| [compound:prt](https://jungyeul.github.io/k-ud-deprel/compound-prt.html) | 0 | 별도 확정 없음 |
| [compound:redup](https://jungyeul.github.io/k-ud-deprel/compound-redup.html) | 0 | 별도 확정 없음 |
| [compound:svc](https://jungyeul.github.io/k-ud-deprel/compound-svc.html) | 0 | 별도 확정 없음 |
| [conj](https://jungyeul.github.io/k-ud-deprel/conj.html) | 5,679 | 별도 확정 없음 |
| [cop](https://jungyeul.github.io/k-ud-deprel/cop.html) | 10 | 별도 확정 없음 |
| [csubj](https://jungyeul.github.io/k-ud-deprel/csubj.html) | 70 | 별도 확정 없음 |
| [csubj:outer](https://jungyeul.github.io/k-ud-deprel/csubj-outer.html) | 0 | 별도 확정 없음 |
| [csubj:pass](https://jungyeul.github.io/k-ud-deprel/csubj-pass.html) | 0 | 별도 확정 없음 |
| [dep](https://jungyeul.github.io/k-ud-deprel/dep.html) | 0 | 별도 확정 없음 |
| [det](https://jungyeul.github.io/k-ud-deprel/det.html) | 2,276 | 별도 확정 없음 |
| [det:numgov](https://jungyeul.github.io/k-ud-deprel/det-numgov.html) | 0 | 별도 확정 없음 |
| [det:nummod](https://jungyeul.github.io/k-ud-deprel/det-nummod.html) | 0 | 별도 확정 없음 |
| [det:poss](https://jungyeul.github.io/k-ud-deprel/det-poss.html) | 0 | 별도 확정 없음 |
| [discourse](https://jungyeul.github.io/k-ud-deprel/discourse.html) | 0 | 별도 확정 없음 |
| [dislocated](https://jungyeul.github.io/k-ud-deprel/dislocated.html) | 0 | 별도 확정 없음 |
| [expl](https://jungyeul.github.io/k-ud-deprel/expl.html) | 0 | 별도 확정 없음 |
| [expl:impers](https://jungyeul.github.io/k-ud-deprel/expl-impers.html) | 0 | 별도 확정 없음 |
| [expl:pass](https://jungyeul.github.io/k-ud-deprel/expl-pass.html) | 0 | 별도 확정 없음 |
| [expl:pv](https://jungyeul.github.io/k-ud-deprel/expl-pv.html) | 0 | 별도 확정 없음 |
| [fixed](https://jungyeul.github.io/k-ud-deprel/fixed.html) | 571 | 별도 확정 없음 |
| [flat](https://jungyeul.github.io/k-ud-deprel/flat.html) | 2,339 | 별도 확정 없음 |
| [flat:foreign](https://jungyeul.github.io/k-ud-deprel/flat-foreign.html) | 0 | 별도 확정 없음 |
| [flat:name](https://jungyeul.github.io/k-ud-deprel/flat-name.html) | 0 | 별도 확정 없음 |
| [goeswith](https://jungyeul.github.io/k-ud-deprel/goeswith.html) | 0 | 별도 확정 없음 |
| [iobj](https://jungyeul.github.io/k-ud-deprel/iobj.html) | 153 | 별도 확정 없음 |
| [list](https://jungyeul.github.io/k-ud-deprel/list.html) | 0 | 별도 확정 없음 |
| [mark](https://jungyeul.github.io/k-ud-deprel/mark.html) | 0 | 별도 확정 없음 |
| [nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html) | 15,750 | 별도 확정 없음 |
| [nmod:poss](https://jungyeul.github.io/k-ud-deprel/nmod-poss.html) | 0 | 별도 확정 없음 |
| [nmod:tmod](https://jungyeul.github.io/k-ud-deprel/nmod-tmod.html) | 0 | 별도 확정 없음 |
| [nsubj](https://jungyeul.github.io/k-ud-deprel/nsubj.html) | 11,642 | 별도 확정 없음 |
| [nsubj:outer](https://jungyeul.github.io/k-ud-deprel/nsubj-outer.html) | 0 | 별도 확정 없음 |
| [nsubj:pass](https://jungyeul.github.io/k-ud-deprel/nsubj-pass.html) | 0 | 별도 확정 없음 |
| [nummod](https://jungyeul.github.io/k-ud-deprel/nummod.html) | 7,460 | 별도 확정 없음 |
| [nummod:gov](https://jungyeul.github.io/k-ud-deprel/nummod-gov.html) | 0 | 별도 확정 없음 |
| [obj](https://jungyeul.github.io/k-ud-deprel/obj.html) | 9,331 | 별도 확정 없음 |
| [obl](https://jungyeul.github.io/k-ud-deprel/obl.html) | 15,953 | 별도 확정 없음 |
| [obl:agent](https://jungyeul.github.io/k-ud-deprel/obl-agent.html) | 4 | 별도 확정 없음 |
| [obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html) | 463 | 별도 확정 없음 |
| [obl:lmod](https://jungyeul.github.io/k-ud-deprel/obl-lmod.html) | 0 | 별도 확정 없음 |
| [obl:tmod](https://jungyeul.github.io/k-ud-deprel/obl-tmod.html) | 0 | 별도 확정 없음 |
| [orphan](https://jungyeul.github.io/k-ud-deprel/orphan.html) | 22 | 별도 확정 없음 |
| [parataxis](https://jungyeul.github.io/k-ud-deprel/parataxis.html) | 0 | 별도 확정 없음 |
| [punct](https://jungyeul.github.io/k-ud-deprel/punct.html) | 13,785 | 별도 확정 없음 |
| [reparandum](https://jungyeul.github.io/k-ud-deprel/reparandum.html) | 0 | 별도 확정 없음 |
| [root](https://jungyeul.github.io/k-ud-deprel/root.html) | 5,010 | 별도 확정 없음 |
| [vocative](https://jungyeul.github.io/k-ud-deprel/vocative.html) | 1 | 별도 확정 없음 |
| [xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html) | 1,204 | 별도 확정 없음 |

## 출력과 검증

기존 11열 값을 그대로 보존하고 12열 DEPREL_PROPOSED를 덧붙였습니다. columns 헤더에도 새 열 이름을 명시합니다. 근거 일치 토큰에는 제안 표지를, 검토 토큰에는 _를 씁니다. 원래 8열 DEPREL과 9열 DEPS도 보존합니다. 따라서 원본과 새 제안을 언제든 대조할 수 있습니다.

파일별 제안 자료, 토큰별 판정, 전체 검토 목록, 사전 용례 연결은 별도 출력 디렉터리에 보관합니다. 사전 사본의 dependency_deprel_examples 표에 출처·split·문장 ID·논항 범위와 후보 문형을 연결했으며 원래 사전 항목과 기존 용례는 보존했습니다.

모든 토큰을 다시 읽어 원래 10열·토큰·분할 보존, 허가된 HEAD 수정 범위, 두 자료층과 판정 원장·사전 예문 및 검토 목록의 대응을 검사했습니다. 이전 HEAD 유지 검사는 해당 시점의 기록입니다. 이러한 검증은 보존·내적 대응 검사이며 언어학적 정답률을 대신하지 않습니다.

[웹 문서](https://jungyeul.github.io/LDC2023T05-revised/deprel-assessment.html) · [집계](reports/deprel-assessment.json) · [예문 근거](reports/deprel-assessment-examples.json) · [검증](reports/deprel-assessment-validation.json) · [자료와 재현](https://github.com/jungyeul/LDC2023T05-revised/blob/main/INPUTS.md)
