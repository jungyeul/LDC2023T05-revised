# 공통 구성 기준의 Penn 적용

KLUE에서 확정한 구성 기준을 실제 Penn 원본·세종사전·표준국어대사전·수정 PropBank와 대조해 적용했습니다. KLUE의 개별 문장을 Penn의 정답으로 복사하지 않고 해당 구성과 범위를 확인했습니다.

71문장·186행에서 HEAD 172셀, DEPREL 72셀을 수정했습니다. 원래 HEAD 대비 현재 차이는 14,245행이며 이번 단계의 수정 셀 수와 다릅니다.

## 구성별 적용

| 유형 | 수정 행 |
| --- | ---: |
| 앞 제목과 뒤 부제 | 16 |
| 전체 제목의 짝 부호 | 16 |
| 전체 제목의 수식·격 | 5 |
| 분리 계사 기능핵 | 9 |
| 계사 내부 명사 서술 | 10 |
| 첫의 의미적 수식 범위 | 1 |
| 실제 공유 술어의 논항 | 128 |
| 병렬 인용의 외부 연결 | 1 |

## 실제 공유 술어

같은 실제 술어의 대응 주어·목적어·사격 논항은 각각 그 술어에 직접 연결합니다. 진짜 명사구 접속·명사 술어·다른 내포 술어의 생략을 구별합니다. 앞 논항을 임의의 절 핵으로 승격하거나 빈 술어를 추가하지 않습니다.

## 분리 계사

독립 이다 변이형이 기능핵이며 그 내부 명사 서술 성분에 cop를 부착합니다. 계사 → 명사 서술 성분의 방향은 보편 UD cop 방향과 다른 채택입니다. 계사의 주어·사격 논항과 인용·명명 표지의 내용을 전부 cop로 바꾸지 않습니다. 한 어절의 계사는 나누지 않습니다.

## 앞 제목과 뒤 부제

콜론·대시 뒤 부분이 부제이면 앞 주제목이 전체 핵이고 부제는 appos입니다. 전체 제목의 부호·수식·분리 격은 앞 제목에 연결하며 부제 내부 구조는 보존합니다. 숫자 범위·모델명·고유명 내부 하이픈은 제외합니다.

## 첫의 의미 범위

첫은 실제 순서가 매겨지는 명사구의 핵을 수식합니다. Penn의 첫 포함 50토큰에서 첫 방문국인 이탈리아의 첫 1행만 수정했습니다. 가장 가까운/오른쪽 명사에 일괄 연결하거나 결합형을 나누지 않습니다.

## 실제 Penn 예문


### 303000.fid.utf8-s00051

이 중 현대가 858 대, 대우가 642 대를 팔았다.

split: test

| 의존소 | 직전 HEAD·표지 | 현재 HEAD·표지 |
| --- | --- | --- |
| 현대가_3 | 대_5 · nsubj | 팔았다_10 · nsubj |
| 대_5 | 대를_9 · obj | 팔았다_10 · obj |
- 사전 후보 vv:팔다:1.1.1.1 · X=N0-이 Z=N2-에|에게 Y=N1-을 W=N3-에 V
- 사전 후보 vv:팔다:1.2.1.1 · X=N0-이 Z=N2-에|에게 Y=N1-을 W=N3-에 V
- 표준국어대사전 실제 확인: [팔다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=498265&searchKeywordTo=3)

### 303003.fid.utf8-s00003

그는 일본의 지원이 아시아 위기국들의 회복에 중요한 역할을 했다면서 미야자와 플랜이 "매우 효과적"인 것으로 판단한다고 덧붙였다.

split: train

| 의존소 | 직전 HEAD·표지 | 현재 HEAD·표지 |
| --- | --- | --- |
| 인_16 | 효과적_14 · cop | 것으로_17 · acl |
| 효과적_14 | 것으로_17 · acl | 인_16 · cop |
- 사전 후보 va:이다:1.1.1.1 · X=N0-이 Y=N1 A
- 사전 후보 va:이다:1.2.1.1 · X=N0-이 Y=N1 A
- 표준국어대사전 실제 확인: [이다 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=469854&searchKeywordTo=3), [이다 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=266206&searchKeywordTo=3), [이다 3](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=469673&searchKeywordTo=3), [이다 4](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=266469&searchKeywordTo=3), [-이다 5](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=265959&searchKeywordTo=3)

### 308004.fid.utf8-s00015

유엔의 국제의회연맹(IPU)이 지난 6 일 발표한 `정치: 여성의 통찰력'이라는 제목의 보고서는 세계 65 개국 의회의원 중 13 퍼센트만이 여성이며 남성이 지배하는 정당들의 완고한 자세가 여성들의 의회진출을 방해하고 있다고 지적했다.

split: train

| 의존소 | 직전 HEAD·표지 | 현재 HEAD·표지 |
| --- | --- | --- |
| 정치_12 | 통찰력_15 · compound | 이라는_17 · nmod |
| 통찰력_15 | 이라는_17 · nmod | 정치_12 · appos |
| `_11 | 통찰력_15 · punct | 정치_12 · punct |
| '_16 | 통찰력_15 · punct | 정치_12 · punct |

### 303001.fid.utf8-s00022

유럽 4 개국 순방길에 오른 김대중 대통령은 3 일 새벽(한국시간) 첫 방문국인 이탈리아 로마의 대통령궁에서 카를로 아첼리오 참피 대통령과 정상회담을 갖고 중소기업 분야에서 양국이 전략적 제휴를 하기로 했다.

