# Penn Korean HEAD 변경 유형과 실제 예문

원래 HEAD와 최종 수정 HEAD가 다른 **19,218개 토큰**을 **15개 유형·54개 세부 유형**으로 구분합니다.

7열과 11열이 다른 토큰만 세고, 각 토큰은 최종 근거에 따라 한 번만 분류합니다. 문장 수는 유형 간에 겹칠 수 있습니다.

| 변경 유형 | 변경 토큰 | 변경 문장 |
| --- | ---: | ---: |
| [보조용언 복합체](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#auxiliary) | 7,548 | 2,629 |
| [인용 표지와 내부 핵](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#quotative) | 2,730 | 1,003 |
| [인용부호와 괄호](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#paired) | 876 | 401 |
| [종결 문장부호](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#terminal) | 752 | 751 |
| [쉼표의 구문 범위](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#comma) | 1,872 | 1,185 |
| [연도 생략 부호](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#year) | 2 | 1 |
| [문장부호를 거친 연결](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#punctuation-head) | 20 | 16 |
| [논항의 지배소](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#argument) | 5 | 5 |
| [원본 의존그래프의 오류](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#graph) | 8 | 8 |
| [사전·원본에 따른 연결 재판정](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#source-review) | 101 | 84 |
| [분리 표지의 중개 구조](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#detached-marker) | 45 | 40 |
| [공통 구성 기준의 Penn 적용](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#klue-transfer) | 174 | 71 |
| [분리 형식형태소와 대응 논항](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#detached-function) | 1,525 | 683 |
| [마지막 접속항 직접 연결](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#coordination-star) | 819 | 543 |
| [개체명과 괄호 설명](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md#name-parenthetical) | 2,741 | 1,187 |
| **고유 변경 토큰 합계** | **19,218** | **4,098** |

화살표는 **핵 → 의존소**입니다. 그림은 변경 간선과 필요한 토큰을 발췌하며, 정수는 원본 토큰 번호입니다. 사전 문형 후보와 특정 어의의 확정은 구별합니다.

<a id="auxiliary"></a>

## 1. 보조용언 복합체

본용언과 보조용언의 내부 연결 및 복합체의 외부 핵을 조정합니다. 본용언 자체의 논항은 해당 어휘적 지배 범위에 둡니다.

**변경 토큰 7,548개 · 변경 문장 2,629개**

### 본용언·보조용언의 내부 연결

변경 토큰 **4,058개** · 변경 문장 2,629개

본용언이 마지막 보조용언의 지배를 받도록 복합체 내부 간선을 정합니다.

**원문** IMF 총재는 전통적으로 유럽인사가 맡아왔다.

`303002.fid.utf8-s00031` · penn-train-s332 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 맡아 (5) | ROOT₀ | 왔다 (6) |
| 왔다 (6) | 맡아 (5) | ROOT₀ |

**원래 HEAD**

![원래 HEAD · 303002.fid.utf8-s00031](assets/changes/aux-internal-303002-fid-utf8-s00031-original.svg)

**수정 HEAD**

![수정 HEAD · 303002.fid.utf8-s00031](assets/changes/aux-internal-303002-fid-utf8-s00031-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `VP` · 토큰 [5, 6]
- Penn 원본 `VP` · 토큰 [5, 6]

**맡다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:맡다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:맡다:2.1.1.1` · X=N0-이 Npr1-을 V

**오다** · 항목·문형 있음 · 가능한 문형 21개
- `vv:오다:1.1.1.1` · X=N0-이 V
- `vv:오다:1.10.1.1` · X=N0-이 Z=S2-러 Y=N1-에\|에게\|로\|에게로 V

</details>

### 복합체의 외부 연결

변경 토큰 **3,490개** · 변경 문장 2,445개

마지막 보조용언이 복합체 바깥의 지배소에 연결됩니다. 내부 연결 변경과 구별해 셉니다.

**원문** 그는 르노가 3 월말까지 인수제의 시한을 갖고 있다고 덧붙였다.

`302000.fid.utf8-s00003` · penn-test-s3 · test

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 갖고 (7) | 덧붙였다 (9) | 있다고 (8) |
| 있다고 (8) | 갖고 (7) | 덧붙였다 (9) |

**원래 HEAD**

![원래 HEAD · 302000.fid.utf8-s00003](assets/changes/aux-external-302000-fid-utf8-s00003-original.svg)

**수정 HEAD**

![수정 HEAD · 302000.fid.utf8-s00003](assets/changes/aux-external-302000-fid-utf8-s00003-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `ADJP` · 토큰 [3, 8]
- Penn 원본 `VP` · 토큰 [3, 8]

**갖다** · 항목·문형 있음 · 가능한 문형 6개
- `vv:갖다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:갖다:1.2.1.1` · X=N0-이 Y=N1-을 V

**덧붙이다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:덧붙이다:1.1.1.1` · X=N0-이 Z=N2-에 Y=N1-을 V
- `vv:덧붙이다:1.2.1.1` · X=N0-이 Z=N2-에 Y=N1-을 V

**있다** · 항목·문형 있음 · 가능한 문형 27개
- `va:있다:1.1.1.1` · X=N0-이 A
- `va:있다:1.10.1.1` · Y=N1-에\|에게\|이 X=N0-이 A

</details>

<a id="quotative"></a>

## 2. 인용 표지와 내부 핵

분리된 인용 표지가 외부 핵과 인용 내부 핵을 연결합니다. 절 인용, 명사 보어, 이름 수식의 범주는 각각 유지합니다.

**변경 토큰 2,730개 · 변경 문장 1,003개**

### 종결형 용언의 절 인용

변경 토큰 **1,719개** · 변경 문장 702개

외부 핵 → 인용 표지 → 인용 내부 술어로 연결합니다. 내부 술어가 보조용언이면 해당 보조용언이 내부 핵입니다.

**원문** 북한당국은 농민시장과 관련, "사회주의 계획경제의 필요악으로 인식하고 있다"고 보고서는 설명했다.

`302002.fid.utf8-s00014` · penn-train-s68 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 있다 (10) | 인식하고 (9) | 고 (12) |
| 고 (12) | 인식하고 (9) | 설명했다 (14) |

**원래 HEAD**

![원래 HEAD · 302002.fid.utf8-s00014](assets/changes/quote-finite-302002-fid-utf8-s00014-original.svg)

**수정 HEAD**

![수정 HEAD · 302002.fid.utf8-s00014](assets/changes/quote-finite-302002-fid-utf8-s00014-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [1, 15] · 인용 분지 `S-COMP`
- 통합 구구조 `VP` · 토큰 [5, 12]
- Penn 원본 `S` · 토큰 [1, 15] · 인용 분지 `S-COMP-1`
- Penn 원본 `VP` · 토큰 [5, 12]

**설명하다** · 항목·문형 있음 · 가능한 문형 2개
- `vv:설명하다:1.1.1.1` · X=N0-이 Z=N2-에게 Y=N1-을\|에대해 V
- `vv:설명하다:1.1.2.1` · X=N0-이 Z=N2-에게 Y=S1-고 V

**있다** · 항목·문형 있음 · 가능한 문형 27개
- `va:있다:1.1.1.1` · X=N0-이 A
- `va:있다:1.10.1.1` · Y=N1-에\|에게\|이 X=N0-이 A

</details>

### 명사 술어를 포함한 내용 인용

변경 토큰 **888개** · 변경 문장 407개

것·계획·예정 등의 명사적 핵을 가진 내용 인용에도 같은 표지 연결을 적용합니다. 원본의 NP-COMP·NP 범주와 내부 논항은 보존합니다.

**원문** 스티브 김은 "새 벤처사가 금명간 설립될 것"이라며 "마무리 작업을 위해 곧 서울을 방문할 계획"이라고 밝혔다.

`317006.fid.utf8-s00029` · penn-train-s3344 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 것 (8) | 밝혔다 (21) | 이라며 (10) |
| 이라며 (10) | 것 (8) | 밝혔다 (21) |

**원래 HEAD**

![원래 HEAD · 317006.fid.utf8-s00029](assets/changes/quote-nominal-predicate-317006-fid-utf8-s00029-original.svg)

**수정 HEAD**

![수정 HEAD · 317006.fid.utf8-s00029](assets/changes/quote-nominal-predicate-317006-fid-utf8-s00029-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [1, 22] · 인용 분지 `S`
- 통합 구구조 `S` · 토큰 [3, 10]
- Penn 원본 `S` · 토큰 [3, 10]
- Penn 원본 `VP` · 토큰 [3, 21] · 인용 분지 `S`

**밝히다** · 항목·문형 있음 · 가능한 문형 10개
- `vv:밝히다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:밝히다:1.1.2.1` · X=N0-이 Z=N2-로 Y=N1-을 V

**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

</details>

### 원본 절 구조로 확인되는 인용

변경 토큰 **8개** · 변경 문장 4개

native 태그의 종결형 표지만으로 확인되지 않는 경우에도 원본 절 구조와 표지의 실제 기능을 대조합니다. POS를 바꾸지 않고 외부 핵 → 표지 → 내부 핵을 적용합니다.

**원문** 그 뒤 북한의 방송과 신문도 `우리식대로 살자'는 입장을 공공연히 내보내며 김 전 대통령의 제의에 무관심으로 일관했다.

`309009.fid.utf8-s00047` · penn-dev-s195 · dev

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 살자 (8) | 입장을 (11) | 는 (10) |
| 는 (10) | 살자 (8) | 입장을 (11) |

**원래 HEAD**

![원래 HEAD · 309009.fid.utf8-s00047](assets/changes/quote-source-clause-309009-fid-utf8-s00047-original.svg)

**수정 HEAD**

![수정 HEAD · 309009.fid.utf8-s00047](assets/changes/quote-source-clause-309009-fid-utf8-s00047-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `NP-OBJ` · 토큰 [6, 11] · 인용 분지 `S`
- 통합 구구조 `S` · 토큰 [6, 10]
- Penn 원본 `NP-OBJ` · 토큰 [6, 11] · 인용 분지 `S`
- Penn 원본 `S` · 토큰 [6, 10]

**살다** · 항목·문형 있음 · 가능한 문형 6개
- `vv:살다:1.1.1.1` · X=N0-이 V
- `vv:살다:1.1.2.1` · X=N0-이 Y=N1-에\|에서 V

</details>

### 명명·평가의 명사 보어

변경 토큰 **18개** · 변경 문장 9개

외부 술어 → 표지 → 명사 보어 핵으로 연결합니다. 명사 보어를 절로 바꾸거나 빈 계사를 추가하지 않습니다.

**원문** 이란 국가안보최고위원회는 벨기에가 "이란 혁명과 정부의 기둥인 라프산자니를 공격하고있다"고 "격렬히 규탄" 했으며 의회에서도 보수파와 온건파가 한 목소리로 이번 사건을 "음모"라고 규정하고 단교까지 위협하는 등 크게 반발하고 있다.

`307000.fid.utf8-s00013` · penn-test-s279 · test

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 음모 (27) | 규정하고 (30) | 라고 (29) |
| 라고 (29) | 음모 (27) | 규정하고 (30) |

**원래 HEAD**

![원래 HEAD · 307000.fid.utf8-s00013](assets/changes/quote-complement-307000-fid-utf8-s00013-original.svg)

**수정 HEAD**

![수정 HEAD · 307000.fid.utf8-s00013](assets/changes/quote-complement-307000-fid-utf8-s00013-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `NP-COMP` · 토큰 [26, 29]
- 통합 구구조 `VP` · 토큰 [] · 인용 분지 `NP-COMP`
- 통합 구구조 `VP` · 토큰 [24, 30] · 인용 분지 `NP-COMP`
- Penn 원본 `NP-COMP` · 토큰 [26, 29]
- Penn 원본 `VP` · 토큰 [] · 인용 분지 `NP-COMP`
- Penn 원본 `VP` · 토큰 [24, 30] · 인용 분지 `NP-COMP`

**규정하다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:규정하다:1.1.1.1` · X=N0-이 Y=N1-을\|에대해 V
- `vv:규정하다:1.2.1.1` · X=N0-이 Y=N1-을\|에대해 Z=N2-로 V

**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

원본의 NP-COMP가 명명·평가 내용을 외부 술어에 연결한다. 명사 보어의 범주와 내부 구조는 보존하고 외부 술어 → 분리 인용 표지 → 명사 보어 핵을 적용한다. 사전 문형 후보를 단일 어의·보어 문형의 확정으로 취급하지 않는다.

</details>

### 이름·제목·인용 표현의 명사 수식

변경 토큰 **97개** · 변경 문장 53개

후행 명사구 핵 → 표지 → 인용 표현의 원래 내부 핵으로 연결합니다. 괄호 설명이 뒤따르더라도 마지막 단어를 새 핵으로 삼지 않습니다.

**원문** 미국 로스앤젤레스 경찰은 야후, 아마존 등 유명 인터넷 사이트의 해킹 용의자 중 하나로 지목된 `쿨리오'라는 인터넷 이름을 사용하는 10 대 해커를 신문했다고 2 일 밝혔다.

`303006.fid.utf8-s00030` · penn-train-s512 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 쿨리오 (17) | 이름을 (21) | 라는 (19) |
| 라는 (19) | 쿨리오 (17) | 이름을 (21) |

**원래 HEAD**

![원래 HEAD · 303006.fid.utf8-s00030](assets/changes/quote-name-303006-fid-utf8-s00030-original.svg)

**수정 HEAD**

![수정 HEAD · 303006.fid.utf8-s00030](assets/changes/quote-name-303006-fid-utf8-s00030-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `NP` · 토큰 [16, 19]
- 통합 구구조 `NP-OBJ` · 토큰 [16, 21] · 인용 분지 `NP`
- Penn 원본 `NP` · 토큰 [16, 19]
- Penn 원본 `NP-OBJ` · 토큰 [16, 21] · 인용 분지 `NP`

**사용하다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:사용하다:1.1.1.1` · X=N0-이 Z=N2-에 Y=N1-을 V

원본과 통합 구구조에서 이름·제목·인용 표현의 NP가 후행 명사구를 수식한다. 외부 명사 핵 → 분리 인용 표지 → 인용 표현의 원래 내부 핵을 적용하며 명사구 구조·수식 범위·괄호 삽입구와 품사는 보존한다.

</details>

**원문** `쿨리오(Coolio)'라는 인터넷명을 이용하는 모란은 지난 달에도 인터넷 채팅방에서 자신이 야후(Yahoo)와 이베이(eBay)등을 포함한 주요 상업사이트에 침입, 여러차례 접속거부 반응을 일으키도록 했다고 떠벌린 뒤 FBI의 조사를 받았다.

`310004.fid.utf8-s00042` · penn-train-s2414 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 쿨리오 (2) | 인터넷명을 (8) | 라는 (7) |
| 라는 (7) | 쿨리오 (2) | 인터넷명을 (8) |

**원래 HEAD**

![원래 HEAD · 310004.fid.utf8-s00042](assets/changes/quote-name-310004-fid-utf8-s00042-original.svg)

**수정 HEAD**

![수정 HEAD · 310004.fid.utf8-s00042](assets/changes/quote-name-310004-fid-utf8-s00042-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `NP` · 토큰 [1, 7]
- 통합 구구조 `NP-OBJ` · 토큰 [1, 8] · 인용 분지 `NP`
- Penn 원본 `NP` · 토큰 [1, 7]
- Penn 원본 `NP-OBJ` · 토큰 [1, 8] · 인용 분지 `NP`

**이용하다** · 항목·문형 있음 · 가능한 문형 4개
- `vv:이용하다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:이용하다:1.1.2.1` · X=N0-이 Y=N1-을 Z=N2-에\|로 V

원본과 통합 구구조에서 이름·제목·인용 표현의 NP가 후행 명사구를 수식한다. 외부 명사 핵 → 분리 인용 표지 → 인용 표현의 원래 내부 핵을 적용하며 명사구 구조·수식 범위·괄호 삽입구와 품사는 보존한다.

</details>

**원문** `도이체 방크 AG'란 이름으로 새출발하는 새 은행의 지분은 독일 최대 개인은행인 도이체 방크가 60-64 퍼센트를 갖게 되고 제 3 위 은행인 드레스드너는 나머지를 보유하게 된다.

`309008.fid.utf8-s00053` · penn-train-s2190 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 란 (6) | AG (4) | 이름으로 (7) |

**원래 HEAD**

![원래 HEAD · 309008.fid.utf8-s00053](assets/changes/quote-name-309008-fid-utf8-s00053-original.svg)

**수정 HEAD**

![수정 HEAD · 309008.fid.utf8-s00053](assets/changes/quote-name-309008-fid-utf8-s00053-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `NP` · 토큰 [1, 6]
- 통합 구구조 `NP-ADV` · 토큰 [1, 7] · 인용 분지 `NP`
- Penn 원본 `NP` · 토큰 [1, 6]
- Penn 원본 `NP-ADV` · 토큰 [1, 7] · 인용 분지 `NP`

**보유하다** · 항목·문형 있음 · 가능한 문형 2개
- `vv:보유하다:1.1.1.1` · X=N0-이 Y=N1-을 Z=N2-에 V
- `vv:보유하다:1.1.2.1` · X=N0-이 Y=N1-을 V

원본과 통합 구구조에서 이름·제목·인용 표현의 NP가 후행 명사구를 수식한다. 외부 명사 핵 → 분리 인용 표지 → 인용 표현의 원래 내부 핵을 적용하며 명사구 구조·수식 범위·괄호 삽입구와 품사는 보존한다.

</details>

<a id="paired"></a>

## 3. 인용부호와 괄호

짝 부호가 둘러싼 표현의 내부 핵과 부호의 지배 범위를 일치시킵니다.

**변경 토큰 876개 · 변경 문장 401개**

### 술어 인용의 인용부호

변경 토큰 **706개** · 변경 문장 323개

두 인용부호를 같은 인용 내부 핵에 연결합니다. 인용 표지의 HEAD와 인용부호의 HEAD를 구별합니다.

**원문** 북한당국은 농민시장과 관련, "사회주의 계획경제의 필요악으로 인식하고 있다"고 보고서는 설명했다.

`302002.fid.utf8-s00014` · penn-train-s68 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| " (5) | 인식하고 (9) | 있다 (10) |
| " (11) | 인식하고 (9) | 있다 (10) |

**원래 HEAD**

![원래 HEAD · 302002.fid.utf8-s00014](assets/changes/paired-clause-302002-fid-utf8-s00014-original.svg)

**수정 HEAD**

![수정 HEAD · 302002.fid.utf8-s00014](assets/changes/paired-clause-302002-fid-utf8-s00014-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `VP` · 토큰 [5, 12]
- Penn 원본 `VP` · 토큰 [5, 12]

**있다** · 항목·문형 있음 · 가능한 문형 27개
- `va:있다:1.1.1.1` · X=N0-이 A
- `va:있다:1.10.1.1` · Y=N1-에\|에게\|이 X=N0-이 A

</details>

### 명사 인용·부분 인용·괄호의 범위

변경 토큰 **170개** · 변경 문장 83개

부호가 둘러싼 표현과 원본·통합 구구조의 범위를 대조해 그 내부 핵을 선택합니다.

**원문** 캉드쉬 전 총재는 지난해 세계무역기구(WTO) 사무총장 선출같이 `납득하기 어려운' 타협을 통하지 않고 가능한 한 신속하게 '이 일에 가장 적합한 사람'을 고르는 것이 중요하다고 강조했다.

`302001.fid.utf8-s00023` · penn-train-s23 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| ` (11) | 타협을 (15) | 어려운 (13) |
| ' (14) | 타협을 (15) | 어려운 (13) |

**원래 HEAD**

![원래 HEAD · 302001.fid.utf8-s00023](assets/changes/paired-scope-302001-fid-utf8-s00023-original.svg)

**수정 HEAD**

![수정 HEAD · 302001.fid.utf8-s00023](assets/changes/paired-scope-302001-fid-utf8-s00023-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `NP-OBJ` · 토큰 [11, 15]
- Penn 원본 `NP-OBJ` · 토큰 [11, 15]

**납득하다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:납득하다:1.1.1.1` · X=N0-이 Y=N1-을 V

**어렵다** · 항목·문형 있음 · 가능한 문형 3개
- `va:어렵다:1.1.1.1` · X=N0-이 A
- `va:어렵다:1.2.1.1` · Y=N1-에게는\|이 X=N0-이 A

인용·괄호 안 표현의 유일한 내부 핵을 두 부호가 함께 지배소로 삼는다. 바깥 명사나 보고 술어와 인용 내부 핵을 구별한다.

</details>

**원문** 일본인 납치의혹 문제와 관련, 북한측은 최근 "(회담에서) 생존자에 대해서는 적절한 조치를 취하겠다고 표명할 것"이라고 일본측에 전한 것으로 알려졌다.

`307005.fid.utf8-s00039` · penn-train-s1248 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| ( (9) | ) (11) | 회담에서 (10) |
| ) (11) | 표명할 (17) | 회담에서 (10) |

**원래 HEAD**

![원래 HEAD · 307005.fid.utf8-s00039](assets/changes/paired-scope-307005-fid-utf8-s00039-original.svg)

**수정 HEAD**

![수정 HEAD · 307005.fid.utf8-s00039](assets/changes/paired-scope-307005-fid-utf8-s00039-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `PRN` · 토큰 [9, 11]
- Penn 원본 `PRN` · 토큰 [9, 11]

</details>

<a id="terminal"></a>

## 4. 종결 문장부호

해당 문장 또는 인용 내부 문장의 끝을 표시하는 부호를 그 범위의 핵에 연결합니다.

**변경 토큰 752개 · 변경 문장 751개**

### 마지막 유한 보조용언과 종결부호

변경 토큰 **745개** · 변경 문장 745개

보조용언 사슬로 끝나는 절의 종결부호를 마지막 유한 보조용언에 연결합니다.

**원문** IMF 총재는 전통적으로 유럽인사가 맡아왔다.

`303002.fid.utf8-s00031` · penn-train-s332 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| . (7) | 맡아 (5) | 왔다 (6) |

**원래 HEAD**

![원래 HEAD · 303002.fid.utf8-s00031](assets/changes/terminal-auxiliary-303002-fid-utf8-s00031-original.svg)

**수정 HEAD**

![수정 HEAD · 303002.fid.utf8-s00031](assets/changes/terminal-auxiliary-303002-fid-utf8-s00031-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [1, 7]
- Penn 원본 `S` · 토큰 [1, 7]

**맡다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:맡다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:맡다:2.1.1.1` · X=N0-이 Npr1-을 V

**오다** · 항목·문형 있음 · 가능한 문형 21개
- `vv:오다:1.1.1.1` · X=N0-이 V
- `vv:오다:1.10.1.1` · X=N0-이 Z=S2-러 Y=N1-에\|에게\|로\|에게로 V

</details>

### 문장 전체와 인용 내부의 문장 경계

변경 토큰 **7개** · 변경 문장 6개

내부 수식절, 문장 전체, 인용 안 독립 문장의 범위를 구별해 종결부호의 지배소를 정합니다.

**원문** 한편 제임스 울펀슨 세계은행 총재는 14 일 세계은행에 대한 대수술이 단행돼야 한다는 지난주 미국 의회 주장과 관련, "세계은행은 변하고 있다. 더이상 5 년전의 모습이 아니다"며 개혁작업이 이미 시작됐다고 해명했다.

`316004.fid.utf8-s00022` · penn-train-s2850 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| . (23) | 아니다 (28) | 있다 (22) |

**원래 HEAD**

![원래 HEAD · 316004.fid.utf8-s00022](assets/changes/terminal-scope-316004-fid-utf8-s00022-original.svg)

**수정 HEAD**

![수정 HEAD · 316004.fid.utf8-s00022](assets/changes/terminal-scope-316004-fid-utf8-s00022-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [19, 30]
- Penn 원본 `S` · 토큰 [19, 30]

**변하다** · 항목·문형 있음 · 가능한 문형 5개
- `vv:변하다:1.1.1.1` · X=N0-이 V
- `vv:변하다:1.2.1.1` · X=N0-이 V

**아니다** · 항목·문형 있음 · 가능한 문형 14개
- `vv:아니다:1.1.1.1` · X=N0-이 Y=N1-이 A
- `vv:아니다:1.1.2.1` · X=S것0-이 Y=N1-이 A

**있다** · 항목·문형 있음 · 가능한 문형 27개
- `va:있다:1.1.1.1` · X=N0-이 A
- `va:있다:1.10.1.1` · Y=N1-에\|에게\|이 X=N0-이 A

인용 안에서 첫 문장을 닫는 온점이다. 뒤 문장의 술어가 아닌 앞 문장 자체의 술어에 연결한다.

</details>

<a id="comma"></a>

## 5. 쉼표의 구문 범위

열거 구분 쉼표는 뒤 접속항의 핵에 연결하고 부가절·동격·상술의 쉼표는 해당 범위를 보존합니다.

**변경 토큰 1,872개 · 변경 문장 1,185개**

### 열거를 구분하는 쉼표

변경 토큰 **1,849개** · 변경 문장 1,171개

UD 구분 문장부호 원칙에 따라 뒤 접속항의 현재 핵에 연결합니다. 마지막 접속항 대표 핵과 모든 내용어 간선은 유지합니다.

**원문** 법무장관 및 재무, 공보장관은 유임됐다.

`302005.fid.utf8-s00004` · penn-train-s224 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| , (4) | 재무 (3) | 공보장관은 (5) |

**원래 HEAD**

![원래 HEAD · 302005.fid.utf8-s00004](assets/changes/comma-enumeration-302005-fid-utf8-s00004-original.svg)

**수정 HEAD**

![수정 HEAD · 302005.fid.utf8-s00004](assets/changes/comma-enumeration-302005-fid-utf8-s00004-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `NP-SBJ` · 토큰 [1, 5]
- Penn 원본 `NP-SBJ` · 토큰 [1, 5]

**유임되다** · 항목·문형 있음 · 가능한 문형 2개
- `vv:유임되다:1.1.1.1` · X=N0-이 V
- `vv:유임되다:1.1.2.1` · X=N0-이 Y=N1-에\|로 V

UD의 접속 구분 문장부호 원칙에 따라 쉼표를 뒤 접속항의 현재 핵에 연결한다. 마지막 접속항 대표 핵과 모든 내용어 간선은 보존한다.

</details>

### 닫히는 명사적 성분의 쉼표

변경 토큰 **4개** · 변경 문장 4개

열거가 아닌 명사구·상술 표현의 국소 범위를 유지하며 해당 성분의 핵에 연결합니다.

**원문** 물론, 다음날 리오넬 조스팽 총리와의 회담에서 이 문제가 거론되긴 했지만 정상회담을 적극 홍보해 보려는 보좌팀의 지나친 의욕이 문제를 야기시켰다는 자성의 목소리도 나왔다.

`310007.fid.utf8-s00024` · penn-train-s2561 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| , (2) | 거론되긴 (10) | 물론 (1) |

**원래 HEAD**

![원래 HEAD · 310007.fid.utf8-s00024](assets/changes/comma-constituent-310007-fid-utf8-s00024-original.svg)

**수정 HEAD**

![수정 HEAD · 310007.fid.utf8-s00024](assets/changes/comma-constituent-310007-fid-utf8-s00024-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [1, 11]
- Penn 원본 `S` · 토큰 [1, 11]

**거론되다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:거론되다:1.1.1.1` · X=N0-이 Y=N1-로 V

**하다** · 항목·문형 있음 · 가능한 문형 81개
- `va:하다:1.1.1.1` · A-기는\|기야 Aaux
- `va:하다:1.1.2.1` · A-기도 Aaux

원본·통합 구구조에서 쉼표 앞의 닫힌 성분과 그 국소 핵을 확인했다. 절 경계에서는 마지막 보조용언·계사 성분을 포함한 앞절의 핵, 수식·담화 성분에서는 해당 성분의 핵에 연결한다.

</details>

### 절 경계의 쉼표

변경 토큰 **19개** · 변경 문장 18개

쉼표가 앞절을 닫는 경우 그 절의 핵에 연결합니다. 상위 보고 술어와 앞절 술어를 구별합니다.

**원문** 정부와 채권단은 대우증권 처리방안을 원점에서 재검토, 늦어도 내달까지 기본 방향을 확정키로 했다.

`320008.fid.utf8-s00001` · penn-train-s3814 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| , (7) | 했다 (13) | 재검토 (6) |

**원래 HEAD**

![원래 HEAD · 320008.fid.utf8-s00001](assets/changes/comma-clause-320008-fid-utf8-s00001-original.svg)

**수정 HEAD**

![수정 HEAD · 320008.fid.utf8-s00001](assets/changes/comma-clause-320008-fid-utf8-s00001-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [1, 14]
- Penn 원본 `S` · 토큰 [1, 14]

**늦다** · 항목·문형 있음 · 가능한 문형 3개
- `va:늦다:1.1.1.1` · X=N0-이 A
- `vv:늦다:1.1.1.1` · X=N0-이 Y=N1-에 V

**재검토하다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:재검토하다:1.1.1.1` · X=N0-이 Y=N1-을 V

**하다** · 항목·문형 있음 · 가능한 문형 81개
- `va:하다:1.1.1.1` · A-기는\|기야 Aaux
- `va:하다:1.1.2.1` · A-기도 Aaux

**확정하다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:확정하다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:확정하다:1.1.2.1` · X=N0-이 Y=N1-을 Z=N2-로 V

닫힌 앞절의 술어·명사 술어·연결 구성을 사전과 원본 계층에서 확인하여 쉼표를 앞절의 핵에 연결한다.

</details>

<a id="year"></a>

## 6. 연도 생략 부호

연도를 줄여 쓴 작은따옴표를 인용부호와 구별합니다.

**변경 토큰 2개 · 변경 문장 1개**

### 연도 앞 작은따옴표

변경 토큰 **2개** · 변경 문장 1개

연도 생략을 나타내는 두 작은따옴표를 인용 쌍으로 묶지 않고 각 연도에 연결합니다.

**원문** 바클리는 16 년동안 미프로농구(NBA)에서 뛰면서 개인통산 2 만 득점, 1 만 리바운드, 4 천 어시스트를 기록했으며 11 차례 올스타 선발과 '92-'93 시즌 MVP에 오르는 등 뛰어난 활약을 보였다.

`307004.fid.utf8-s00039` · penn-train-s1187 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| ' (27) | 시즌 (32) | 92 (28) |
| ' (30) | 시즌 (32) | 93 (31) |

**원래 HEAD**

![원래 HEAD · 307004.fid.utf8-s00039](assets/changes/year-apostrophe-307004-fid-utf8-s00039-original.svg)

**수정 HEAD**

![수정 HEAD · 307004.fid.utf8-s00039](assets/changes/year-apostrophe-307004-fid-utf8-s00039-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `NP` · 토큰 [27, 32]
- Penn 원본 `NP` · 토큰 [27, 32]

두 작은따옴표는 92·93년의 앞자리 생략 표지이며 인용 쌍이 아니다. 첫 표지는 92에 연결한다.

연도 범위 92–93의 두 번째 앞자리 생략 표지는 93에 연결한다.

</details>

<a id="punctuation-head"></a>

## 7. 문장부호를 거친 연결

어휘·기능 토큰이 문장부호를 HEAD로 삼은 경우, 원본 구구조가 지지하는 표현의 핵에 직접 연결합니다.

**변경 토큰 20개 · 변경 문장 16개**

### 부호 대신 표현의 핵에 연결

변경 토큰 **20개** · 변경 문장 16개

닫는 부호나 구분 기호를 지배소로 삼은 토큰을 그 부호가 속한 표현의 실제 핵에 연결합니다.

**원문** 그는 외교정책의 사령탑으로 "조종사가 필요할 때가 있고 회사 경영자 같은 인물이 요구될 때가 있다"고 덧붙였다.

`306002.fid.utf8-s00058` · penn-train-s719 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 사령탑으로 (3) | " (4) | 있다 (15) |

**원래 HEAD**

![원래 HEAD · 306002.fid.utf8-s00058](assets/changes/punctuation-bypass-306002-fid-utf8-s00058-original.svg)

**수정 HEAD**

![수정 HEAD · 306002.fid.utf8-s00058](assets/changes/punctuation-bypass-306002-fid-utf8-s00058-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S-COMP` · 토큰 [2, 17]
- Penn 원본 `S-COMP` · 토큰 [2, 17]

**있다** · 항목·문형 있음 · 가능한 문형 27개
- `va:있다:1.1.1.1` · X=N0-이 A
- `va:있다:1.10.1.1` · Y=N1-에\|에게\|이 X=N0-이 A

</details>

<a id="argument"></a>

## 8. 논항의 지배소

세종사전 문형 후보, Penn 원본·통합 구구조와 기존 PropBank를 대조해 논항의 지배 범위를 판정합니다.

**변경 토큰 5개 · 변경 문장 5개**

### 선택된 논항의 지배 범위

변경 토큰 **5개** · 변경 문장 5개

의미역 범위뿐 아니라 원본의 절·논항 계층과 가능한 사전 문형을 확인하여 기본 HEAD를 정합니다.

**원문** 우리나라는 지난 98 년에는 중국 및 러시아와, 지난해에는 일본과 해양경찰차원의 공조 약정을 맺었다.

`302001.fid.utf8-s00047` · penn-train-s47 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 우리나라는 (1) | 러시아와 (7) | 맺었다 (14) |

**원래 HEAD**

![원래 HEAD · 302001.fid.utf8-s00047](assets/changes/argument-governor-302001-fid-utf8-s00047-original.svg)

**수정 HEAD**

![수정 HEAD · 302001.fid.utf8-s00047](assets/changes/argument-governor-302001-fid-utf8-s00047-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [1, 15]
- Penn 원본 `S` · 토큰 [1, 15]

**맺다** · 항목·문형 있음 · 가능한 문형 10개
- `vv:맺다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:맺다:1.2.1.1` · X=N0-이 Y=N1-을 V

공유 주어 우리나라는은 러시아와라는 명사 논항이 아닌 전체 술어 맺었다의 행위자이다. 원본 NP-SBJ와 맺다 문형, 기존 A0가 같은 연결을 지지한다.

</details>

**원문** 관광공사는 오는 6 월에는 중국, 9 월에는 북미와 동남아시아, 10 월에는 일본에 관광사절단을 파견할 계획이다.

`317001.fid.utf8-s00036` · penn-train-s3148 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 관광공사는 (1) | 동남아시아 (10) | 파견할 (16) |

**원래 HEAD**

![원래 HEAD · 317001.fid.utf8-s00036](assets/changes/argument-governor-317001-fid-utf8-s00036-original.svg)

**수정 HEAD**

![수정 HEAD · 317001.fid.utf8-s00036](assets/changes/argument-governor-317001-fid-utf8-s00036-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [1, 16]
- Penn 원본 `S` · 토큰 [1, 16]

**파견하다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:파견하다:1.1.1.1` · X=N0-이 Z=N2-에\|로 Y=N1-을 V

관광공사는은 파견할의 행위자이며 원본 NP-SBJ에 해당한다. 목적지 명사 동남아시아와의 연결을 파견하다 문형에 맞게 고친다.

</details>

**원문** 민국당은 또 선대위부의장에 김상현 장기표 최고위원, 상임고문에는 이수성 상임고문과 이기택 최고위원, 수도권 선대위원장에는 장기표 최고위원을 임명했다.

`308006.fid.utf8-s00007` · penn-train-s1724 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 민국당은 (1) | 최고위원 (12) | 임명했다 (18) |

**원래 HEAD**

![원래 HEAD · 308006.fid.utf8-s00007](assets/changes/argument-governor-308006-fid-utf8-s00007-original.svg)

**수정 HEAD**

![수정 HEAD · 308006.fid.utf8-s00007](assets/changes/argument-governor-308006-fid-utf8-s00007-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [1, 19]
- Penn 원본 `S` · 토큰 [1, 19]

**임명하다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:임명하다:1.1.1.1` · X=N0-이 Z=N2-에\|로 Y=N1-을 V

민국당은은 여러 임명 내용을 공유하는 행위자이다. 목적어 명사 최고위원이 아니라 최종 임명했다에 연결하는 것이 원본 주절과 임명하다 문형에 맞는다.

</details>

**원문** 그는 "내가 지역감정을 부추긴 것처럼 떠드는 사람들이 있으나 나는 그런 사람이 아니다"라며 "대통령이 잘못 얘기한 것을 비판한 사람을 오히려 때리는 게 민주주의냐"고 반문했다.

`307007.fid.utf8-s00038` · penn-train-s1357 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 대통령이 (17) | 그는 (1) | 얘기한 (19) |

**원래 HEAD**

![원래 HEAD · 307007.fid.utf8-s00038](assets/changes/argument-governor-307007-fid-utf8-s00038-original.svg)

**수정 HEAD**

![수정 HEAD · 307007.fid.utf8-s00038](assets/changes/argument-governor-307007-fid-utf8-s00038-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `S` · 토큰 [17, 19]
- Penn 원본 `S` · 토큰 [17, 19]

**얘기하다** · 항목·문형 있음 · 가능한 문형 6개
- `vv:얘기하다:1.1.1.1` · X=N0-이 Y=N1-을\|에대해 V
- `vv:얘기하다:1.1.2.1` · X=N0-이 Y=S것1-을\|에대해 V

대통령이는 인용된 내부 얘기한의 주어이다. 원래 문장 첫 단어 그는과의 연결은 내부 NP-SBJ·얘기하다 문형·A0에 맞지 않는다.

</details>

**원문** 통일부 당국자는 "김 총비서의 수행 인사로는 외무성 관리가 없고 지재룡 당 국제부 부부장 1 명 뿐인 점과 그의 통상적인 수행 인사 구성으로 미뤄 볼 때 북한당국이 김 총비서의 중국대사관 방문에 외교적으로 특별한 의미를 부여하지는 않은 것 같다"고 말했다.

`306007.fid.utf8-s00026` · penn-train-s954 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 구성으로 (23) | 볼 (25) | 미뤄 (24) |

**원래 HEAD**

![원래 HEAD · 306007.fid.utf8-s00026](assets/changes/argument-governor-306007-fid-utf8-s00026-original.svg)

**수정 HEAD**

![수정 HEAD · 306007.fid.utf8-s00026](assets/changes/argument-governor-306007-fid-utf8-s00026-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `VP` · 토큰 [4, 24]
- Penn 원본 `VP` · 토큰 [4, 24]

**미루다** · 항목·문형 있음 · 가능한 문형 6개
- `vv:미루다:1.1.1.1` · X=N0-이 Y=N1-을 Z=N2-로 V
- `vv:미루다:1.1.2.1` · X=N0-이 Y=N1-을 W=N3-에서 Z=N2-로 V

구성으로는 미뤄의 판단 근거 논항이다. 뒤의 보조용언 볼로 직접 옮긴 연결 대신 원본 NP-COMP가 속한 미루다의 범위를 따른다.

</details>

<a id="graph"></a>

## 9. 원본 의존그래프의 오류

원래 HEAD의 자기 지배와 순환을 원본 구구조에 근거해 해소합니다.

**변경 토큰 8개 · 변경 문장 8개**

### 자기 지배 해소

변경 토큰 **1개** · 변경 문장 1개

토큰이 자기 자신을 HEAD로 삼은 연결을 원본 구구조가 지지하는 외부 핵으로 바꿉니다.

**원문** 올브라이트 장관은 이날 상원의 한 세출소위원회 증언을 통해, 중국이 지난달 발표한 대만문제 백서에는 대만이 통일을 거부할 경우 침공에 직면할 것이라는 경고가 담긴 문맥을 보아야 한다면서, "우리가 우려하고 있는 것은 분명하지만 백서의 일부 내용은 대만의 선거 문제와 관련돼 있다"고 말했다.

`303002.fid.utf8-s00015` · penn-train-s316 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 직면할 (20) | 직면할 (20) | 것이라는 (21) |

원래 순환 · 핵 → 의존소 **직면할 (20) → 직면할 (20)**

**원래 HEAD**

![원래 HEAD · 303002.fid.utf8-s00015](assets/changes/graph-self-303002-fid-utf8-s00015-original.svg)

**수정 HEAD**

![수정 HEAD · 303002.fid.utf8-s00015](assets/changes/graph-self-303002-fid-utf8-s00015-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `VP` · 토큰 [16, 21]
- Penn 원본 `VP` · 토큰 [16, 21]

**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

**직면하다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:직면하다:1.1.1.1` · X=N0-이 Y=N1-에\|을 V

직면할의 자기 지배를 제거하고 원본 VP의 뒤따르는 것이라는에 연결한다. 것이라는는 경고가의 수식절 핵으로 남는다.

</details>

### 순환 해소

변경 토큰 **7개** · 변경 문장 7개

원래 연결의 순환을 끊되, 원본의 명사화절·수식절·명사구 내부 구조가 지지하는 범위를 유지합니다.

**원문** 스트로 장관은 망명이 기각된 사람들을 아프가니스탄으로 강제 송환하지 않고 귀국을 원할 경우, 귀국할 수 있도록 지원키로 했다고 말했다.

`302003.fid.utf8-s00052` · penn-train-s145 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 했다고 (18) | 지원키로 (17) | 말했다 (19) |

원래 순환 · 핵 → 의존소 **했다고 (18) → 지원키로 (17) → 했다고 (18)**

**원래 HEAD**

![원래 HEAD · 302003.fid.utf8-s00052](assets/changes/graph-cycle-302003-fid-utf8-s00052-original.svg)

**수정 HEAD**

![수정 HEAD · 302003.fid.utf8-s00052](assets/changes/graph-cycle-302003-fid-utf8-s00052-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>

- 통합 구구조 `VP` · 토큰 [3, 19]
- Penn 원본 `VP` · 토큰 [3, 19]

**말하다** · 항목·문형 있음 · 가능한 문형 8개
- `vv:말하다:1.1.1.1` · X=N0-이 Z=N2-에게 Y=N1-을\|에대해 V
- `vv:말하다:1.1.2.1` · X=N0-이 Z=N2-에게 Y=S1-고 V

**하다** · 항목·문형 있음 · 가능한 문형 81개
- `va:하다:1.1.1.1` · A-기는\|기야 Aaux
- `va:하다:1.1.2.1` · A-기도 Aaux

지원키로 했다고의 상호 순환을 끊고 인용 내용의 최종 술어를 말했다에 연결한다.

</details>

<a id="source-review"></a>

## 10. 사전·원본에 따른 연결 재판정

직전 미부착 사례의 HEAD와 필요한 동반 연결을 사전·Penn 원본·기존 의미역으로 판정합니다.

**변경 토큰 101개 · 변경 문장 84개**

### 부가절의 지배 범위

변경 토큰 **36개** · 변경 문장 33개

사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.

**원문** 뒤마 전 장관은 엘프 그룹의 부정사건과 관련 사기 등 혐의로 기소됐다.

`303001.fid.utf8-s00002` · penn-train-s251 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 관련 (7) | 사기 (8) | 기소됐다 (11) |

**원래 HEAD**

![원래 HEAD · 303001.fid.utf8-s00002](assets/changes/reviewed-adverbial_clause-303001-fid-utf8-s00002-original.svg)

**수정 HEAD**

![수정 HEAD · 303001.fid.utf8-s00002](assets/changes/reviewed-adverbial_clause-303001-fid-utf8-s00002-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**관련하다** · 항목·문형 있음 · 가능한 문형 2개
- `vv:관련하다:1.1.1.1` · X=N0-이 Y=N1-에 V
- `vv:관련하다:1.1.2.1` · X=N0-이 Y=N1-와 V

**기소되다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:기소되다:1.1.1.1` · X=N0-이 Y=N1-로 V

세종사전 관련하다의 -와 문형, 표준국어대사전 관련하다, Penn 원본 S 및 기소되다의 AM-ADV가 일치한다. 부정사건과 관련은 사기의 병렬·복합어가 아니라 기소 서술의 부가 범위이다.

</details>

### 명사형 부가어의 지배 범위

변경 토큰 **33개** · 변경 문장 31개

사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.

**원문** 쿠웨이트에선 이날 여성의 참정권을 인정하지 않는 현행법 개정을 요구하며 일단의 여성들이 법정에서 투쟁을 벌였다.

`309002.fid.utf8-s00021` · penn-train-s1866 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 쿠웨이트에선 (1) | 이날 (2) | 벌였다 (14) |

**원래 HEAD**

![원래 HEAD · 309002.fid.utf8-s00021](assets/changes/reviewed-oblique_scope-309002-fid-utf8-s00021-original.svg)

**수정 HEAD**

![수정 HEAD · 309002.fid.utf8-s00021](assets/changes/reviewed-oblique_scope-309002-fid-utf8-s00021-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**벌이다** · 항목·문형 있음 · 가능한 문형 6개
- `vv:벌이다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:벌이다:1.2.1.1` · X=N0-이 Y=N1-을 V

원본 S의 공통 장소 쿠웨이트에선과 요구하다·벌이다의 AM-LOC를 확인했다. 이날 대신 마지막 병렬 술어 벌였다에 연결한다.

</details>

### 대등·상관접속

변경 토큰 **23개** · 변경 문장 17개

사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.

**원문** 카다피 역시 실질적인 국가 통치자로서의 권력을 행사하고 있지만 직책은 단순히 `혁명지도자'일 뿐이다.

`303010.fid.utf8-s00030` · penn-test-s133 · test

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 있지만 (8) | 행사하고 (7) | 뿐이다 (15) |

**원래 HEAD**

![원래 HEAD · 303010.fid.utf8-s00030](assets/changes/reviewed-coordination-303010-fid-utf8-s00030-original.svg)

**수정 HEAD**

![수정 HEAD · 303010.fid.utf8-s00030](assets/changes/reviewed-coordination-303010-fid-utf8-s00030-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**있다** · 항목·문형 있음 · 가능한 문형 27개
- `va:있다:1.1.1.1` · X=N0-이 A
- `va:있다:1.10.1.1` · Y=N1-에\|에게\|이 X=N0-이 A

원본 두 S는 권력 행사와 직책의 대비이다. 첫 절의 마지막 보조용언 있지만을 마지막 명사·계사 서술 뿐이다에 연결한다. 혁명지도자 내부 계사와 주어는 보존한다.

</details>

### 실제 명사 술어

변경 토큰 **1개** · 변경 문장 1개

사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.

**원문** 99 년 미국의 온라인 소매는 360 억달러, 유럽은 35 억달러였다.

`303005.fid.utf8-s00016` · penn-train-s459 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 년 (2) | 억달러 (7) | 억달러였다 (11) |

**원래 HEAD**

![원래 HEAD · 303005.fid.utf8-s00016](assets/changes/reviewed-nominal_predication-303005-fid-utf8-s00016-original.svg)

**수정 HEAD**

![수정 HEAD · 303005.fid.utf8-s00016](assets/changes/reviewed-nominal_predication-303005-fid-utf8-s00016-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


원본의 99년은 두 병렬 명사 술어절 밖의 공통 NP-ADV이다. 마지막 계사형 명사 술어 억달러였다에 시간 부가어를 연결하며 빈 계사를 추가하지 않는다.

</details>

### 관형절과 명사 핵

변경 토큰 **3개** · 변경 문장 3개

사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.

**원문** 밀스는 93 년 경찰 모터사이클에 치여 왼쪽 무릎밑 다리를 잘라내는 아픔을 겪으면서 장애인 돕는 일에 앞장섰는데 작년 장애인들을 위한 자선 공연인 '보이스'를 매카트니가 도와주면서 두사람의 관계가 발전했다.

`316000.fid.utf8-s00033` · penn-test-s564 · test

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 공연인 (22) | 를 (26) | 보이스 (24) |

**원래 HEAD**

![원래 HEAD · 316000.fid.utf8-s00033](assets/changes/reviewed-relative_nominal-316000-fid-utf8-s00033-original.svg)

**수정 HEAD**

![수정 HEAD · 316000.fid.utf8-s00033](assets/changes/reviewed-relative_nominal-316000-fid-utf8-s00033-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**돕다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:돕다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:돕다:1.1.2.1` · X=N0-이 Z=N2-와 서로 Y=N1-을 V

원본 NP-OBJ 내부의 자선 공연인 관형 서술은 보이스를 한정한다. 분리된 목적격 조사 를이 아니라 실제 명사 핵 보이스에 연결한다. 조사와 인용부호의 기존 연결은 보존한다.

</details>

### 범위 표현

변경 토큰 **1개** · 변경 문장 1개

사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.

**원문** 양국 수교협상의 북한측 수석대표는 지난 91 년 1 월에 시작된 제 1 회 회담부터 제 6 회 회담까지는 전인철 당시 외무성 부상이, 이후 회담이 결렬된 92 년 11 월 제 8 차 회담까지는 리삼로(이삼로) 대사가 맡았었다.

`309004.fid.utf8-s00003` · penn-train-s1897 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 회담부터 (14) | 부상이 (22) | 회담까지는 (18) |

**원래 HEAD**

![원래 HEAD · 309004.fid.utf8-s00003](assets/changes/reviewed-range_expression-309004-fid-utf8-s00003-original.svg)

**수정 HEAD**

![수정 HEAD · 309004.fid.utf8-s00003](assets/changes/reviewed-range_expression-309004-fid-utf8-s00003-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**맡다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:맡다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:맡다:2.1.1.1` · X=N0-이 Npr1-을 V

원본의 제1회 회담부터와 제6회 회담까지는은 하나의 시간 범위를 이룬다. 시작점 회담부터를 종점 회담까지는에 연결하고 원본의 관형절 시작된은 보존한다.

</details>

### 인명·직함·약칭

변경 토큰 **3개** · 변경 문장 1개

사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.

**원문** 한국을 비롯해 금융 위기를 겪은 아시아 5 개국은 올해 확고한 경제 회복세를 보이며 내년에도 그 추세가 유지될 것이라고 휴버트 나이스 전 국제통화기금(IMF) 아시아, 태평양국장이 16 일 전망했다.

`316009.fid.utf8-s00001` · penn-dev-s263 · dev

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 전 (21) | 국제통화기금 (22) | 태평양국장이 (28) |

**원래 HEAD**

![원래 HEAD · 316009.fid.utf8-s00001](assets/changes/reviewed-name_scope-316009-fid-utf8-s00001-original.svg)

**수정 HEAD**

![수정 HEAD · 316009.fid.utf8-s00001](assets/changes/reviewed-name_scope-316009-fid-utf8-s00001-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**전망하다** · 항목·문형 있음 · 가능한 문형 2개
- `vv:전망하다:1.1.1.1` · X=N0-이 Y=N1-을 ADV V
- `vv:전망하다:1.1.2.1` · X=N0-이 Y=S1-다고 V

전은 기관 자체가 아니라 과거의 직함을 한정한다. 태평양국장이에 관형 한정을 연결한다.

</details>

### 원본 보존 생략절

변경 토큰 **1개** · 변경 문장 1개

사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.

**원문** 그는 북한의 현 정부를 "구세대와 신세대 지도자들의 조화가 잘된 정부"로, 정치체제에 대해서는 "내용적으로는 1 인 독재체제이나 구조상으로는 집단지도 또는 집체적 지도정치로 볼 수 있다"고 말했다.

`320005.fid.utf8-s00040` · penn-train-s3725 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 정부를 (4) | 정부 (11) | 고 (31) |

**원래 HEAD**

![원래 HEAD · 320005.fid.utf8-s00040](assets/changes/reviewed-gapping_preserved_source-320005-fid-utf8-s00040-original.svg)

**수정 HEAD**

![수정 HEAD · 320005.fid.utf8-s00040](assets/changes/reviewed-gapping_preserved_source-320005-fid-utf8-s00040-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**말하다** · 항목·문형 있음 · 가능한 문형 8개
- `vv:말하다:1.1.1.1` · X=N0-이 Z=N2-에게 Y=N1-을\|에대해 V
- `vv:말하다:1.1.2.1` · X=N0-이 Z=N2-에게 Y=S1-고 V

원본 첫 생략절의 목적어 대표를 마지막 인용 구성의 핵 고에 연결한다. 뒤 절 내부 논항 정치체제에를 지배소로 삼지 않는다.

</details>

<a id="detached-marker"></a>

## 11. 분리 표지의 중개 구조

서술 보어·명칭 표지를 거치는 연결과 일반 격조사를 사전·원본에 따라 구별합니다.

**변경 토큰 45개 · 변경 문장 40개**

### 명사 이차 서술의 로·으로

변경 토큰 **30개** · 변경 문장 30개

외부 핵 → 표지 → 내용 핵으로 연결하며 일반 격조사와 원본의 내부 관계는 구별합니다.

**원문** 많은 공화당원들은 아직도 매케인을 조직에서 이탈한 `이단자'로 보고 있기 때문이다.

`302002.fid.utf8-s00029` · penn-train-s82 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 로 (10) | 이단자 (8) | 보고 (11) |

**원래 HEAD**

![원래 HEAD · 302002.fid.utf8-s00029](assets/changes/marker-nominal_predication-302002-fid-utf8-s00029-original.svg)

**수정 HEAD**

![수정 HEAD · 302002.fid.utf8-s00029](assets/changes/marker-nominal_predication-302002-fid-utf8-s00029-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**보다** · 항목·문형 있음 · 가능한 문형 39개
- `vv:보다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:보다:1.10.1.1` · X=N0-이 Y=N1-을 V

보다의 X=N0-이 Y=N1-을 Z=N2-로 문형과 FNS 자리, 원본 NP-OBJ 매케인을·NP-COMP 이단자로, 기존 po.02 주석을 대조했다. 평가되는 대상은 매케인이므로 로가 이차 서술을 중개한다.

</details>

### 명칭·자격 수식의 분리 표지

변경 토큰 **11개** · 변경 문장 6개

외부 핵 → 표지 → 내용 핵으로 연결하며 일반 격조사와 원본의 내부 관계는 구별합니다.

**원문** 선데이 타임스에 따르면, 이들 주인공은 DC 코믹스의 한 부서가 제작한 "권위"(Authority)란 제목의 만화를 통해 내달 독자들에게 첫 선을 보이게 된다.

`308004.fid.utf8-s00050` · penn-train-s1655 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 권위 (13) | 제목의 (19) | 란 (18) |
| 란 (18) | 권위 (13) | 제목의 (19) |

**원래 HEAD**

![원래 HEAD · 308004.fid.utf8-s00050](assets/changes/marker-name_or_nominal_modifier-308004-fid-utf8-s00050-original.svg)

**수정 HEAD**

![수정 HEAD · 308004.fid.utf8-s00050](assets/changes/marker-name_or_nominal_modifier-308004-fid-utf8-s00050-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


원본의 명칭·설명 명사구와 후행 명사를 대조했다. 괄호 풀이가 사이에 있어도 뒤 표지가 앞 명칭을 중개한다.

</details>

### 분리 표지의 인용 내용

변경 토큰 **2개** · 변경 문장 2개

외부 핵 → 표지 → 내용 핵으로 연결하며 일반 격조사와 원본의 내부 관계는 구별합니다.

**원문** 대만 신문들은 "리 원장이 특정 후보 지지를 선언할 경우 적어도 3-7 퍼센트의 유권자 표를 끌어올 수 있을 것"으로 보고 있다.

`306006.fid.utf8-s00005` · penn-train-s880 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 으로 (21) | 것 (19) | 보고 (22) |

**원래 HEAD**

![원래 HEAD · 306006.fid.utf8-s00005](assets/changes/marker-quoted_content-306006-fid-utf8-s00005-original.svg)

**수정 HEAD**

![수정 HEAD · 306006.fid.utf8-s00005](assets/changes/marker-quoted_content-306006-fid-utf8-s00005-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**보다** · 항목·문형 있음 · 가능한 문형 39개
- `vv:보다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:보다:1.10.1.1` · X=N0-이 Y=N1-을 V

인용 범위 안에 리 원장이와 특정 후보 지지·표를 끌어올 수 있을 것이라는 독립 내용이 있다. 보다의 S것-로 문형과 원본 절을 대조해 로가 매개하는 내용절 ccomp로 판정하고 외부 신문들을 하위 주어의 통제자로 만들지 않는다.

</details>

### 범주명 결과의 분리 표지

변경 토큰 **1개** · 변경 문장 1개

외부 핵 → 표지 → 내용 핵으로 연결하며 일반 격조사와 원본의 내부 관계는 구별합니다.

**원문** 모건스탠리 증권 서울지점은 3 일 모건스탠리 딘위터 증권이 지난 2 일자 '아시아 태평양 투자 보고서'에서 삼성전자와 현대전자의 투자등급을 '실적호전(Outperform)'에서 '적극 매수(Strong buy)'로 높였다고 밝혔다.

`303006.fid.utf8-s00002` · penn-train-s485 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 로 (37) | buy (34) | 높였다고 (38) |

**원래 HEAD**

![원래 HEAD · 303006.fid.utf8-s00002](assets/changes/marker-category_result-303006-fid-utf8-s00002-original.svg)

**수정 HEAD**

![수정 HEAD · 303006.fid.utf8-s00002](assets/changes/marker-category_result-303006-fid-utf8-s00002-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**높이다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:높이다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:높이다:1.2.1.1` · X=N0-이 Y=N1-을 V

적극 매수는 투자등급의 새 범주명이다. 원본 NP-ADV와 기존 목적지·결과 범위를 보존해 외부 obl을 유지하고 표지가 범주명 내용을 nmod로 취한다. 수치·비율의 일반 변화량과 구별한다.

</details>

### 원본 보존 생략절의 분리 표지

변경 토큰 **1개** · 변경 문장 1개

외부 핵 → 표지 → 내용 핵으로 연결하며 일반 격조사와 원본의 내부 관계는 구별합니다.

**원문** 그는 북한의 현 정부를 "구세대와 신세대 지도자들의 조화가 잘된 정부"로, 정치체제에 대해서는 "내용적으로는 1 인 독재체제이나 구조상으로는 집단지도 또는 집체적 지도정치로 볼 수 있다"고 말했다.

`320005.fid.utf8-s00040` · penn-train-s3725 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 로 (13) | 정부 (11) | 정부를 (4) |

**원래 HEAD**

![원래 HEAD · 320005.fid.utf8-s00040](assets/changes/marker-source_preserved_gapping-320005-fid-utf8-s00040-original.svg)

**수정 HEAD**

![수정 HEAD · 320005.fid.utf8-s00040](assets/changes/marker-source_preserved_gapping-320005-fid-utf8-s00040-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


사용자 확정 원본 보존 문장이다. 원본의 목적어 정부를과 명사 보충어 정부로를 유지한다. 생략절 대표 정부를 아래 로를 orphan으로 두고 로→정부는 xcomp로 연결한다. 구구조·문법 기능·계층을 바꾸거나 빈 술어를 추가하지 않는다.

</details>

<a id="klue-transfer"></a>

## 12. 공통 구성 기준의 Penn 적용

앞 제목·분리 계사·실제 공유 술어·첫의 의미적 수식 범위를 사전·Penn 원본에서 개별 확인합니다.

**변경 토큰 174개 · 변경 문장 71개**

### 앞 제목과 부제

변경 토큰 **13개** · 변경 문장 7개

KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.

**원문** 또 서강대 이상우 (정치외교학) 교수는 '북한의 대남전략 : 불변요소와 가변요소'라는 연구논문에서 "북한의 현 대남전략은 북한을 지키고 한국내에서 투쟁을 전개하여 승리하자는 것"이라고 분석했다.

`320005.fid.utf8-s00041` · penn-train-s3726 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 대남전략 (10) | 가변요소 (13) | 라는 (15) |

**원래 HEAD**

![원래 HEAD · 320005.fid.utf8-s00041](assets/changes/transfer-title_subtitle-320005-fid-utf8-s00041-original.svg)

**수정 HEAD**

![수정 HEAD · 320005.fid.utf8-s00041](assets/changes/transfer-title_subtitle-320005-fid-utf8-s00041-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


원본 명사구와 실제 서명을 대조하여 앞 주제목을 전체 제목의 핵으로 삼고 뒤 부제는 appos로 연결한다. 제목 내 실제 병렬·수식은 보존한다.

</details>

### 전체 제목의 짝 부호

변경 토큰 **14개** · 변경 문장 7개

KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.

**원문** 또 서강대 이상우 (정치외교학) 교수는 '북한의 대남전략 : 불변요소와 가변요소'라는 연구논문에서 "북한의 현 대남전략은 북한을 지키고 한국내에서 투쟁을 전개하여 승리하자는 것"이라고 분석했다.

`320005.fid.utf8-s00041` · penn-train-s3726 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| ' (8) | 가변요소 (13) | 대남전략 (10) |

**원래 HEAD**

![원래 HEAD · 320005.fid.utf8-s00041](assets/changes/transfer-title_delimiters-320005-fid-utf8-s00041-original.svg)

**수정 HEAD**

![수정 HEAD · 320005.fid.utf8-s00041](assets/changes/transfer-title_delimiters-320005-fid-utf8-s00041-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


짝 인용부호는 전체 제목의 새 핵인 앞 주제목에 함께 연결한다. 내부 콜론·대시는 부제를 여는 현재 연결을 보존한다.

</details>

### 제목 전체의 수식과 격

변경 토큰 **3개** · 변경 문장 3개

KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.

**원문** 영국 BBC 방송이 처음 입수한 이 매카시 보고서는 9 일 가디언을 통해 처음 폭로됐으며, 보고서에 관한 자세한 내용이 오는 12 일 BBC의 특별 프로그램을 통해 `전쟁터의 나토-윤리전'이라는 제목으로 방영될 계획이다.

`310007.fid.utf8-s00037` · penn-train-s2574 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 전쟁터의 (28) | 윤리전 (31) | 나토 (29) |

**원래 HEAD**

![원래 HEAD · 310007.fid.utf8-s00037](assets/changes/transfer-title_external_dependents-310007-fid-utf8-s00037-original.svg)

**수정 HEAD**

![수정 HEAD · 310007.fid.utf8-s00037](assets/changes/transfer-title_external_dependents-310007-fid-utf8-s00037-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


앞 주제목의 원래 수식 또는 제목 전체의 격표지를 새 제목 핵에 연결하고 부제 내부 수식은 그대로 둔다.

</details>

### 분리 계사 기능핵

변경 토큰 **9개** · 변경 문장 9개

KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.

**원문** 카다피 역시 실질적인 국가 통치자로서의 권력을 행사하고 있지만 직책은 단순히 `혁명지도자'일 뿐이다.

`303010.fid.utf8-s00030` · penn-test-s133 · test

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 일 (14) | 혁명지도자 (12) | 뿐이다 (15) |

**원래 HEAD**

![원래 HEAD · 303010.fid.utf8-s00030](assets/changes/transfer-split_copula_head-303010-fid-utf8-s00030-original.svg)

**수정 HEAD**

![수정 HEAD · 303010.fid.utf8-s00030](assets/changes/transfer-split_copula_head-303010-fid-utf8-s00030-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

native CO와 세종 va:이다 문형·표준국어대사전 서술격 조사를 대조한다. 분리 계사를 기능핵으로 승격하고 명사 서술부의 외부 절 관계를 계사가 이어받는다.

</details>

### 계사 내부 명사 서술

변경 토큰 **10개** · 변경 문장 10개

KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.

**원문** 카다피 역시 실질적인 국가 통치자로서의 권력을 행사하고 있지만 직책은 단순히 `혁명지도자'일 뿐이다.

`303010.fid.utf8-s00030` · penn-test-s133 · test

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 혁명지도자 (12) | 혁명지도자 (12) | 일 (14) |

**원래 HEAD**

![원래 HEAD · 303010.fid.utf8-s00030](assets/changes/transfer-copular_complement-303010-fid-utf8-s00030-original.svg)

**수정 HEAD**

![수정 HEAD · 303010.fid.utf8-s00030](assets/changes/transfer-copular_complement-303010-fid-utf8-s00030-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

KLUE 챗의 최신 사용자 지시에 따라 계사 기능핵이 취하는 명사 서술 성분의 내부 연결에 cop를 사용한다. 인용 기능핵의 ccomp와 구별한다.

</details>

### 실제 공유 술어의 논항

변경 토큰 **123개** · 변경 문장 52개

KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.

**원문** 이 중 현대가 858 대, 대우가 642 대를 팔았다.

`303000.fid.utf8-s00051` · penn-test-s94 · test

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 현대가 (3) | 대 (5) | 팔았다 (10) |

**원래 HEAD**

![원래 HEAD · 303000.fid.utf8-s00051](assets/changes/transfer-shared_overt_predicate-303000-fid-utf8-s00051-original.svg)

**수정 HEAD**

![수정 HEAD · 303000.fid.utf8-s00051](assets/changes/transfer-shared_overt_predicate-303000-fid-utf8-s00051-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**팔다** · 항목·문형 있음 · 가능한 문형 12개
- `vv:팔다:1.1.1.1` · X=N0-이 Z=N2-에\|에게 Y=N1-을 W=N3-에 V
- `vv:팔다:1.2.1.1` · X=N0-이 Z=N2-에\|에게 Y=N1-을 W=N3-에 V

사전의 실제 술어와 원본 대응 논항·기존 의미역 범위를 대조해 표면에 나타난 공유 술어에 직접 연결한다. 명사 논항을 경유하는 연결을 해소하되 실제 명사구 병렬과 내포절 구조는 보존한다.

</details>

### 첫의 의미적 수식 범위

변경 토큰 **1개** · 변경 문장 1개

KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.

**원문** 유럽 4 개국 순방길에 오른 김대중 대통령은 3 일 새벽(한국시간) 첫 방문국인 이탈리아 로마의 대통령궁에서 카를로 아첼리오 참피 대통령과 정상회담을 갖고 중소기업 분야에서 양국이 전략적 제휴를 하기로 했다.

`303001.fid.utf8-s00022` · penn-train-s271 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 첫 (14) | 대통령궁에서 (18) | 방문국인 (15) |

**원래 HEAD**

![원래 HEAD · 303001.fid.utf8-s00022](assets/changes/transfer-first_scope-303001-fid-utf8-s00022-original.svg)

**수정 HEAD**

![수정 HEAD · 303001.fid.utf8-s00022](assets/changes/transfer-first_scope-303001-fid-utf8-s00022-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

첫 방문국인 이탈리아에서 첫은 방문국인에 종속된다. 대통령궁의 수식과 구별하며 기존 표지·형태·토큰은 그대로 둔다.

</details>

### 병렬 인용의 외부 연결

변경 토큰 **1개** · 변경 문장 1개

KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.

**원문** 최공보관은 "따지자면 중국측에 문제가 있는 것"이라며 "우리는 우리국익을 지키는 데 최선을 다하면 되는 것"이라고 말했다.

`320003.fid.utf8-s00008` · penn-train-s3596 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 이라며 (9) | 것 (7) | 이라고 (20) |

**원래 HEAD**

![원래 HEAD · 320003.fid.utf8-s00008](assets/changes/transfer-quotation_scope-320003-fid-utf8-s00008-original.svg)

**수정 HEAD**

![수정 HEAD · 320003.fid.utf8-s00008](assets/changes/transfer-quotation_scope-320003-fid-utf8-s00008-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**말하다** · 항목·문형 있음 · 가능한 문형 8개
- `vv:말하다:1.1.1.1` · X=N0-이 Z=N2-에게 Y=N1-을\|에대해 V
- `vv:말하다:1.1.2.1` · X=N0-이 Z=N2-에게 Y=S1-고 V

**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

말하다의 세종 내용절 문형과 표준국어대사전, 원본 S-COMP 아래 두 인용 S를 대조했다. 이라며는 순수 계사가 아니라 앞 인용 내용의 연결 표지이다. 뒤 내용 핵 것에 cop로 종속시키지 않고 마지막 인용 대표 이라고에 conj로 연결한다. 말하다→이라고→것 및 첫 내부 내용 것→이라며의 기존 기능핵 방향과 부호·논항을 유지한다.

</details>

<a id="detached-function"></a>

## 13. 분리 형식형태소와 대응 논항

문장부호 뒤의 일반 조사·격기능 지표를 대표 핵으로 두고 체언과의 case 및 외부 문법 기능을 구별합니다.

**변경 토큰 1,525개 · 변경 문장 683개**

### 분리 조사의 외부 관계

변경 토큰 **757개** · 변경 문장 652개

사전·Penn 원본·기존 의미역과 대조한 분리 지표 및 대응 항 판정입니다.

**원문** 그리스가 9 일 유럽연합(EU)의 단일통화인 유로 가맹을 신청했다.

`310004.fid.utf8-s00001` · penn-train-s2373 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 의 (8) | 유럽연합 (4) | 단일통화인 (9) |

**원래 HEAD**

![원래 HEAD · 310004.fid.utf8-s00001](assets/changes/detached-case_marker_head-310004-fid-utf8-s00001-original.svg)

**수정 HEAD**

![수정 HEAD · 310004.fid.utf8-s00001](assets/changes/detached-case_marker_head-310004-fid-utf8-s00001-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

문장부호 뒤의 분리 조사·격기능 지표가 체언을 지배한다. 체언의 기존 외부 문법 기능과 지배소는 분리 지표가 이어받으며 다른 내부 수식은 보존한다.

</details>

### 조사가 지배하는 체언

변경 토큰 **732개** · 변경 문장 634개

사전·Penn 원본·기존 의미역과 대조한 분리 지표 및 대응 항 판정입니다.

**원문** 그리스가 9 일 유럽연합(EU)의 단일통화인 유로 가맹을 신청했다.

`310004.fid.utf8-s00001` · penn-train-s2373 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 유럽연합 (4) | 단일통화인 (9) | 의 (8) |

**원래 HEAD**

![원래 HEAD · 310004.fid.utf8-s00001](assets/changes/detached-case_content-310004-fid-utf8-s00001-original.svg)

**수정 HEAD**

![수정 HEAD · 310004.fid.utf8-s00001](assets/changes/detached-case_content-310004-fid-utf8-s00001-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**이다** · 항목·문형 있음 · 가능한 문형 26개
- `va:이다:1.1.1.1` · X=N0-이 Y=N1 A
- `va:이다:1.2.1.1` · X=N0-이 Y=N1 A

새 기준에 따라 분리 조사·격기능 지표에서 그 체언 핵으로 향하는 내부 연결에 case를 부착한다. native 형태소·품사와 문장부호 범위는 보존한다.

</details>

### 기존 기능핵 내부 case

변경 토큰 **32개** · 변경 문장 32개

사전·Penn 원본·기존 의미역과 대조한 분리 지표 및 대응 항 판정입니다.

**원문** 많은 공화당원들은 아직도 매케인을 조직에서 이탈한 `이단자'로 보고 있기 때문이다.

`302002.fid.utf8-s00029` · penn-train-s82 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 이단자 (8) | 보고 (11) | 로 (10) |

**원래 HEAD**

![원래 HEAD · 302002.fid.utf8-s00029](assets/changes/detached-existing_case_content-302002-fid-utf8-s00029-original.svg)

**수정 HEAD**

![수정 HEAD · 302002.fid.utf8-s00029](assets/changes/detached-existing_case_content-302002-fid-utf8-s00029-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**보다** · 항목·문형 있음 · 가능한 문형 39개
- `vv:보다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:보다:1.10.1.1` · X=N0-이 Y=N1-을 V

이미 외부 핵→분리 로/으로→체언인 방향을 유지한다. 내부 체언 간선만 case로 바꾸고 외부 xcomp/ccomp/obl 및 원본 보존 생략절의 orphan은 보존한다.

</details>

### 뒤 대응 항과 공유 술어

변경 토큰 **4개** · 변경 문장 2개

사전·Penn 원본·기존 의미역과 대조한 분리 지표 및 대응 항 판정입니다.

**원문** 실험에 참가한 사람들중 하루 20-190의 비타민 C 보충제를 복용한 사람들은 관상동맥 벽의 두께가 비복용자의 평균 1.2 배, 480을 복용한 사람들은 2.1 배가 각각 두꺼워졌다.

`320001.fid.utf8-s00018` · penn-train-s3511 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 사람들은 (10) | 배 (17) | 두꺼워졌다 (25) |

**원래 HEAD**

![원래 HEAD · 320001.fid.utf8-s00018](assets/changes/detached-shared_counterpart-320001-fid-utf8-s00018-original.svg)

**수정 HEAD**

![수정 HEAD · 320001.fid.utf8-s00018](assets/changes/detached-shared_counterpart-320001-fid-utf8-s00018-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**두꺼워지다** · 술어 항목 없음 · 가능한 문형 0개

**두껍다** · 항목·문형 있음 · 가능한 문형 4개
- `va:두껍다:1.1.1.1` · X=N0-이 A
- `va:두껍다:1.2.1.1` · X=N0-이 A

**지다** · 항목·문형 있음 · 가능한 문형 15개
- `vv:지다:1.1.1.1` · X=N0-이 V
- `vv:지다:1.2.1.1` · X=N0-이 V

두껍다의 세종 문형을 먼저 확인하고 Penn 원본의 NP-SBJ 두께가와 NP-ADV 배, 뒤 사람들은·2.1 배가 및 표면 술어 두꺼워졌다를 대조했다. 동일 술어의 원본 주어·정도 부가어를 직접 연결하며 두께나 술어를 새로 복원하지 않는다.

</details>

<a id="coordination-star"></a>

## 14. 마지막 접속항 직접 연결

앞선 접속항을 마지막 접속항의 현재 핵에 직접 연결하며 쉼표는 바로 뒤 접속항을 따른다.

**변경 토큰 819개 · 변경 문장 543개**

### 접속항의 직접 conj 연결

변경 토큰 **819개** · 변경 문장 543개

중간 접속항을 우회하여 마지막 핵에 직접 연결한다. 논항·수식과 문장부호는 보존한다.

**원문** 법무장관 및 재무, 공보장관은 유임됐다.

`302005.fid.utf8-s00004` · penn-train-s224 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 법무장관 (1) | 재무 (3) | 공보장관은 (5) |

**원래 HEAD**

![원래 HEAD · 302005.fid.utf8-s00004](assets/changes/coordination-star-302005-fid-utf8-s00004-original.svg)

**수정 HEAD**

![수정 HEAD · 302005.fid.utf8-s00004](assets/changes/coordination-star-302005-fid-utf8-s00004-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**유임되다** · 항목·문형 있음 · 가능한 문형 2개
- `vv:유임되다:1.1.1.1` · X=N0-이 V
- `vv:유임되다:1.1.2.1` · X=N0-이 Y=N1-에\|로 V

사용자 확정 접속 기준에 따라 기존 conj 사슬의 마지막 접속항에 직접 연결한다. 접속항 내부 논항·수식, 외부 지배소와 원본 구구조는 유지한다.

</details>

<a id="name-parenthetical"></a>

## 15. 개체명과 괄호 설명

개체명 첫 성분과 선행 표현의 핵을 구별하여 이름·직함·약칭을 연결한다.

**변경 토큰 2,741개 · 변경 문장 1,187개**

### 개체명의 첫 성분 대표

변경 토큰 **477개** · 변경 문장 406개

실제 이름·설명 범위와 원본 문맥을 대조한 판정이다.

**원문** 한보철강이 이번주중에 미국 네이버스 컨소시엄에 팔릴 전망이다.

`306007.fid.utf8-s00028` · penn-train-s956 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 네이버스 (4) | 컨소시엄에 (5) | 팔릴 (6) |

**원래 HEAD**

![원래 HEAD · 306007.fid.utf8-s00028](assets/changes/nameparen-entity_representative-306007-fid-utf8-s00028-original.svg)

**수정 HEAD**

![수정 HEAD · 306007.fid.utf8-s00028](assets/changes/nameparen-entity_representative-306007-fid-utf8-s00028-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**팔리다** · 항목·문형 있음 · 가능한 문형 5개
- `vv:팔리다:1.1.1.1` · X=N0-이 Y=N1-에게\|에 Z=N2-에 V
- `vv:팔리다:1.2.1.1` · X=N0-이 Y=N1-에게\|에 Z=N2-에 V

원본의 한 개체명 범위를 첫 성분의 기술적 핵과 내부 flat으로 표현한다. 국가·기관 소속 및 직함은 명칭 내부와 구별하고 외부 문법 기능을 유지한다.

</details>

### 개체명 내부 flat

변경 토큰 **1,293개** · 변경 문장 918개

실제 이름·설명 범위와 원본 문맥을 대조한 판정이다.

**원문** 너멀 앤드루스 UNEP 아태국장은 금주 초 약 1 천 200 군데의 산불이 수마트라와 보르네오의 칼리만탄에서 발견됐다고 말하고 이들 지역의 오염은 건강에 위험한 수준인 오염기준지수(PSI) 300을 넘었다고 지적했다.

`310011.fid.utf8-s00002` · penn-train-s2649 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 앤드루스 (2) | 아태국장은 (4) | 너멀 (1) |

**원래 HEAD**

![원래 HEAD · 310011.fid.utf8-s00002](assets/changes/nameparen-entity_internal-310011-fid-utf8-s00002-original.svg)

**수정 HEAD**

![수정 HEAD · 310011.fid.utf8-s00002](assets/changes/nameparen-entity_internal-310011-fid-utf8-s00002-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**지적하다** · 항목·문형 있음 · 가능한 문형 3개
- `vv:지적하다:1.1.1.1` · X=N0-이 Y=N1-을 Z=N2-로 V
- `vv:지적하다:1.1.2.1` · X=N0-이 Y=S1-고 V

원본의 한 개체명 범위를 첫 성분의 기술적 핵과 내부 flat으로 표현한다. 국가·기관 소속 및 직함은 명칭 내부와 구별하고 외부 문법 기능을 유지한다.

</details>

### 개체명 전체의 의존소

변경 토큰 **511개** · 변경 문장 239개

실제 이름·설명 범위와 원본 문맥을 대조한 판정이다.

**원문** 한보철강이 이번주중에 미국 네이버스 컨소시엄에 팔릴 전망이다.

`306007.fid.utf8-s00028` · penn-train-s956 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 미국 (3) | 컨소시엄에 (5) | 네이버스 (4) |

**원래 HEAD**

![원래 HEAD · 306007.fid.utf8-s00028](assets/changes/nameparen-entity_dependent-306007-fid-utf8-s00028-original.svg)

**수정 HEAD**

![수정 HEAD · 306007.fid.utf8-s00028](assets/changes/nameparen-entity_dependent-306007-fid-utf8-s00028-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**팔리다** · 항목·문형 있음 · 가능한 문형 5개
- `vv:팔리다:1.1.1.1` · X=N0-이 Y=N1-에게\|에 Z=N2-에 V
- `vv:팔리다:1.2.1.1` · X=N0-이 Y=N1-에게\|에 Z=N2-에 V

원본의 한 개체명 범위를 첫 성분의 기술적 핵과 내부 flat으로 표현한다. 국가·기관 소속 및 직함은 명칭 내부와 구별하고 외부 문법 기능을 유지한다.

</details>

### 선행 표현의 괄호 설명

변경 토큰 **451개** · 변경 문장 375개

실제 이름·설명 범위와 원본 문맥을 대조한 판정이다.

**원문** 너멀 앤드루스 UNEP 아태국장은 금주 초 약 1 천 200 군데의 산불이 수마트라와 보르네오의 칼리만탄에서 발견됐다고 말하고 이들 지역의 오염은 건강에 위험한 수준인 오염기준지수(PSI) 300을 넘었다고 지적했다.

`310011.fid.utf8-s00002` · penn-train-s2649 · train

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| PSI (26) | 300을 (28) | 오염기준지수 (24) |

**원래 HEAD**

![원래 HEAD · 310011.fid.utf8-s00002](assets/changes/nameparen-parenthetical_content-310011-fid-utf8-s00002-original.svg)

**수정 HEAD**

![수정 HEAD · 310011.fid.utf8-s00002](assets/changes/nameparen-parenthetical_content-310011-fid-utf8-s00002-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**넘다** · 항목·문형 있음 · 가능한 문형 12개
- `vv:넘다:1.1.1.1` · X=N0-이 Y=N1-을 V
- `vv:넘다:1.2.1.1` · X=N0-이 Y=N1-을 V

원본에서 확인한 괄호 안 명사 설명·약칭을 바로 앞 표현의 실제 핵에 연결한다. 괄호 내부 핵과 짝 부호, 외부 논항 기능을 구별한다.

</details>

### 선행 표현의 외부 기능

변경 토큰 **3개** · 변경 문장 2개

실제 이름·설명 범위와 원본 문맥을 대조한 판정이다.

**원문** 중국은 뇌물수수 혐의 등으로 사형이 선고됐던 후창칭(호장청) 장시(강서)성 전 부성장을 8 일 처형했다고 관영 신화 통신이 보도했다.

`308009.fid.utf8-s00025` · penn-dev-s139 · dev

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 장시 (11) | 강서 (13) | 부성장을 (17) |

**원래 HEAD**

![원래 HEAD · 308009.fid.utf8-s00025](assets/changes/nameparen-parenthetical_antecedent-308009-fid-utf8-s00025-original.svg)

**수정 HEAD**

![수정 HEAD · 308009.fid.utf8-s00025](assets/changes/nameparen-parenthetical_antecedent-308009-fid-utf8-s00025-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**처형하다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:처형하다:1.1.1.1` · X=N0-이 Y=N1-을 V

원본에서 확인한 괄호 안 명사 설명·약칭을 바로 앞 표현의 실제 핵에 연결한다. 괄호 내부 핵과 짝 부호, 외부 논항 기능을 구별한다.

</details>

### 설명 구성의 외부 연결

변경 토큰 **6개** · 변경 문장 2개

실제 이름·설명 범위와 원본 문맥을 대조한 판정이다.

**원문** 중국은 뇌물수수 혐의 등으로 사형이 선고됐던 후창칭(호장청) 장시(강서)성 전 부성장을 8 일 처형했다고 관영 신화 통신이 보도했다.

`308009.fid.utf8-s00025` · penn-dev-s139 · dev

| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |
| --- | --- | --- |
| 성 (15) | 강서 (13) | 장시 (11) |

**원래 HEAD**

![원래 HEAD · 308009.fid.utf8-s00025](assets/changes/nameparen-parenthetical_external-308009-fid-utf8-s00025-original.svg)

**수정 HEAD**

![수정 HEAD · 308009.fid.utf8-s00025](assets/changes/nameparen-parenthetical_external-308009-fid-utf8-s00025-revised.svg)

<details>
<summary>원본 구구조·사전 근거</summary>


**처형하다** · 항목·문형 있음 · 가능한 문형 1개
- `vv:처형하다:1.1.1.1` · X=N0-이 Y=N1-을 V

원본에서 확인한 괄호 안 명사 설명·약칭을 바로 앞 표현의 실제 핵에 연결한다. 괄호 내부 핵과 짝 부호, 외부 논항 기능을 구별한다.

</details>
