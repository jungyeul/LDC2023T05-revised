# 펜 한국어 관계표지 부착 가능성과 검토 대상

현재 확정한 HEAD를 우선하고, 공개 한국어 UD 지침의 관계표지를 사전·수정 PropBank·원본 및 통합 구구조와 대조한 결과입니다.

대상은 펜 한국어 112파일·5,010문장·132,041토큰입니다. 통합 Penn에 대응하는 4,990문장과 추가 보존 20문장을 포함하며 원래 파일명·분할·토큰 순서를 유지합니다. 다른 트리뱅크의 관계표지는 이번 작업에 포함하지 않습니다.

현재 HEAD가 공개 지침과 다르면 이미 확정한 핵 방향·구문 범위를 우선합니다. 공개 한국어 UD 지침 사이트는 변경하지 않았습니다. 여기서 지침의 기본 정의와 연구별 수록 예문을 구별합니다.

근거 일치는 정해진 판정 조건에서 하나의 표지를 제안할 수 있다는 뜻입니다. 독립 수작업 정답률이나 완성된 gold 주석을 뜻하지 않습니다. 원래 표지를 그대로 복사하지 않고 구조·형태·사전·기존 의미역의 적용 범위를 확인했습니다.

[공개 관계표지 정의](https://jungyeul.github.io/k-ud-deprel/) · [현재 HEAD와 지침의 차이](https://jungyeul.github.io/LDC2023T05-revised/guideline-comparison.html)

## 전체 분류

| 상태 | 토큰 수 | 비율 |
| --- | ---: | ---: |
| 근거 일치로 부착 가능한 제안 | 108,276 | 82.00% |
| 문맥·구조 검토 필요 | 17,604 | 13.33% |
| 현재 핵 방향에 맞는 표기 원칙 필요 | 6,161 | 4.67% |

근거 일치 제안 중 88,164개는 기존 표지를 유지하고, 20,112개는 다른 표지를 제안합니다. 모든 토큰은 위 세 상태 중 하나에만 속합니다. 문장 전체의 모든 토큰이 근거 일치인 경우는 195문장입니다.

## 판정 기준

사전에서 술어 원형·가능한 항목·문형·논항을 먼저 조회합니다. 어의 후보가 여러 개여도 구문 기능이 같으면 기본 관계표지를 제안할 수 있습니다. 어의의 유일한 확정과 관계표지의 부착 가능성을 구별합니다.

현행 NP-SBJ와 S-SBJ를 구별하여 nsubj와 csubj를 제안합니다. 명사화된 어절의 NOUN 표시만으로 주어절을 명사구 주어로 바꾸지 않습니다. 은/는이나 PropBank A0만으로 주어를 정하지 않습니다.

NP-OBJ는 명사구 목적어로, S-OBJ·S-COMP는 절의 내부 구조와 통제 조건을 따져 판정합니다. 독립 서술이나 자체 주어가 확인되는 선택된 절에는 ccomp를 제안하고, 내포 주어의 필수 통제가 불명확하면 ccomp/xcomp 검토 대상으로 남깁니다.

명사구의 선택된 사격 논항과 부가어에는 기본 obl을 사용할 수 있습니다. 수신자는 격조사만으로 iobj로 정하지 않습니다. 수여·소통 문형과 원본의 수신자 및 별도 대상·내용 논항을 대조하여 iobj를 제안합니다. 사전 미기재 문형 확장이나 기존 역할명의 파생 술어 불일치는 개별 판정에 명시합니다. 의미역 번호를 직접 변환하지 않습니다.

원본·현행 구조가 일치하는 일반명사 결합과 고유명사·동격·격 명사구를 구별합니다. 이름이라는 사실만으로 flat, 나란히 놓였다는 이유만으로 compound를 확정하지 않습니다. 기본 표지를 제안한 경우에도 모든 세부 하위 표지가 확정되었다는 뜻은 아닙니다.

현재 HEAD는 보조용언·인용 기능핵을 대표로 삼습니다. 기능핵이 본용언·인용 내용을 지배하는 내부 간선에 aux·mark를 방향만 뒤집어 붙이지 않습니다. 이들 간선은 기존 정의로 확정할 표지가 없어 별도 원칙 결정으로 분리합니다. 외부 기능이 명확한 인용절의 표지 어절에는 그 절을 대표하는 ccomp를 제안할 수 있습니다.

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
| 문장부호 | 13,785 | punct |
| 명사구 주어 | 11,599 | nsubj |
| 절 주어 | 69 | csubj |
| 명사구 목적어 | 9,293 | obj |
| 사격 명사구·명사구 부가어 | 15,770 | obl |
| 수신자 | 21 | iobj |
| 독립 서술의 선택된 보문 | 3,166 | ccomp |
| 명사 수식절 | 5,998 | acl |
| 원본·의미역으로 확인한 관계절 | 2,965 | acl:relcl |
| 형용사 수식 | 1,001 | amod |
| 비절 부사 수식 | 3,554 | advmod |
| 부가절 | 3,502 | advcl |
| 명사류의 관형 수식 | 5,272 | nmod |
| 구를 이루는 명사 수식 | 157 | nmod |
| 명사의 수량 수식 | 7,248 | nummod |
| 명사 한정 | 2,264 | det |
| 대등 접속어 | 334 | cc |
| 대등접속 성분 | 5,366 | conj |
| 일반명사 결합 | 11,138 | compound |
| 분리된 격·화제 표지 | 377 | case |
| 호격 | 1 | vocative |
| 괄호 약어의 동격 | 170 | appos |
| 수신자 재판정 | 132 | iobj |
| 선택된 사격 논항 재판정 | 73 | obl:arg |
| 피동 행위자 재판정 | 4 | obl:agent |
| 복합 술어 범위의 사격 성분 | 3 | obl |
| 생략 잔여 성분 재판정 | 3 | orphan |
| 병렬 수신자 대응 간선 | 1 | conj |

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

부산거가대교는 대우와 외국기업이 참여하는 컨소시엄이 사업계획서를 제출했다.

`306005.fid.utf8-s00036` · penn-train-s863

**컨소시엄이 (5) → 참여하는 (4)** · acl:relcl · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [2, 3, 4]
- 현행 구구조 · S · 범위 [2, 3, 4]

</details>


### 형용사 수식

현행 ADJP가 명사류를 수식하고 자체 주어절을 이루지 않는다.

[amod](https://jungyeul.github.io/k-ud-deprel/amod.html)

이같은 지침을 위반할 경우 엄중한 행정벌이 부과된다.

`307009.fid.utf8-s00043` · penn-dev-s114

**행정벌이 (6) → 엄중한 (5)** · amod · 기존 `acl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [5]
- 현행 구구조 · ADJP · 범위 [5]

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

이미 프랑스 기업들 상당수가 한국에 진출해 성공하고 있다.

`307008.fid.utf8-s00029` · penn-train-s1409

**성공하고 (7) → 진출해 (6)** · advcl · 기존 `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [2, 3, 4, 5, 6]
- 현행 구구조 · S · 범위 [2, 3, 4, 5, 6]
- 성공하다 · 항목·문형 있음 · 후보 문형 2개
- vv:성공하다:1.1.1.1 · X=N0-이 Y=N1-에 V
- vv:성공하다:1.1.2.1 · X=N0-이 Y=N1-을 V
- PropBank seong-kong.01 · AM-DIS · 범위 [2, 3, 4, 5, 6] · newswire:8538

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

## 문맥·구조 검토 필요

| 유형 | 토큰 수 | 제안 표지 |
| --- | ---: | --- |
| 보문과 필수 통제 | 910 | 미확정 |
| 명사 서술 보충어 | 484 | 미확정 |
| 명사 결합·이름·동격 | 11,513 | 미확정 |
| 의존명사·고정 표현 | 588 | 미확정 |
| 경동사와 술어명사 | 49 | 미확정 |
| 분리 기능어 | 442 | 미확정 |
| 생략·단편·삽입 | 368 | 미확정 |
| 범위·기능 재검토 | 3,250 | 미확정 |

### 보문과 필수 통제

보충부는 확인되지만 내포 주어의 필수 통제 여부가 확정되지 않아 ccomp와 xcomp를 구별해야 한다.

[ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html) · [xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html)

나는 여러분에게 한국에 투자하기를 자신있게 권하고 싶다.

`307008.fid.utf8-s00028` · penn-train-s1408

**권하고 (7) → 투자하기를 (4)** · 미확정 · 기존 `obj`

검토 후보: `ccomp`, `xcomp`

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


### 명사 서술 보충어

선택된 명사 보충어의 사격 논항과 이차 서술을 구별해야 한다. NP-COMP만으로 xcomp를 확정하지 않는다.

[xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html) · [obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

나는 여러분에게 한국에 투자하기를 자신있게 권하고 싶다.

`307008.fid.utf8-s00028` · penn-train-s1408

**있게 (6) → 자신 (5)** · 미확정 · 기존 `nsubj`

검토 후보: `xcomp`, `obl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · NP-COMP · 범위 [5]
- 현행 구구조 · NP-COMP · 범위 [5]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A

</details>


### 명사 결합·이름·동격

명사구 내부 연결은 확인되지만 compound·nmod·flat·appos의 어휘적·동일지시 조건을 구별해야 한다.

[compound](https://jungyeul.github.io/k-ud-deprel/compound.html) · [nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html) · [flat](https://jungyeul.github.io/k-ud-deprel/flat.html) · [appos](https://jungyeul.github.io/k-ud-deprel/appos.html)

슈워츠 박사는 그 뒤 해고당했다.

`307010.fid.utf8-s00024` · penn-test-s342

**박사는 (2) → 슈워츠 (1)** · 미확정 · 기존 `compound`

검토 후보: `compound`, `nmod`, `flat`, `appos`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [1]
- 현행 구구조 · PROPN · 범위 [1]

</details>


### 의존명사·고정 표현

수·것·뿐 등의 실제 명사 핵과 문법화된 기능 표현을 구별해야 한다. 표면 연쇄나 기존 fixed만으로 확정하지 않는다.

[fixed](https://jungyeul.github.io/k-ud-deprel/fixed.html) · [nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html) · [compound](https://jungyeul.github.io/k-ud-deprel/compound.html)

북한영화를 지방에서도 수시로 감상할 수 있게 됐다.

`306010.fid.utf8-s00001` · penn-test-s209

**있게 (6) → 수 (5)** · 미확정 · 기존 `fixed`

검토 후보: `fixed`, `compound`, `nmod`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [5]
- 현행 구구조 · NOUN · 범위 [5]
- 있다 · 항목·문형 있음 · 후보 문형 27개
- va:있다:1.1.1.1 · X=N0-이 A
- va:있다:1.2.1.1 · X=N0-이 A

</details>


### 경동사와 술어명사

원본의 경동사 표시가 있다. 일반 목적어·사격 논항과 compound:lvc의 비지시적 술어명사 관계를 사전 문형·문맥으로 구별해야 한다.

[compound:lvc](https://jungyeul.github.io/k-ud-deprel/compound-lvc.html) · [obj](https://jungyeul.github.io/k-ud-deprel/obj.html) · [obl](https://jungyeul.github.io/k-ud-deprel/obl.html)

A 구간의 경우 5 천만달러 이하로는 공사를 하기가 어렵다.

`306000.fid.utf8-s00040` · penn-test-s200

**하기가 (8) → 공사를 (7)** · 미확정 · 기존 `obj`

검토 후보: `compound:lvc`, `obj`, `obl`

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


### 분리 기능어

분리된 조사·어미·계사의 기능과 범위를 확인해야 한다. 경계 뒤 기능어라는 이유만으로 goeswith를 사용하지 않는다.

[case](https://jungyeul.github.io/k-ud-deprel/case.html) · [cop](https://jungyeul.github.io/k-ud-deprel/cop.html) · [mark](https://jungyeul.github.io/k-ud-deprel/mark.html) · [goeswith](https://jungyeul.github.io/k-ud-deprel/goeswith.html)

포항제철도 내년부터 스톡옵션(주식매수청구권)제를 도입한다.

`317008.fid.utf8-s00019` · penn-train-s3426

**스톡옵션 (3) → 제를 (7)** · 미확정 · 기존 `goeswith`

검토 후보: `case`, `mark`, `cop`, `goeswith`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [7]
- 현행 구구조 · ADP · 범위 [7]

</details>


### 생략·단편·삽입

원본의 생략·잔여 성분·삽입 범위에 따라 orphan·parataxis·일반 관계를 구별해야 한다.

[orphan](https://jungyeul.github.io/k-ud-deprel/orphan.html) · [parataxis](https://jungyeul.github.io/k-ud-deprel/parataxis.html) · [appos](https://jungyeul.github.io/k-ud-deprel/appos.html)

하나로통신의 나스닥상장은 기명식보통주식을 원주로 하는 미국주식예탁증서(ADR) 방식으로 이뤄진다.

`309005.fid.utf8-s00043` · penn-train-s2000

**방식으로 (10) → ADR (8)** · 미확정 · 기존 `appos`

검토 후보: `orphan`, `parataxis`, `appos`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · PRN · 범위 [7, 8, 9]
- 현행 구구조 · PRN · 범위 [7, 8, 9]

</details>


### 범위·기능 재검토

현재 HEAD를 유지하면서 원본·현행 구성 범위와 어휘 기능을 추가 대조해야 한다.

[dep](https://jungyeul.github.io/k-ud-deprel/dep.html)

그렇지만 특사파견에 대해서는 여전히 함구했다.

`309009.fid.utf8-s00026` · penn-dev-s174

**함구했다 (5) → 대해서는 (3)** · 미확정 · 기존 `advcl`

검토 후보: `advcl`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · S · 범위 [2, 3]
- 현행 구구조 · S · 범위 [2, 3]
- 함구하다 · 항목·문형 있음 · 후보 문형 1개
- vv:함구하다:1.1.1.1 · X=N0-이 Y=N1-에대해 V
- PropBank ham-ku.01 · A1 · 범위 [2, 3] · newswire:13231

</details>

## 현재 핵 방향에 맞는 표기 원칙 필요

| 유형 | 토큰 수 | 제안 표지 |
| --- | ---: | --- |
| 보조용언 기능핵 내부 | 4,058 | 미확정 |
| 인용 기능핵 내부 | 1,374 | 미확정 |
| 무핵 표현의 대표 선정 | 729 | 미확정 |

### 보조용언 기능핵 내부

기능핵이 본용언을 지배한다. aux의 기능어 의존소 정의를 뒤집어 붙일 수 없으며 xcomp도 필수 주어 통제의 근거 없이 확정하지 않는다.

[aux](https://jungyeul.github.io/k-ud-deprel/aux.html) · [xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html) · [ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

IMF 총재는 전통적으로 유럽인사가 맡아왔다.

`303002.fid.utf8-s00031` · penn-train-s332

**왔다 (6) → 맡아 (5)** · 미확정 · 기존 `root`

기존 정의에서 자동 선택할 후보를 확정하지 않았습니다. 현재 HEAD는 유지합니다.

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · VP · 범위 [5]
- 현행 구구조 · VP · 범위 [5]
- 오다 · 항목·문형 있음 · 후보 문형 21개
- vv:오다:1.1.1.1 · X=N0-이 V
- vv:오다:1.2.1.1 · X=N0-이 V

</details>


### 인용 기능핵 내부

표지가 내부 핵을 지배한다. mark를 내용 술어에 그대로 붙이는 것은 공개 정의와 맞지 않아 내부 간선의 표기 원칙이 필요하다.

[mark](https://jungyeul.github.io/k-ud-deprel/mark.html) · [ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html)

뉴욕에 최근 "향기 향수 박물관"이란 새로운 박물관이 개관했다.

`307005.fid.utf8-s00016` · penn-train-s1225

**이란 (8) → 박물관 (6)** · 미확정 · 기존 `acl`

기존 정의에서 자동 선택할 후보를 확정하지 않았습니다. 현재 HEAD는 유지합니다.

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [6]
- 현행 구구조 · NOUN · 범위 [6]
- None · 기능형태 또는 원형 미복원 · 후보 문형 0개

</details>


### 무핵 표현의 대표 선정

원본 flat의 첫 요소 핵 조건이 현재 HEAD와 맞지 않는다. 현재 HEAD는 유지하고 이 구성의 표기 원칙을 정한다.

[flat](https://jungyeul.github.io/k-ud-deprel/flat.html)

이 신문은 작년에 이어 연속 두번째 조지 포크상을 받았다.

`317007.fid.utf8-s00040` · penn-train-s3404

**포크상을 (8) → 조지 (7)** · 미확정 · 기존 `flat`

검토 후보: `compound`, `nmod`, `appos`

<details>
<summary>구구조·사전·기존 의미역 근거</summary>

- Penn 원본 · 어절 · 범위 [7]
- 현행 구구조 · PROPN · 범위 [7]

</details>

## 확정 HEAD와 표지 미결의 구별

아래 HEAD는 모두 확정되어 있습니다. 미확정은 관계표지에 한정합니다.

| 의존소 | 현재 HEAD | 제안 표지 | 상태 |
| --- | --- | --- | --- |
| 북한당국은 (1) | 인식하고 (9) | nsubj | 근거 일치로 부착 가능한 제안 |
| 인식하고 (9) | 있다 (10) | _ | 현재 핵 방향에 맞는 표기 원칙 필요 |
| 있다 (10) | 고 (12) | _ | 현재 핵 방향에 맞는 표기 원칙 필요 |
| 고 (12) | 설명했다 (14) | ccomp | 근거 일치로 부착 가능한 제안 |
| 보고서는 (13) | 설명했다 (14) | nsubj | 근거 일치로 부착 가능한 제안 |
| 설명했다 (14) | ROOT (0) | root | 근거 일치로 부착 가능한 제안 |
| . (15) | 설명했다 (14) | punct | 근거 일치로 부착 가능한 제안 |

## 공개 관계표지 66개의 검토 범위

0은 코퍼스 부재가 아니라 이번 판정에서 해당 표지를 확정하지 않았음을 뜻합니다. 검토 유형의 참조는 최종 후보 확정과 구별합니다.

| 표지 | 제안 수 | 검토 유형에서 참조 |
| --- | ---: | --- |
| [acl](https://jungyeul.github.io/k-ud-deprel/acl.html) | 5,998 | 별도 확정 없음 |
| [acl:relcl](https://jungyeul.github.io/k-ud-deprel/acl-relcl.html) | 2,965 | 별도 확정 없음 |
| [advcl](https://jungyeul.github.io/k-ud-deprel/advcl.html) | 3,502 | 별도 확정 없음 |
| [advcl:relcl](https://jungyeul.github.io/k-ud-deprel/advcl-relcl.html) | 0 | 별도 확정 없음 |
| [advmod](https://jungyeul.github.io/k-ud-deprel/advmod.html) | 3,554 | 별도 확정 없음 |
| [advmod:emph](https://jungyeul.github.io/k-ud-deprel/advmod-emph.html) | 0 | 별도 확정 없음 |
| [advmod:lmod](https://jungyeul.github.io/k-ud-deprel/advmod-lmod.html) | 0 | 별도 확정 없음 |
| [amod](https://jungyeul.github.io/k-ud-deprel/amod.html) | 1,001 | 별도 확정 없음 |
| [appos](https://jungyeul.github.io/k-ud-deprel/appos.html) | 170 | 예 |
| [aux](https://jungyeul.github.io/k-ud-deprel/aux.html) | 0 | 예 |
| [aux:pass](https://jungyeul.github.io/k-ud-deprel/aux-pass.html) | 0 | 별도 확정 없음 |
| [case](https://jungyeul.github.io/k-ud-deprel/case.html) | 377 | 예 |
| [cc](https://jungyeul.github.io/k-ud-deprel/cc.html) | 334 | 별도 확정 없음 |
| [cc:preconj](https://jungyeul.github.io/k-ud-deprel/cc-preconj.html) | 0 | 별도 확정 없음 |
| [ccomp](https://jungyeul.github.io/k-ud-deprel/ccomp.html) | 3,166 | 예 |
| [clf](https://jungyeul.github.io/k-ud-deprel/clf.html) | 0 | 별도 확정 없음 |
| [compound](https://jungyeul.github.io/k-ud-deprel/compound.html) | 11,138 | 예 |
| [compound:lvc](https://jungyeul.github.io/k-ud-deprel/compound-lvc.html) | 0 | 예 |
| [compound:prt](https://jungyeul.github.io/k-ud-deprel/compound-prt.html) | 0 | 별도 확정 없음 |
| [compound:redup](https://jungyeul.github.io/k-ud-deprel/compound-redup.html) | 0 | 별도 확정 없음 |
| [compound:svc](https://jungyeul.github.io/k-ud-deprel/compound-svc.html) | 0 | 별도 확정 없음 |
| [conj](https://jungyeul.github.io/k-ud-deprel/conj.html) | 5,367 | 별도 확정 없음 |
| [cop](https://jungyeul.github.io/k-ud-deprel/cop.html) | 0 | 예 |
| [csubj](https://jungyeul.github.io/k-ud-deprel/csubj.html) | 69 | 별도 확정 없음 |
| [csubj:outer](https://jungyeul.github.io/k-ud-deprel/csubj-outer.html) | 0 | 별도 확정 없음 |
| [csubj:pass](https://jungyeul.github.io/k-ud-deprel/csubj-pass.html) | 0 | 별도 확정 없음 |
| [dep](https://jungyeul.github.io/k-ud-deprel/dep.html) | 0 | 예 |
| [det](https://jungyeul.github.io/k-ud-deprel/det.html) | 2,264 | 별도 확정 없음 |
| [det:numgov](https://jungyeul.github.io/k-ud-deprel/det-numgov.html) | 0 | 별도 확정 없음 |
| [det:nummod](https://jungyeul.github.io/k-ud-deprel/det-nummod.html) | 0 | 별도 확정 없음 |
| [det:poss](https://jungyeul.github.io/k-ud-deprel/det-poss.html) | 0 | 별도 확정 없음 |
| [discourse](https://jungyeul.github.io/k-ud-deprel/discourse.html) | 0 | 별도 확정 없음 |
| [dislocated](https://jungyeul.github.io/k-ud-deprel/dislocated.html) | 0 | 별도 확정 없음 |
| [expl](https://jungyeul.github.io/k-ud-deprel/expl.html) | 0 | 별도 확정 없음 |
| [expl:impers](https://jungyeul.github.io/k-ud-deprel/expl-impers.html) | 0 | 별도 확정 없음 |
| [expl:pass](https://jungyeul.github.io/k-ud-deprel/expl-pass.html) | 0 | 별도 확정 없음 |
| [expl:pv](https://jungyeul.github.io/k-ud-deprel/expl-pv.html) | 0 | 별도 확정 없음 |
| [fixed](https://jungyeul.github.io/k-ud-deprel/fixed.html) | 0 | 예 |
| [flat](https://jungyeul.github.io/k-ud-deprel/flat.html) | 0 | 예 |
| [flat:foreign](https://jungyeul.github.io/k-ud-deprel/flat-foreign.html) | 0 | 별도 확정 없음 |
| [flat:name](https://jungyeul.github.io/k-ud-deprel/flat-name.html) | 0 | 별도 확정 없음 |
| [goeswith](https://jungyeul.github.io/k-ud-deprel/goeswith.html) | 0 | 예 |
| [iobj](https://jungyeul.github.io/k-ud-deprel/iobj.html) | 153 | 별도 확정 없음 |
| [list](https://jungyeul.github.io/k-ud-deprel/list.html) | 0 | 별도 확정 없음 |
| [mark](https://jungyeul.github.io/k-ud-deprel/mark.html) | 0 | 예 |
| [nmod](https://jungyeul.github.io/k-ud-deprel/nmod.html) | 5,429 | 예 |
| [nmod:poss](https://jungyeul.github.io/k-ud-deprel/nmod-poss.html) | 0 | 별도 확정 없음 |
| [nmod:tmod](https://jungyeul.github.io/k-ud-deprel/nmod-tmod.html) | 0 | 별도 확정 없음 |
| [nsubj](https://jungyeul.github.io/k-ud-deprel/nsubj.html) | 11,599 | 별도 확정 없음 |
| [nsubj:outer](https://jungyeul.github.io/k-ud-deprel/nsubj-outer.html) | 0 | 별도 확정 없음 |
| [nsubj:pass](https://jungyeul.github.io/k-ud-deprel/nsubj-pass.html) | 0 | 별도 확정 없음 |
| [nummod](https://jungyeul.github.io/k-ud-deprel/nummod.html) | 7,248 | 별도 확정 없음 |
| [nummod:gov](https://jungyeul.github.io/k-ud-deprel/nummod-gov.html) | 0 | 별도 확정 없음 |
| [obj](https://jungyeul.github.io/k-ud-deprel/obj.html) | 9,293 | 예 |
| [obl](https://jungyeul.github.io/k-ud-deprel/obl.html) | 15,773 | 예 |
| [obl:agent](https://jungyeul.github.io/k-ud-deprel/obl-agent.html) | 4 | 별도 확정 없음 |
| [obl:arg](https://jungyeul.github.io/k-ud-deprel/obl-arg.html) | 73 | 별도 확정 없음 |
| [obl:lmod](https://jungyeul.github.io/k-ud-deprel/obl-lmod.html) | 0 | 별도 확정 없음 |
| [obl:tmod](https://jungyeul.github.io/k-ud-deprel/obl-tmod.html) | 0 | 별도 확정 없음 |
| [orphan](https://jungyeul.github.io/k-ud-deprel/orphan.html) | 3 | 예 |
| [parataxis](https://jungyeul.github.io/k-ud-deprel/parataxis.html) | 0 | 예 |
| [punct](https://jungyeul.github.io/k-ud-deprel/punct.html) | 13,785 | 별도 확정 없음 |
| [reparandum](https://jungyeul.github.io/k-ud-deprel/reparandum.html) | 0 | 별도 확정 없음 |
| [root](https://jungyeul.github.io/k-ud-deprel/root.html) | 5,010 | 별도 확정 없음 |
| [vocative](https://jungyeul.github.io/k-ud-deprel/vocative.html) | 1 | 별도 확정 없음 |
| [xcomp](https://jungyeul.github.io/k-ud-deprel/xcomp.html) | 0 | 예 |

## 출력과 검증

기존 11열 값을 그대로 보존하고 12열 DEPREL_PROPOSED를 덧붙였습니다. columns 헤더에도 새 열 이름을 명시합니다. 근거 일치 토큰에는 제안 표지를, 검토 토큰에는 _를 씁니다. 원래 8열 DEPREL과 9열 DEPS도 보존합니다. 따라서 원본과 새 제안을 언제든 대조할 수 있습니다.

파일별 제안 자료, 토큰별 판정, 전체 검토 목록, 사전 용례 연결은 별도 출력 디렉터리에 보관합니다. 사전 사본의 dependency_deprel_examples 표에 출처·split·문장 ID·논항 범위와 후보 문형을 연결했으며 원래 사전 항목과 기존 용례는 보존했습니다.

모든 토큰을 다시 읽어 원래 11열과 HEAD·토큰·분할·문장 헤더의 보존, 후보 표지의 공개 목록 포함, _와 검토 목록의 대응을 검사했습니다. 이러한 검증은 보존·내적 대응 검사이며 언어학적 정답률을 대신하지 않습니다.

[웹 문서](https://jungyeul.github.io/LDC2023T05-revised/deprel-assessment.html) · [집계](reports/deprel-assessment.json) · [예문 근거](reports/deprel-assessment-examples.json) · [검증](reports/deprel-assessment-validation.json) · [자료와 재현](https://github.com/jungyeul/LDC2023T05-revised/blob/main/INPUTS.md)
