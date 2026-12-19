# 마지막 113건의 HEAD·DEPREL 판정

미부착 113건 모두를 판정하여 현재 미부착은 **0건**입니다. 이 중 HEAD 수정은 99건이고 나머지 14건은 기존 HEAD를 유지했습니다. 연결의 일관성을 위해 동반 34건도 수정했으며, 이 중 HEAD 수정은 30건입니다. 총 147개 토큰의 판정·변경을 각각 기록했습니다.

먼저 세종사전의 술어와 가능한 문형을 확인하고, 표준국어대사전의 실제 항목·품사·문법 정보, Penn 원본의 범위·문법 기능·공백, 수정 PropBank의 기존 주석을 대조했습니다. 사전 어의의 유일 확정과 구문 관계 판정을 구별했습니다. 문형 후보를 단일 정답 어의로 간주하거나 의미역 번호를 DEPREL로 자동 치환하지 않았습니다.

원래 10열은 그대로이고 수정 HEAD는 11열, 해당 HEAD의 관계표지는 12열에 기록했습니다. 기존 11열 자료층에도 같은 HEAD를 반영했습니다. 표면 토큰·형태소·품사·ID·split·원본 구구조·기존 의미역은 보존했습니다. 빈 노드나 PropBank 주석을 추가하지 않았습니다. HEAD 수정 전 단계의 보존 검사는 해당 시점의 기록으로 유지합니다.

## 유형별 판정

| 유형 | 최초 미부착 |
| --- | ---: |
| 부가절의 지배 범위 | 33 |
| 원본의 술어 생략 | 16 |
| 대등·상관접속 | 17 |
| 명사형 부가어의 지배 범위 | 33 |
| 실제 명사 술어 | 6 |
| 관형절과 명사 핵 | 4 |
| 범위 표현 | 1 |
| 인명·직함·약칭 | 1 |
| 원본 보존 생략절 | 1 |
| 인용 내용의 병렬 | 1 |

| 부착 표지 | 최초 미부착 대상 |
| --- | ---: |
| `advcl` | 35 |
| `orphan` | 17 |
| `conj` | 16 |
| `obl` | 38 |
| `acl` | 3 |
| `nmod` | 1 |
| `cc` | 1 |
| `acl:relcl` | 1 |
| `flat` | 1 |

## 적용 기준

- **부가절·명사형 부가어:** 절이면 advcl, 시간·장소·근거 등의 명사형 범위이면 obl을 사용합니다. 인접한 다른 부가어나 명사를 기계적으로 핵으로 삼지 않고 원본의 선택·부가 범위를 확인합니다. 공통 범위는 마지막 접속항의 현재 핵에 연결하고 국소 범위는 해당 서술에 둡니다.
- **생략절:** 원본에서 술어가 비어 있고 핵심 논항이 남은 경우 명시된 주어, 주어가 없으면 명시된 목적어를 절의 대표로 승격합니다. 병렬 대표는 conj, 그 아래 직접 남은 다른 논항·부가어는 orphan으로 구별하며 내부 명사구 관계는 유지합니다. 실제 명사 술어는 생략절과 구별합니다. 출력에 빈 술어를 만들지 않습니다.
- **대등접속과 인용:** 마지막 접속항의 핵을 유지하고 실제 접속 표지는 cc로 구별합니다. 보고 내용의 병렬 S와 인용 표지가 직접 취하는 내용의 ccomp는 다릅니다. 마지막 인용 구성의 표지가 대등접속의 기술적 핵일 수 있습니다.
- **명사·기능 표현:** 관형절은 실제 명사 핵에 연결하고, 분리된 조사를 명사 핵으로 잘못 취급하지 않습니다. 신-구경제는 신(경제)와 구경제의 접속 생략으로 해석하여 conj로 기록하며 경제라는 토큰은 추가하지 않습니다.
- **인명·직함:** 이름 내부 flat, 소속 기관 nmod, 약칭 appos, 이전 직함의 전 det를 구별합니다. 전의 관형사 어의는 표준국어대사전 실제 항목에서 확인했습니다.
- **사전 기술과 구성 해석:** -뿐만 아니라의 대등 기능은 아니다·뿐의 사전 기술과 실제 병렬 문맥을 결합한 판정입니다. 사전이 해당 전체 구성을 독립 문형으로 제시한다고 주장하지 않습니다. 가능하어지다는 조회용으로 가능해지다를 복원하고 가능하다·지다도 조회하며 원래 형태소열은 보존합니다.

