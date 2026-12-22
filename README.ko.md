# Penn Korean 의존구조 수정 배경과 상세 기록

<!-- readme-language-links:start -->
[English patch guide](https://github.com/jungyeul/LDC2023T05-revised/blob/main/README.md) · **한국어 배경 및 상세 설명**
<!-- readme-language-links:end -->

<!-- release-patch:start -->
## 수정본 패치 다운로드

**[패치 다운로드 (00-penn-korean-dependencies.patch.json.gz, 약 565 KiB)](https://github.com/jungyeul/LDC2023T05-revised/raw/refs/heads/main/00-penn-korean-dependencies.patch.json.gz)** · [적용 도구 apply_patch.py](https://github.com/jungyeul/LDC2023T05-revised/raw/refs/heads/main/apply_patch.py) · [패치 적용 방법](https://github.com/jungyeul/LDC2023T05-revised/blob/main/PATCH.md)

원래 LDC2023T05의 파일별 `.conllu`만 있으면 현재 수정 HEAD·DEPREL과 문장 헤더를 복원할 수 있습니다. 두 파일을 같은 폴더에 저장한 뒤 실행합니다. Python 3.9 이상이며 추가 패키지는 필요하지 않습니다.

```sh
python3 apply_patch.py --input /path/to/original/data --output ./revised-data
```

기본 출력은 원래 주석과 수정 주석을 함께 보존하는 **12열**입니다. 표준 10열 CoNLL-U는 `--format conllu`로 선택합니다. **112개 파일·5,010문장·132,041토큰** 전체에서 현재 수정본의 정확한 복원을 검증했습니다. 원본은 덮어쓰지 않으며 전체 코퍼스는 저장소에 포함하지 않습니다.
<!-- release-patch:end -->

Penn Korean 의존구조 **112파일·5,010문장·132,041토큰**의 원래 HEAD와 최종 수정 HEAD를 비교합니다. 실제 HEAD 차이가 있는 **19,218개 토큰**을 유형별로 설명합니다.

원본 Penn 구구조·통합 구구조·세종사전 문형 및 기존 PropBank를 판정 근거로 사용합니다. 원래 HEAD·DEPREL은 7·8열에 보존하고 수정 HEAD·DEPREL은 11·12열에 기록합니다. 형태·품사·DEPS는 유지합니다.

## 변경 유형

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

한 토큰은 최종 변경 근거에 따라 한 번만 셉니다. 문장은 여러 유형에 나타날 수 있으므로 유형별 문장 수를 합산하지 않습니다.

## 설명과 실제 예문

- [유형별 GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md)
- [유형별 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/changes.html)
- [개요 웹 페이지](https://jungyeul.github.io/LDC2023T05-revised/)
- [공개 UD 지침과의 비교 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/guideline-comparison.html)
- [지침 비교 GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/GUIDELINE_COMPARISON.md)
- [관계표지 부착 분류 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/deprel-assessment.html)
- [관계표지 GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/DEPREL_ASSESSMENT.md)
- [재판정과 남은 유형 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/deprel-reassessment.html)
- [재판정 GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/DEPREL_REASSESSMENT.md)
- [보조용언 재판정 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/auxiliary-rejudgment.html)
- [보조용언 재판정 GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/AUXILIARY_REJUDGMENT.md)
- [보조용언 판정 기준](https://github.com/jungyeul/LDC2023T05-revised/blob/main/AUXILIARY_GUIDELINES.md)
- [입력·출력 형식과 재현](https://github.com/jungyeul/LDC2023T05-revised/blob/main/INPUTS.md)
- [집계 JSON](reports/head-change-summary.json)
- [검증 JSON](reports/validation.json)

모든 예문의 표는 실제 7열·11열에서 만들며, 그림의 화살표는 **핵 → 의존소**입니다. 원문과 문장 ID, 원래·수정 HEAD, 원본 구구조 범위 및 사전 문형 후보를 함께 제시합니다.

## 펜 한국어 관계표지 분류

현재 HEAD에 대한 132,041토큰 가운데 132,041토큰은 근거 일치 제안, 0토큰은 문맥·구조 검토, 0토큰은 표기 원칙 결정으로 분류합니다. 원래 10열을 보존하고 현재 HEAD는 11열, 해당 관계표지는 12열 DEPREL_PROPOSED에 기록합니다. [관계표지 분류](https://github.com/jungyeul/LDC2023T05-revised/blob/main/DEPREL_ASSESSMENT.md)와 [재현 절차](https://github.com/jungyeul/LDC2023T05-revised/blob/main/INPUTS.md#관계표지-분류)를 참고하세요. 공개 한국어 UD 지침은 변경하지 않습니다.

초기 재판정 기록에서는 미확정 23,765건 중 15,835건을 반영하고 7,930건을 남겼습니다. [유형별 건수와 대표 예문](https://github.com/jungyeul/LDC2023T05-revised/blob/main/DEPREL_REASSESSMENT.md)을 정리했으며 모든 HEAD와 이전 확정 판정은 보존했습니다.

보조용언 후보 2,968건의 앞선 재판정에서 9건에 ccomp를 부착했고, 이후 채택한 확장 기준으로 2,774건에 추가 적용했습니다. 후속 사전·원본 재판정으로 나머지 185건도 부착하여 현재 이 집합 2,968건의 미부착은 0입니다. [사전 대조와 단계별 기록](https://github.com/jungyeul/LDC2023T05-revised/blob/main/AUXILIARY_REJUDGMENT.md)을 확인하세요.

표기 원칙으로 남았던 2,774건에 사용자가 채택한 ccomp 확장 기준을 적용했습니다. 현재 HEAD와 원래 11열은 보존했습니다. [구성별 적용 기준과 근거](https://github.com/jungyeul/LDC2023T05-revised/blob/main/AUXILIARY_POLICY_PROPOSALS.md) · [웹 문서](https://jungyeul.github.io/LDC2023T05-revised/auxiliary-policy-proposals.html)

## 새로운 UD 가이드라인

앞으로 새로 정의하거나 기존 「다시 쓰는 한국어 UD 주석 지침」에서 구분하지 못해 새로 제시하는 내용은 [새로운 UD 가이드라인](https://github.com/jungyeul/LDC2023T05-revised/blob/main/NEW_UD_GUIDELINES.md)에 누적합니다. [웹 문서](https://jungyeul.github.io/LDC2023T05-revised/new-ud-guidelines.html)는 채택 기준과 미적용 제안, 현재 12열 미부착 0건을 구별해 보여 줍니다.

인용 내부 1,374건을 다시 판정해 ccomp 1,315, xcomp 6, nmod 53을 부착했습니다. 모든 HEAD를 유지하며 내용절·명사 이차 서술·인용 발화 단편·이름 수식을 구별했습니다. [현재 기준과 실제 예문](https://github.com/jungyeul/LDC2023T05-revised/blob/main/NEW_UD_GUIDELINES.md) · [판정 근거 집계](reports/quotation-rejudgment.json)

열거 쉼표 1,889건을 확인해 1,886건을 뒤 접속항 핵으로 수정했고, 이미 맞는 3건과 비열거 353건은 보존했습니다. 마지막 접속항 대표 핵과 모든 내용어 HEAD·DEPREL은 유지합니다. 이번 수정 건수와 원래 HEAD 대비 최종 차이 13,893건은 구별합니다. [집계와 적용 검증](reports/enumeration-commas.json)

남은 DEPREL 3,773건을 두 사전·Penn 원본·수정 PropBank와 대조해 3,660건에 표지를 부착했습니다. 앞선 단계에서 보류한 113건도 후속 HEAD 재판정으로 모두 처리했습니다. [유형별 판정과 대표 예문](https://github.com/jungyeul/LDC2023T05-revised/blob/main/RESIDUAL_DEPREL_REJUDGMENT.md) · [집계와 검증](reports/residual-rejudgment.json)

## 분리 표지의 중개 구조

분리된 로·으로와 명칭 표지 66건을 재검토해 40건(80행)을 수정하고 일반 격조사 26건은 보존했습니다. [수정 기준과 실제 예문](https://github.com/jungyeul/LDC2023T05-revised/blob/main/SEPARATED_MARKER_REVISION.md) · [집계와 검증](reports/separated-marker-revision.json)

## 마지막 미부착의 HEAD·DEPREL 판정

남은 113건 모두에 부착하여 현재 미부착은 **0건**입니다. 대상 HEAD 99건과 동반 HEAD 30건을 수정했고 동반 표지 판정까지 147건을 기록했습니다. 원래 10열·토큰·품사·기존 의미역은 보존했습니다. [전체 판정과 대표 예문](https://github.com/jungyeul/LDC2023T05-revised/blob/main/OPEN_HEAD_DEPREL_REJUDGMENT.md) · [집계와 검증](reports/open-head-rejudgment.json) · [새로운 UD 가이드라인](https://github.com/jungyeul/LDC2023T05-revised/blob/main/NEW_UD_GUIDELINES.md)

## 공통 구성 기준의 Penn 적용

KLUE에서 확정한 구성 기준을 사전·Penn 원본·수정 PropBank와 대조해 71문장186행에 적용했습니다. HEAD172셀·DEPREL72셀을 수정했고 미부착은0입니다. [기준과 실제 예문](https://github.com/jungyeul/LDC2023T05-revised/blob/main/KLUE_POLICY_TRANSFER.md) · [웹 문서](https://jungyeul.github.io/LDC2023T05-revised/klue-policy-transfer.html) · [집계와 검증](reports/klue-policy-transfer.json)

## 분리 형식형태소와 orphan 재점검

문장부호 뒤 일반 분리 지표는 외부 핵→조사→체언이며 내부 체언에 case를 부착합니다.761건의 방향과34건의 내부 표지를 수정하고 orphan2행을 해소했습니다. 원본 보존1행은 유지합니다. [기준·실제 예문](https://github.com/jungyeul/LDC2023T05-revised/blob/main/DETACHED_FUNCTION_REVIEW.md) · [웹 문서](https://jungyeul.github.io/LDC2023T05-revised/detached-function-review.html)

## 재현

Python 3.10 이상과 표준 라이브러리를 사용합니다. 필요한 원자료와 환경 변수는 [INPUTS.md](https://github.com/jungyeul/LDC2023T05-revised/blob/main/INPUTS.md)를 따릅니다.

```sh
python3 scripts/revise_penn_dependency_heads.py \
  --source "$PENN_UD" --harmonised "$PENN_HARMONISED" \
  --propbank "$PENN_PROPBANK" --dictionary "$SEJONG_DICTIONARY" \
  --output output/penn-dependency-heads
python3 scripts/audit_punctuation_heads.py --result output/penn-dependency-heads
python3 scripts/audit_quotative_markers.py --result output/penn-dependency-heads
python3 scripts/validate_penn_dependency_heads.py \
  --source "$PENN_UD" --harmonised "$PENN_HARMONISED" \
  --propbank "$PENN_PROPBANK" --dictionary "$SEJONG_DICTIONARY" \
  --penn-trees "$PENN_ORIGINAL_TREES" --output output/penn-dependency-heads
python3 scripts/audit_guideline_heads.py \
  --result output/penn-dependency-heads --guide "$K_UD_GUIDE_HTML"
python3 scripts/build_site.py --result output/penn-dependency-heads
```

## 자료와 공개 범위

원래 파일명과 문장 순서를 유지합니다. 통합 Penn의 4,990문장은 기존 train/dev/test에 대응하고, 원본 UD에만 있는 20문장은 additional로 보존합니다. 헤더의 split으로 분할을 확인합니다.

Git에는 변환·검증 코드, 항목별 판정 근거, 집계와 대표 예문을 둡니다. 전체 코퍼스와 사전은 별도 입력 자료입니다. [Penn Korean Universal Dependency Treebank](https://catalog.ldc.upenn.edu/LDC2023T05) 및 다른 원자료의 이용 조건을 따릅니다.

GitHub Pages는 main 브랜치의 /(root)를 게시 위치로 사용할 수 있습니다. 이 문서는 수정의 배경과 근거를 설명하며, 현재 HEAD·DEPREL 수정본은 최상위 패치로 제공합니다.