split: train

| 의존소 | 직전 HEAD·표지 | 현재 HEAD·표지 |
| --- | --- | --- |
| 첫_14 | 대통령궁에서_18 · nummod | 방문국인_15 · nummod |
- 사전 후보 va:이다:1.1.1.1 · X=N0-이 Y=N1 A
- 사전 후보 va:이다:1.2.1.1 · X=N0-이 Y=N1 A
- 표준국어대사전 실제 확인: [이다 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=469854&searchKeywordTo=3), [이다 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=266206&searchKeywordTo=3), [이다 3](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=469673&searchKeywordTo=3), [이다 4](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=266469&searchKeywordTo=3), [-이다 5](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=265959&searchKeywordTo=3)

### 310002.fid.utf8-s00062

사회간접시설 분야에는 프랑스의 비벤디 그룹의 상하수도 시설 투자와 SGE사의 도로, 교량 철도 등 사업 분야, 석유화학 분야에는 독일 바스프사의 4 억달러 투자, 생명, 공학 분야에서는 라인바이오텍사의 단백질 대량생산기술 투자 1 억달러등이 포함돼 있다.

split: train

| 의존소 | 직전 HEAD·표지 | 현재 HEAD·표지 |
| --- | --- | --- |
| 투자_24 | 투자_33 · nsubj | 포함돼_36 · nsubj |
| 분야에는_19 | 투자_24 · obl | 포함돼_36 · obl |
| 분야에는_2 | 투자와_8 · obl | 포함돼_36 · obl |
- 사전 후보 vv:포함되다:1.1.1.1 · X=N0-이 Y=N1-에 V
- 표준국어대사전 실제 확인: [포함-되다 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=356583&searchKeywordTo=3), [포함-되다 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=356585&searchKeywordTo=3)

### 320003.fid.utf8-s00008

최공보관은 "따지자면 중국측에 문제가 있는 것"이라며 "우리는 우리국익을 지키는 데 최선을 다하면 되는 것"이라고 말했다.

split: train

| 의존소 | 직전 HEAD·표지 | 현재 HEAD·표지 |
| --- | --- | --- |
| 이라며_9 | 것_18 · cop | 이라고_20 · conj |
- 사전 후보 va:이다:1.1.1.1 · X=N0-이 Y=N1 A
- 사전 후보 va:이다:1.2.1.1 · X=N0-이 Y=N1 A
- 사전 후보 vv:말하다:1.1.1.1 · X=N0-이 Z=N2-에게 Y=N1-을|에대해 V
- 표준국어대사전 실제 확인: [말-하다](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=109565&searchKeywordTo=3), [이다 1](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=469854&searchKeywordTo=3), [이다 2](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=266206&searchKeywordTo=3), [이다 3](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=469673&searchKeywordTo=3), [이다 4](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=266469&searchKeywordTo=3), [-이다 5](https://kdict.korean.go.kr/standard/search/searchView.do?wordNo=265959&searchKeywordTo=3)

## 원본 보존과 검증

공유 술어 후보 60문장 중 52문장을 수정했습니다. 나머지에서는 진정한 명사구 접속, 다른 술어의 생략, 비대칭 명사 서술 또는 이미 적절한 연결을 보존했습니다.
- 310010.fid.utf8-s00051 · 인구의 명사 서술과 면적에 대한 불과하다 서술은 같은 술어라고 강제할 수 없다.
- 320000.fid.utf8-s00004 · 미국과 일본, 가능하다면 싱가포르와 관련 국가들은 목적어 명사구의 병렬이다. 절의 대응 논항 쌍과 구별해 현재 범위를 유지한다.
- 320001.fid.utf8-s00017 · 나이는 수치 서술이고 관련한은 뒤 명사구의 별도 관형 술어이다. 현 HEAD 사슬만으로 관련하다의 공유 논항으로 바꾸지 않는다.
- 320001.fid.utf8-s00018 · 사람들은과 두께가의 외부 화제·내부 주어 및 배율의 비대칭 범위를 원본대로 보존한다. 누락된 신체 부위나 주어를 보충하여 대칭 문형으로 만들지 않는다.
- 320005.fid.utf8-s00040 · 사용자가 원본 보존을 확정한 3건 중 하나이다. 첫 명사 보어의 생략을 뒤 가능·인용 범위의 술어 공유로 강제하지 않고 기존 구조와 빈 노드 비추가를 유지한다.

전체 112파일·5,010문장·132,041행에서 단일 루트·순환 부재·두 층의 HEAD 일치·미부착 0건을 확인했습니다. 원래 10열·토큰·ID·split·구구조·기존 PropBank를 보존했고 모든 수정186행을 사전 사본의 예문에 연결했습니다. 역변환으로 직전 자료와 근거 기록의 정확 복원을 확인했습니다. 사용자 확정 Penn 원본 보존 3건도 그대로입니다. 사전 어의는 가능한 문형 후보로 기록하며 유일 어의 확정이나 독립적인 주석 정확도 평가로 제시하지 않습니다.

[새로운 UD 가이드라인](https://github.com/jungyeul/LDC2023T05-revised/blob/main/NEW_UD_GUIDELINES.md) · [적용 집계와 검증](reports/klue-policy-transfer.json) · [지침 사이트](https://jungyeul.github.io/k-deprel/)