생략 표현의 orphan은 [UD의 생략 관계 원칙](https://universaldependencies.org/u/dep/orphan.html)을 참고합니다. 접속핵과 기능핵 방향은 현재 한국어 자료의 채택 기준을 따르며 보편 UD의 첫 접속항 핵 기본값과 구별합니다.

## 대표 예문

화살표는 **핵 → 의존소**입니다. 원래 HEAD(7열), 직전 수정 HEAD(11열), 현재 HEAD를 구별합니다.

### 기소됐다_11 → 관련_7 · `advcl`

뒤마 전 장관은 엘프 그룹의 부정사건과 관련 사기 등 혐의로 기소됐다.

`303001.fid.utf8-s00002` · train

직전 핵: 사기_8 · 직전 표지: `_`

세종사전 관련하다의 -와 문형, 표준국어대사전 관련하다, Penn 원본 S 및 기소되다의 AM-ADV가 일치한다. 부정사건과 관련은 사기의 병렬·복합어가 아니라 기소 서술의 부가 범위이다.

- 세종사전 관련하다 · entry_with_frames
- 후보 문형 `vv:관련하다:1.1.1.1` · X=N0-이 Y=N1-에 V
- 세종사전 기소되다 · entry_with_frames
- 후보 문형 `vv:기소되다:1.1.1.1` · X=N0-이 Y=N1-로 V
- [표준국어대사전 관련-하다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=27126&searchKeywordTo=3) · 「동사」
- [표준국어대사전 기소-되다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=402287&searchKeywordTo=3) · 「동사」

### 경기선행지수는_1 → 연속_4 · `orphan`

경기선행지수는 3 개월 연속, 동행지수는 4 개월 연속 증가세를 나타낸 것이라고 컨퍼런스 보드는 덧붙였다.

`303003.fid.utf8-s00031` · train

직전 핵: 연속_9 · 직전 표지: `_`

원본 첫 S의 VP는 비어 있고 경기선행지수는과 3개월 연속만 남았다. 명시된 주어를 대표로 승격하고 시간 잔여 성분을 orphan으로 연결한다.

- 세종사전 나타내다 · entry_with_frames
- 후보 문형 `vv:나타내다:1.1.1.1` · X=N0-이 Y=N1-을 V
- [표준국어대사전 나타-내다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=59712&searchKeywordTo=3) · 「동사」

### 뿐이다_15 → 있지만_8 · `conj`

카다피 역시 실질적인 국가 통치자로서의 권력을 행사하고 있지만 직책은 단순히 `혁명지도자'일 뿐이다.

`303010.fid.utf8-s00030` · test

직전 핵: 혁명지도자_12 · 직전 표지: `_`

원본 두 S는 권력 행사와 직책의 대비이다. 첫 절의 마지막 보조용언 있지만을 마지막 명사·계사 서술 뿐이다에 연결한다. 혁명지도자 내부 계사와 주어는 보존한다.

- 세종사전 있다 · entry_with_frames
- 후보 문형 `va:있다:1.1.1.1` · X=N0-이 A
- [표준국어대사전 그리고](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=43527&searchKeywordTo=3) · 「부사」
- [표준국어대사전 뿐 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=443239&searchKeywordTo=3) · 「의존 명사」
- [표준국어대사전 뿐 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=156866&searchKeywordTo=3) · 「조사」

### 벌였다_14 → 쿠웨이트에선_1 · `obl`

쿠웨이트에선 이날 여성의 참정권을 인정하지 않는 현행법 개정을 요구하며 일단의 여성들이 법정에서 투쟁을 벌였다.

`309002.fid.utf8-s00021` · train

직전 핵: 이날_2 · 직전 표지: `_`

원본 S의 공통 장소 쿠웨이트에선과 요구하다·벌이다의 AM-LOC를 확인했다. 이날 대신 마지막 병렬 술어 벌였다에 연결한다.

- 세종사전 벌이다 · entry_with_frames
- 후보 문형 `vv:벌이다:1.1.1.1` · X=N0-이 Y=N1-을 V
- [표준국어대사전 경우 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=20759&searchKeywordTo=3) · 「명사」
- [표준국어대사전 경우 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=20760&searchKeywordTo=3) · 「명사」
- [표준국어대사전 경우 3](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=18917&searchKeywordTo=3) · 「명사」

### 억달러였다_11 → 년_2 · `obl`

99 년 미국의 온라인 소매는 360 억달러, 유럽은 35 억달러였다.

`303005.fid.utf8-s00016` · train

직전 핵: 억달러_7 · 직전 표지: `_`

원본의 99년은 두 병렬 명사 술어절 밖의 공통 NP-ADV이다. 마지막 계사형 명사 술어 억달러였다에 시간 부가어를 연결하며 빈 계사를 추가하지 않는다.

- [표준국어대사전 이다 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=469854&searchKeywordTo=3) · 「동사」
- [표준국어대사전 이다 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=266206&searchKeywordTo=3) · 「동사」
- [표준국어대사전 이다 3](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=469673&searchKeywordTo=3) · 「조사」

### 보이스_24 → 공연인_22 · `acl`

밀스는 93 년 경찰 모터사이클에 치여 왼쪽 무릎밑 다리를 잘라내는 아픔을 겪으면서 장애인 돕는 일에 앞장섰는데 작년 장애인들을 위한 자선 공연인 '보이스'를 매카트니가 도와주면서 두사람의 관계가 발전했다.

`316000.fid.utf8-s00033` · test

직전 핵: 를_26 · 직전 표지: `_`

원본 NP-OBJ 내부의 자선 공연인 관형 서술은 보이스를 한정한다. 분리된 목적격 조사 를이 아니라 실제 명사 핵 보이스에 연결한다. 조사와 인용부호의 기존 연결은 보존한다.

- 세종사전 돕다 · entry_with_frames
- 후보 문형 `vv:돕다:1.1.1.1` · X=N0-이 Y=N1-을 V
- [표준국어대사전 돕다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=412091&searchKeywordTo=3) · 「동사」

### 회담까지는_18 → 회담부터_14 · `nmod`

양국 수교협상의 북한측 수석대표는 지난 91 년 1 월에 시작된 제 1 회 회담부터 제 6 회 회담까지는 전인철 당시 외무성 부상이, 이후 회담이 결렬된 92 년 11 월 제 8 차 회담까지는 리삼로(이삼로) 대사가 맡았었다.

`309004.fid.utf8-s00003` · train

직전 핵: 부상이_22 · 직전 표지: `_`

원본의 제1회 회담부터와 제6회 회담까지는은 하나의 시간 범위를 이룬다. 시작점 회담부터를 종점 회담까지는에 연결하고 원본의 관형절 시작된은 보존한다.

- 세종사전 맡다 · entry_with_frames
- 후보 문형 `vv:맡다:1.1.1.1` · X=N0-이 Y=N1-을 V
- [표준국어대사전 맡다 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=423947&searchKeywordTo=3) · 「동사」
- [표준국어대사전 맡다 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=111789&searchKeywordTo=3) · 「동사」

### 태평양국장이_28 → 나이스_20 · `flat`

한국을 비롯해 금융 위기를 겪은 아시아 5 개국은 올해 확고한 경제 회복세를 보이며 내년에도 그 추세가 유지될 것이라고 휴버트 나이스 전 국제통화기금(IMF) 아시아, 태평양국장이 16 일 전망했다.

`316009.fid.utf8-s00001` · dev

직전 핵: 전_21 · 직전 표지: `_`

원본 NP-SBJ의 휴버트 나이스는 한 인명이고 전 IMF 아시아·태평양국장은 그 직함이다. 인명을 관형사 전에 붙이지 않고 현재 직함 핵 태평양국장이에 flat으로 연결한다.

- 세종사전 전망하다 · entry_with_frames
- 후보 문형 `vv:전망하다:1.1.1.1` · X=N0-이 Y=N1-을 ADV V
- [표준국어대사전 전 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=286769&searchKeywordTo=3) · 「명사」
- [표준국어대사전 전 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=286770&searchKeywordTo=3) · [Ⅰ] 「명사」
- [표준국어대사전 전 3](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=286772&searchKeywordTo=3) · 「명사」

### 정부를_4 → 정부_11 · `orphan`

그는 북한의 현 정부를 "구세대와 신세대 지도자들의 조화가 잘된 정부"로, 정치체제에 대해서는 "내용적으로는 1 인 독재체제이나 구조상으로는 집단지도 또는 집체적 지도정치로 볼 수 있다"고 말했다.

`320005.fid.utf8-s00040` · train

직전 핵: 정치체제에_15 · 직전 표지: `_`

사용자가 확정한 원본 보존 문장이다. 원본 첫 S에는 정부를과 정부로가 남고 보다에 대응하는 VV가 비어 있다. 명시된 목적어 정부를을 대표로 승격하고 명사 서술 보충어 정부를 orphan으로 연결한다. 원본 범주·기능·계층과 빈 노드 비추가를 유지한다.

- 세종사전 말하다 · entry_with_frames
- 후보 문형 `vv:말하다:1.1.1.1` · X=N0-이 Z=N2-에게 Y=N1-을|에대해 V
- [표준국어대사전 말-하다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=109565&searchKeywordTo=3) · 「동사」

### 라고_29 → 꾸몄다면서_15 · `conj`

쿠레쉬 수석 검사는 샤리프 전 총리가 이슬라마마바드에 있는 총리 관저에서 다른 피고인들과 함께 음모를 꾸몄다면서 "피고인들이 모의 당시 현장에 있었음이 입증됐으며 범죄 실행에 전적으로 연루된 상태"라고 말했다.

`320008.fid.utf8-s00048` · train

직전 핵: 라고_29 · 직전 표지: `_`

원본 S-COMP는 꾸몄다면서 S와 뒤 직접 인용 S를 병렬 내용으로 묶는다. 현재 라고는 마지막 인용 구성의 대표 핵이므로 HEAD를 유지하고 conj를 부착한다. 첫 S를 라고 자신의 내용 보충부 ccomp로 처리하지 않는다.

- 세종사전 꾸미다 · entry_with_frames
- 후보 문형 `vv:꾸미다:1.1.1.1` · X=N0-이 Y=N1-을 ADV V
- 세종사전 말하다 · entry_with_frames
- 후보 문형 `vv:말하다:1.1.1.1` · X=N0-이 Z=N2-에게 Y=N1-을|에대해 V
- [표준국어대사전 꾸미다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=406788&searchKeywordTo=3) · 「동사」
- [표준국어대사전 말-하다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=109565&searchKeywordTo=3) · 「동사」

### 전시한다_30 → 관련_27 · `advcl`

이와 함께 세계 수자원 박람회도 개최돼 유엔 산하 기관, 펀드 매니저, 비정부 기구(NGO), 다국적 기업이 제각기 수자원 문제에 대한 해결책과 관련 제품을 제시하고 전시한다.

`316009.fid.utf8-s00014` · dev

직전 핵: 제품을_28 · 직전 표지: `_`

관련 제품이라는 명사 결합 독법도 가능하지만 Penn 원본은 관련을 VV의 핵으로, 수정 PropBank는 제시하다·전시하다의 AM-ADV/AM-PRD로 분석한다. 두 사전의 관련하다 용법을 확인하고 원본의 해결책과 관련 서술 독법을 채택해 마지막 전시한다에 연결한다.

- 세종사전 관련하다 · entry_with_frames
- 후보 문형 `vv:관련하다:1.1.1.1` · X=N0-이 Y=N1-에 V
- 세종사전 전시하다 · entry_with_frames
- 후보 문형 `vv:전시하다:1.1.1.1` · X=N0-이 Z=N2-에 Y=N1-을 V
- [표준국어대사전 관련-하다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=27126&searchKeywordTo=3) · 「동사」
- [표준국어대사전 전시-하다 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=476900&searchKeywordTo=3) · 「동사」
- [표준국어대사전 전시-하다 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=289024&searchKeywordTo=3) · 「동사」

## 사전 예문과 검증

전체 원장 open-head-rejudgment.jsonl에는 147건의 출처·split·원본 논항 범위·사전 항목·가능 문형·기존 의미역·표준국어대사전 식별자와 판정 이유를 남겼습니다. 사전 사본의 head_deprel_repair_examples와 dependency_deprel_examples에 같은 용례를 연결하고, 확인된 어휘 항목의 dependency_examples에도 출처와 범위를 추가했습니다. 원래 사전 항목·예문은 보존했습니다.

112파일·5,010문장·132,041행을 검증했습니다. 모든 문장에 단일 루트가 있고 순환은 없습니다. 실제 11·12열, 두 자료층과 판정 원장이 일치하며 미부착은 0입니다. 변경 전 자료와 토큰 판정 기록을 정확히 복원하여 원래 10열과 수정 대상 밖 관계의 보존을 확인했습니다. 현재 원래 HEAD와 다른 것은 14,015행이며 이번 단계의 HEAD 수정 129건과 구별합니다.

원본 보존이 확정된 Penn 3문장은 구구조·문법 기능·계층을 유지했습니다. 이 중 320005.fid.utf8-s00040의 의존관계는 명시된 목적어를 생략절 대표로 사용하며 빈 노드를 추가하지 않습니다. 남은 미부착 0건은 현재 기준에 따른 판정 완료를 뜻하며 독립적인 주석 정확도 100%를 뜻하지 않습니다. 공개 k-ud-deprel 사이트는 변경하지 않았습니다.

[새로운 UD 가이드라인](https://github.com/jungyeul/LDC2023T05-revised/blob/main/NEW_UD_GUIDELINES.md) · [집계와 검증](reports/open-head-rejudgment.json) · [재현 절차](https://github.com/jungyeul/LDC2023T05-revised/blob/main/INPUTS.md)
