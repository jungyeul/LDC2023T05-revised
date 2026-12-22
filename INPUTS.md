# 자료와 재현

## 배포 패치만 적용할 경우

원래 LDC2023T05의 `.conllu` 파일만 있으면 최상위 패치로 현재 12열 수정본 또는 표준 10열 CoNLL-U를 복원할 수 있습니다. [패치 적용 방법](https://github.com/jungyeul/LDC2023T05-revised/blob/main/PATCH.md)을 참고하세요. 아래의 사전·PropBank·구구조 입력은 전체 판정 과정을 다시 수행할 때 필요하며 패치 적용에는 필요하지 않습니다.

## 필요한 입력 자료

| 환경 변수 | 내용 |
| --- | --- |
| `PENN_UD` | 원래 Penn Korean UD의 파일별 `.conllu` 디렉터리 |
| `PENN_HARMONISED` | 통합 Penn의 `train.conll9`, `dev.conll9`, `test.conll9` |
| `PENN_PROPBANK` | 원본 PARSE와 기존 주석을 보존한 PropBank 내보내기 디렉터리 |
| `SEJONG_DICTIONARY` | 세종 용언 문형 사전 SQLite |
| `PENN_ORIGINAL_TREES` | 실제 Penn `.fid.utf8` 원본 112개 파일의 디렉터리 |

`PENN_PROPBANK/annotations/penn/`에는 원래 파일 이름에 대응하는 `.utf8` 파일이 있습니다. 각 문장은 `source_sent_id`, 원본 PARSE, 기존 targets를 보존합니다. 원본 PARSE의 빈 범주는 대응 근거로 읽으며, 수정 의존구조에 새 빈 토큰을 넣지 않습니다.

통합 자료와 원본 UD의 6문장·12토큰에 있는 `+`/`*PLUS*` 표기 차이는 통합 FORM을 쓰고 원래 값을 헤더에 기록합니다. 다른 원래 주석 필드와 토큰 순서는 유지합니다.

## 출력 형식

파일별 CoNLL-U의 원래 열에 수정 HEAD 한 열을 추가합니다.

| 열 | 이름 | 내용 |
| ---: | --- | --- |
| 1 | ID | 문장 안 토큰 번호 |
| 2 | FORM | 통합 Penn과 대응한 표면 토큰 |
| 3 | LEMMA | 원래 형태소열 |
| 4 | UPOS | 원래 UPOS |
| 5 | XPOS | 원래 native XPOS |
| 6 | FEATS | 원래 값 |
| 7 | HEAD | 원래 HEAD |
| 8 | DEPREL | 원래 관계표지 |
| 9 | DEPS | 원래 값 |
| 10 | MISC | 원래 값 |
| 11 | HEAD_REVISED | 최종 수정 HEAD |

`HEAD=0`은 문장 루트입니다. HEAD 수정에 맞춰 DEPREL·DEPS를 다시 주석하지 않습니다.

문장 헤더의 `sent_id`는 통합 자료 ID, `source_sent_id`는 원본 파일·문장 ID입니다. `source_file`, `split`, `dataset_group`도 보존합니다. 파일명과 문장 순서를 유지하며 여러 원본 파일을 하나의 train/dev/test 파일로 합치지 않습니다. 원본 UD에만 있는 20문장은 `dataset_group=additional`, `split=_`로 둡니다.

## 변환과 검증

[한국어 상세 README의 재현 절](https://github.com/jungyeul/LDC2023T05-revised/blob/main/README.ko.md#재현)의 명령을 순서대로 실행합니다. 변환 뒤 문장부호·인용 표지 검사를 수행하고, 원본 Penn 파일을 포함한 전체 검증을 통과한 자료로 문서를 생성합니다.

판정 근거는 `resources/`의 원본 그래프 오류, 논항, 문장부호, 명사적 내용 인용, 명명·평가 보어, 이름·제목 인용 파일에 기록합니다. 예상 원본 HEAD·토큰·범위를 확인하고 적용하므로 다른 문장에 조용히 덮어쓰지 않습니다.

## 결과 파일

`output/penn-dependency-heads/` 아래에 다음 파일을 만듭니다.

- `data/`: 원래 파일별 11열 자료.
- `head-changes.jsonl`: 최종 HEAD가 원래 HEAD와 다른 토큰과 최종 변경 근거.
- `sentence-evidence.jsonl`: 원본·통합 구구조, 기존 PropBank 및 범위 판정.
- `quotative-candidates.jsonl`: 분리 인용 표지와 일반 화제 조사의 판정.
- `punctuation-audit.jsonl`: 문장부호·기호의 범위 검사.
- `dictionary-examples.jsonl`: 사전 항목·가능 문형과 출처 문장의 연결.
- `sejong-valency-with-penn-dependency-examples.sqlite`: 사전 원본을 보존하고 문장 용례를 추가한 사본.
- `validation.json`: 원본 보존·구조 및 지적 사례의 검증 결과.

문서 생성기는 실제 7열·11열의 차이를 `head-changes.jsonl`과 완전히 대조합니다. 그 차이를 한 번씩 분류해 [HEAD_CHANGES.md](https://github.com/jungyeul/LDC2023T05-revised/blob/main/HEAD_CHANGES.md), 웹 문서, SVG와 유형별 JSON을 생성합니다. 검사한 구성 수나 규칙 중간 적용 횟수는 변경 건수로 사용하지 않습니다.

## 공개 지침과의 비교 문서

공개 [한국어 UD 지침](https://jungyeul.github.io/k-ud-deprel/)의 HTML을 `K_UD_GUIDE_HTML` 디렉터리에 저장한 뒤 비교 검사를 실행합니다. 아래 예시는 사이트의 공개 정의를 가져옵니다. 원자료·사전과 이 HTML 디렉터리는 Git에 포함하지 않습니다.

```sh
export K_UD_GUIDE_HTML="input/k-ud-guide"
mkdir -p "$K_UD_GUIDE_HTML"
for relation in aux conj mark punct case cop cc nsubj obj ccomp xcomp root flat; do
  curl --fail --location --silent --show-error \
    "https://jungyeul.github.io/k-ud-deprel/$relation.html" \
    --output "$K_UD_GUIDE_HTML/$relation.html"
done
python3 scripts/audit_guideline_heads.py \
  --result output/penn-dependency-heads --guide "$K_UD_GUIDE_HTML"
python3 scripts/build_site.py --result output/penn-dependency-heads
```

[비교 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/guideline-comparison.html)와 [비교 GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/GUIDELINE_COMPARISON.md)는 `reports/guideline-comparison.json`의 검사 결과와 실제 자료에서 생성됩니다. 보고서는 참조한 공개 정의와 예문의 실제 HEAD·설명용 비교 HEAD를 구별해 보존합니다. 공개 기본 정의가 달라지면 해당 차이 설명도 다시 검토해야 합니다.

비교안은 코퍼스에 기록하지 않습니다. 각 그림에 사용된 비교안과 현재 그래프의 단일 루트·순환 부재를 검사하고, 현재 HEAD는 실제 11열과 대조합니다. 기존 DEPREL·DEPS는 그대로 둡니다.

## 관계표지 분류

처음부터 전체 과정을 재현할 때는 비어 있는 출력 디렉터리에서 아래 순서대로 실행합니다. 적용 완료 자료에는 과거 단계의 판정 파일을 덮어쓰지 말고 검증 명령을 사용합니다.

이 단계는 펜 한국어만 다룹니다. 입력은 앞 단계에서 확정한 11열 자료입니다. 원래 11열 값을 보존하고, `columns` 헤더에 `DEPREL_PROPOSED`를 덧붙입니다. 12열에는 근거 일치 제안만 기록하고, 문맥·구조 검토 또는 표기 원칙이 필요한 토큰은 `_`로 둡니다. `split`, 원래 파일명과 모든 기존 판정 헤더를 유지합니다. HEAD나 기존 DEPREL·DEPS·PropBank 주석을 고치지 않습니다.

```sh
python3 scripts/snapshot_ud_guide.py --out "$K_UD_GUIDE_HTML"
python3 scripts/assess_deprels.py \
  --result output/penn-dependency-heads \
  --harmonised "$PENN_HARMONISED" --propbank "$PENN_PROPBANK" \
  --dictionary "$SEJONG_DICTIONARY" --guide "$K_UD_GUIDE_HTML" \
  --out output/penn-dependency-deprel
python3 scripts/rejudge_recipient_deprels.py \
  --source output/penn-dependency-heads --result output/penn-dependency-deprel \
  --dictionary "$SEJONG_DICTIONARY" --propbank "$PENN_PROPBANK"
python3 scripts/reassess_unresolved_deprels.py \
  --source output/penn-dependency-heads --result output/penn-dependency-deprel \
  --harmonised "$PENN_HARMONISED" --propbank "$PENN_PROPBANK" \
  --dictionary "$SEJONG_DICTIONARY" --out output/penn-dependency-deprel
python3 scripts/rejudge_auxiliary_deprels.py \
  --source output/penn-dependency-heads --result output/penn-dependency-deprel \
  --harmonised "$PENN_HARMONISED" --propbank "$PENN_PROPBANK" \
  --dictionary "$SEJONG_DICTIONARY" --work output/penn-auxiliary-rejudgment --prepare
python3 scripts/snapshot_stdict_entries.py \
  --terms output/penn-auxiliary-rejudgment/all-terms.json \
  --out output/penn-auxiliary-rejudgment/stdict
python3 scripts/rejudge_auxiliary_deprels.py \
  --source output/penn-dependency-heads --result output/penn-dependency-deprel \
  --harmonised "$PENN_HARMONISED" --propbank "$PENN_PROPBANK" \
  --dictionary "$SEJONG_DICTIONARY" --work output/penn-auxiliary-rejudgment --apply
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/validate_auxiliary_rejudgment.py \
  --result output/penn-dependency-deprel --work output/penn-auxiliary-rejudgment \
  --dictionary "$SEJONG_DICTIONARY"
python3 scripts/validate_deprel_assessment.py \
  --source output/penn-dependency-heads --out output/penn-dependency-deprel
python3 scripts/build_deprel_assessment.py --result output/penn-dependency-deprel
python3 scripts/build_deprel_reassessment.py --result output/penn-dependency-deprel
python3 scripts/build_auxiliary_rejudgment.py --result output/penn-dependency-deprel
```

공개 지침은 읽기만 하며 변경하지 않습니다. 66개 관계표지의 정의를 출력 디렉터리에 보존하고, 현재 확정 HEAD와 상충하면 HEAD를 우선합니다. 기존 정의로 정할 수 없는 표지를 새로 만들어 자동 부착하지 않습니다.

`output/penn-dependency-deprel/`에는 다음 파일을 만듭니다.

- `data/`: 기존 파일별 12열 제안 자료.
- `token-decisions.jsonl`: 모든 토큰의 상태·후보·원본 및 통합 구구조·사전 문형 후보·기존 의미역 근거.
- `proposals.jsonl`: 근거 일치 제안만 모은 목록.
- `review.jsonl`, `review.csv`: 문맥·구조 검토와 표기 원칙 결정을 구별한 목록.
- `relation-summary.csv`: 유형별 제안·검토 수와 판정 이유.
- `summary.json`, `examples.json`, `validation.json`: 집계·대표 예문·독립 보존 검사.
- `dictionary-example-links.jsonl`: 사전 후보와 출처 문장의 연결.
- `sejong-valency-with-penn-deprel-examples.sqlite`: 기존 사전을 보존하고 관계표지 판정을 `dependency_deprel_examples`에 추가한 사본.
- `dictionary-validation.json`: 기존 사전 표·용례 보존과 추가 용례의 검사.

전체 코퍼스와 사전 사본은 Git에 포함하지 않습니다. [관계표지 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/deprel-assessment.html)와 [GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/DEPREL_ASSESSMENT.md)는 집계·대표 예문·정확한 재현 조건을 제공합니다. 공개 저장소에 보존한 검증 보고서에서 웹 문서만 다시 만들 때는 `python3 scripts/build_deprel_assessment.py`를 실행합니다.

## 수신자·사격 216건 재판정

`resources/recipient-deprel-adjudications.json`에는 기존 `recipient_review` 216건의 문장·토큰·현재 HEAD 보호 조건, 판정, 후보 문형과 원본 근거를 기록했습니다. 위 재현 순서에서 `assess_deprels.py` 다음에 `rejudge_recipient_deprels.py`를 실행합니다. 최초 판정을 다시 생성해도 동일한 216건에만 적용됩니다. 그 외 토큰 판정은 바이트 단위로 보존하며 기존 11열·HEAD·PropBank 주석은 변경하지 않습니다.

출력에는 `recipient-rejudgment.jsonl`, `recipient-rejudgment.csv`, `recipient-rejudgment-summary.json`이 추가됩니다. 원본의 국소 트리·다른 논항과 기존 의미역, 사전 조회 상태와 실제 후보 문형을 포함합니다. 명사형 술어는 원본의 술어 용법을 확인하고 관련 용언 항목을 조회하며, 사전 부재와 항목은 있으나 해당 문형이 미기재인 경우를 구별합니다. 216건의 최종 판정과 마지막 세 사례의 선택·배제 근거는 [관계표지 문서](https://jungyeul.github.io/LDC2023T05-revised/deprel-assessment.html#recipient-rejudgment)에 있습니다. 전체 원문 자료는 Git에 포함하지 않습니다.

## 나머지 미확정 관계표지 재판정

`reassess_unresolved_deprels.py`는 수신자 216건 판정 후 남은 23,765건만을 대상으로 합니다. 사전의 용언 원형·본용언/보조용언 문형을 조회하고, Penn 원본 범주·논항 범위, 현재 HEAD의 논항 연결, 수정 PropBank의 기존 주석을 함께 확인합니다. 계사와 동음이의 어휘 항목을 구별합니다. 사전 어의의 유일한 확정과 구문 관계표지의 판정은 별개로 기록합니다.

15,835건을 반영하고 7,930건을 남겼습니다. 이름·호칭과 문법화 단위에서 공개 지침의 첫 요소 HEAD 기본값보다 현재 확정 HEAD를 우선한 경우를 명시합니다. 주어가 유지된 본용언과 인용 내용에 aux/mark를 역방향으로 부착하지 않습니다. 남은 항목은 정해진 판정 조건에서의 잔여 목록이며, 모든 사례가 더는 해결 불가능하다는 뜻은 아닙니다.

- `reassessment.jsonl`, `reassessment.csv`: 대상 23,765건의 이전 유형, 판정 또는 잔여 이유, 원본 범위, 사전 후보와 문형, 기존 PropBank 연결.
- `reassessment-summary.json`: 기존 유형별 검토·부착·잔여 수, 새 표지 집계, 유형별 대표 예문.
- `unresolved-initial-summary.json`: 이번 재판정 이전 집계.
- `review.jsonl`, `review.csv`: 현재 남은 7,930건만 포함합니다.

기존 11열·HEAD와 이전에 확정한 108,276건의 토큰 판정 기록은 그대로입니다. 세종사전 원본은 읽기만 하고, 사본의 `dependency_deprel_examples`에 이번 근거와 문장 출처를 갱신합니다. 새 PropBank 의미역은 추가하지 않습니다. 독립 검증기는 대상별 판정·실제 12열·검토 목록의 대응, 문형 ID·패턴, 비대상 판정의 바이트 보존을 검사합니다.

[재판정 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/deprel-reassessment.html)와 [GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/DEPREL_REASSESSMENT.md)에 실제 예문과 남은 이유를 정리했습니다. 전체 자료 없이 보존된 집계·대표 예문으로 이 문서를 다시 만들 때는 `python3 scripts/build_deprel_reassessment.py`를 실행합니다.

## 보조용언 후보 2,968건의 추가 재판정

[판정 기준](https://github.com/jungyeul/LDC2023T05-revised/blob/main/AUXILIARY_GUIDELINES.md)에 따라 원래 보조용언 미확정 집합만 다시 처리합니다. `--prepare`는 원래 대상 2,968건과 원문 공백 대조, 후행 술어 표기 24종·전체 용언 후보 124개를 준비합니다. `snapshot_stdict_entries.py`는 표준국어대사전의 공개 검색·본문을 조회하며 로그인이나 API 키를 사용하지 않습니다. Python 3.10 이상과 curl이 필요합니다. 전체 원문과 캐시는 공개 저장소에 포함하지 않습니다.

대상마다 실제 표준국어대사전 항목 번호·품사·문법 정보의 대응, 입력 세종사전 문형 또는 미대응, 원본 범위와 기존 의미역을 기록합니다. 조회가 실패하면 확인한 것으로 처리하지 않고 판정을 중단합니다. 정확한 표제어 검색 결과에 없는 조회 후보를 모든 사전에서 부재인 술어로 단정하지 않습니다. 표제어가 같아도 문맥 어의가 다른 경우는 전체 합성용언 분석을 채택하지 않습니다.

원문 한 어절 내부 171건과 어절 사이 2,797건을 구별합니다. 전자는 행·HEAD를 보존한 내부 분석으로 기록하며 외부 어절 표지를 강제하지 않습니다. 후자 중 선택된 본동사 문형·현재 하위 주어 연결이 함께 확인되는 9건에 ccomp를 부착했습니다. 2,774건은 구성 대조 후 현재 핵 방향에 맞는 표기 원칙, 14건은 절 기능·통제·구성 범위 판정을 남겼습니다. 모든 HEAD와 원래 11열을 보존하고 비대상 129,073건의 판정 기록도 바이트 단위로 보존했습니다.

- `auxiliary-rejudgment.jsonl`, `auxiliary-rejudgment.csv`: 대상 전체의 단위·의미·표지·두 사전 근거·원본·기존 의미역.
- `auxiliary-rejudgment-summary.json`, `auxiliary-validation.json`: 집계와 독립 보존·사전 원문 대조 검사.
- `auxiliary-initial-summary.json`: 이 추가 판정 이전의 집계.
- `output/penn-auxiliary-rejudgment/targets-initial.jsonl`: 대상의 원래 판정 기록.
- `output/penn-auxiliary-rejudgment/stdict/`: 실제 조회한 사전 원문·검색 결과와 구조화된 대조 자료.

기존 recipient 및 reassessment 파일은 과거 단계의 기록으로 보존합니다. 전체 검증기는 보조용언 추가 판정의 보호 조건을 별도로 확인하며 현재 결과와 과거 결과를 혼동하지 않습니다. 사전 사본의 `dependency_deprel_examples`에 새 판정과 표준국어대사전 참조도 연결합니다. 원래 사전 항목·기존 예문·PropBank 주석을 변경하지 않습니다.

[보조용언 재판정 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/auxiliary-rejudgment.html)와 [GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/AUXILIARY_REJUDGMENT.md)에서 처리 결과와 실제 예문을 확인할 수 있습니다. 원자료 없이 보존된 집계와 예문으로 문서만 만들려면 `python3 scripts/build_auxiliary_rejudgment.py`를 실행합니다.


## 보조용언 관계표지 논의안

표기 원칙으로 남은 2,774건만을 대상으로 논의용 표지를 생성합니다. 이 단계의 최초 제안 생성은 현재 12열 자료, HEAD, 판정 목록, 사전 사본을 변경하지 않습니다. 이후 사용자 채택·적용 단계와 구별합니다. 기존 재판정의 사전 근거를 실제 항목·어의·문형과 다시 대조하고 현재 주어 연결을 따로 셉니다.

```sh
python3 scripts/propose_auxiliary_policy.py \
  --result output/penn-dependency-deprel \
  --head-result output/penn-dependency-heads \
  --dictionary "$SEJONG_DICTIONARY" \
  --stdict output/penn-auxiliary-rejudgment/stdict/entries.json \
  --out output/penn-auxiliary-policy-proposals
```

출력 `proposals.csv`와 `proposals.jsonl`에는 전체 2,774건의 원래 미정 사유·현재 HEAD·권고 표지·정의 확장 여부·사전 근거·대안·적용 상태를 기록합니다. `dictionary-proposal-links.jsonl`은 같은 용례를 출처·split·논항 범위와 사전 후보에 연결한 별도 제안 목록입니다. 기존 사전 용례를 덮어쓰지 않습니다. `validation.json`은 전체 대상 포함과 기존 산출물의 보존을 검사합니다.

최초 ccomp 제안은 기능핵이 취하는 서술 보충부까지 포함하는 정의 확장안입니다. 이후 사용자가 채택하여 2,774건에 적용했습니다. 최초 제안 목록은 당시 상태로 보존하며 현재 적용 여부는 아래 적용 원장과 실제 12열을 따릅니다. 전체 건별 자료는 Git에 포함하지 않으며, 공개 집계와 구성별 대표 예문만 보존합니다.

공개 보고서만으로 [논의안 웹 문서](https://jungyeul.github.io/LDC2023T05-revised/auxiliary-policy-proposals.html)와 [GitHub 문서](https://github.com/jungyeul/LDC2023T05-revised/blob/main/AUXILIARY_POLICY_PROPOSALS.md)를 다시 만들 때는 `python3 scripts/propose_auxiliary_policy.py`를 실행합니다.


## 새로운 UD 가이드라인과 현재 미부착 집계

새로 정의하거나 기존 「다시 쓰는 한국어 UD 주석 지침」에서 구분하지 못해 제시하는 내용은 [새로운 UD 가이드라인](https://github.com/jungyeul/LDC2023T05-revised/blob/main/NEW_UD_GUIDELINES.md)에 누적합니다. 문서 원문은 `scripts/build_new_ud_guidelines.py`의 항목별 내용과 함께 갱신하여 사이트 재생성 때 제안이 소실되지 않도록 합니다. 기존 공개 k-ud-deprel 사이트는 수정하지 않습니다.

```sh
python3 scripts/build_new_ud_guidelines.py \
  --result output/penn-dependency-deprel \
  --proposals output/penn-auxiliary-policy-proposals/proposals.jsonl \
  --out output/penn-new-ud-guidelines
```

모든 현재 자료의 12열 `_`를 읽고 기존 검토 기록과 일대일 대조합니다. `unassigned.csv`에는 후속 재판정까지 반영한 현재 미부착 113건을 기록합니다. 적용된 보조용언 2,774건과 인용 내부 1,374건은 미부착 목록에서 제외합니다. `summary.json`과 `validation.json`은 집계와 자료 보존 검사입니다. 기존 HEAD·DEPREL·사전·PropBank는 변경하지 않습니다.

공개 집계와 대표 예문만 Git에 기록합니다. 전체 원문 목록은 별도 출력에 보존합니다. 공개 보고서로 문서를 재생성할 때는 `python3 scripts/build_new_ud_guidelines.py`를 실행합니다.


## 채택한 보조용언 ccomp 기준의 적용

최초 제안 생성 뒤에 아래 단계를 실행합니다. 적용 대상은 그때의 제안 목록에 포함된 2,774건으로 고정하며 현재 HEAD·원래 11열·대상 밖 표지는 유지합니다. `target-before.jsonl`에는 적용 직전 판정을 보존합니다. 이미 적용한 상태에서는 보존 검증만 다시 수행합니다.

```sh
python3 scripts/apply_auxiliary_ccomp.py \
  --result output/penn-dependency-deprel \
  --proposals output/penn-auxiliary-policy-proposals/proposals.jsonl \
  --work output/penn-auxiliary-ccomp-application
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/validate_auxiliary_rejudgment.py \
  --result output/penn-dependency-deprel --work output/penn-auxiliary-rejudgment \
  --dictionary "$SEJONG_DICTIONARY"
python3 scripts/validate_deprel_assessment.py \
  --source output/penn-dependency-heads --out output/penn-dependency-deprel
python3 scripts/build_deprel_assessment.py --result output/penn-dependency-deprel
python3 scripts/build_auxiliary_rejudgment.py --result output/penn-dependency-deprel
python3 scripts/build_auxiliary_adoption.py \
  --result output/penn-dependency-deprel --work output/penn-auxiliary-ccomp-application
python3 scripts/build_new_ud_guidelines.py \
  --result output/penn-dependency-deprel \
  --proposals output/penn-auxiliary-policy-proposals/proposals.jsonl \
  --out output/penn-new-ud-guidelines
python3 scripts/build_site.py --result output/penn-dependency-heads
```

적용 결과는 `auxiliary-policy-adoption.jsonl`, 집계는 `auxiliary-policy-adoption-summary.json`, 보존 검사는 `auxiliary-policy-adoption-validation.json`입니다. `output/penn-auxiliary-ccomp-application/applied.csv`에서 전체 적용 목록을 확인할 수 있습니다. 같은 용례 2,774건의 적용 상태·정의·근거는 사전 사본에도 연결합니다. 원래 사전과 기존 의미역은 변경하지 않습니다.


## 열거 쉼표의 뒤 접속항 HEAD

이 단계는 앞선 HEAD·DEPREL 및 ccomp 적용 뒤에 실행합니다. 마지막 접속항 대표 핵과 모든 내용어 간선·형태·품사·DEPREL은 유지하고, 열거 구분 쉼표의 11열만 뒤 접속항 핵으로 바꿉니다. `head_changes` 헤더는 원래 HEAD와의 실제 차이 수로 갱신합니다.

```sh
python3 scripts/revise_enumeration_commas.py \
  --result output/penn-dependency-heads --work output/penn-enumeration-commas
python3 scripts/apply_enumeration_commas.py \
  --heads output/penn-dependency-heads --deprel output/penn-dependency-deprel \
  --work output/penn-enumeration-commas
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/apply_enumeration_commas.py \
  --heads output/penn-dependency-heads --deprel output/penn-dependency-deprel --validate
python3 scripts/audit_punctuation_heads.py --result output/penn-dependency-heads
python3 scripts/audit_guideline_heads.py \
  --result output/penn-dependency-heads --guide "$K_UD_GUIDE_HTML"
python3 scripts/build_enumeration_comma_report.py \
  --heads output/penn-dependency-heads --work output/penn-enumeration-commas
python3 scripts/build_deprel_assessment.py --result output/penn-dependency-deprel
python3 scripts/build_auxiliary_rejudgment.py --result output/penn-dependency-deprel
python3 scripts/build_auxiliary_adoption.py \
  --result output/penn-dependency-deprel --work output/penn-auxiliary-ccomp-application
python3 scripts/build_new_ud_guidelines.py \
  --result output/penn-dependency-deprel \
  --proposals output/penn-auxiliary-policy-proposals/proposals.jsonl \
  --out output/penn-new-ud-guidelines
python3 scripts/build_site.py --result output/penn-dependency-heads
```

전수 점검은 `comma-audit.jsonl`, 접속 범위와 사전 근거는 `enumeration-plan.jsonl`에 기록합니다. `resources/enumeration-comma-source-reviews.json`에는 기존 접속 목록 밖의 521개 원본 검토를 문장 ID·토큰·범위·HEAD 보호 조건으로 보존합니다. 전체 문장 목록은 Git에 포함하지 않습니다.

적용 원장은 두 자료 폴더의 `enumeration-comma-revision.jsonl`입니다. `enumeration-all.csv`는 열거 1,889건, `HEAD-changes.csv`는 실제 수정 1,886건입니다. 이미 맞는 3건과 비열거 353건은 보존합니다. 원래 SYM으로 표기되었지만 이미 뒤 핵에 연결된 당, 정기관들이의 쉼표도 품사·HEAD를 그대로 두고 확인한 집합에 포함합니다.

검증은 수정 HEAD를 되돌렸을 때 이전 두 코퍼스 파일과 전체 판정 기록이 정확히 복원되는지 확인하고, 현재 그래프·두 자료의 동일성·모든 DEPREL 보존을 별도로 확인합니다. 이전 단계의 동결 HEAD 검증은 그 단계의 증거로 보존하며 이후 검증 호출은 이 허가된 수정의 보존 증명과 결합합니다. 사전 사본의 `enumeration_punctuation_examples`에 같은 용례를 추가하고 원래 사전 항목·예문·PropBank는 유지합니다.

## 인용 내부 관계표지의 사전·원본 재판정

열거 쉼표 수정 이후의 12열 자료에서 인용 내부 미정 1,374건을 고정한다. 현재 HEAD와 원래 11열·헤더, 대상 밖 표지, 원본 Penn 및 기존 PropBank는 보존한다.

```sh
python3 scripts/rejudge_quotation_deprels.py \
  --result output/penn-dependency-deprel --source output/penn-dependency-heads \
  --work output/penn-quotation-rejudgment --dictionary "$SEJONG_DICTIONARY" --prepare
python3 scripts/snapshot_stdict_entries.py \
  --terms output/penn-quotation-rejudgment/stdict-terms.json \
  --out output/penn-quotation-rejudgment/stdict --workers 4
python3 scripts/snapshot_stdict_entries.py \
  --terms output/penn-quotation-rejudgment/stdict-marker-terms.json \
  --out output/penn-quotation-rejudgment/stdict-markers --workers 4
python3 scripts/rejudge_quotation_deprels.py \
  --result output/penn-dependency-deprel --source output/penn-dependency-heads \
  --work output/penn-quotation-rejudgment --propbank "$PENN_PROPBANK" \
  --penn "$PENN_ORIGINAL_TREES" --dictionary "$SEJONG_DICTIONARY"
python3 scripts/rejudge_quotation_deprels.py \
  --result output/penn-dependency-deprel --source output/penn-dependency-heads \
  --work output/penn-quotation-rejudgment --apply
python3 scripts/build_quotation_rejudgment.py \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-quotation-rejudgment --link
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/rejudge_quotation_deprels.py \
  --result output/penn-dependency-deprel --source output/penn-dependency-heads --validate
python3 scripts/build_quotation_rejudgment.py \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-quotation-rejudgment
python3 scripts/build_new_ud_guidelines.py \
  --result output/penn-dependency-deprel \
  --proposals output/penn-auxiliary-policy-proposals/proposals.jsonl \
  --out output/penn-new-ud-guidelines
python3 scripts/build_deprel_assessment.py --result output/penn-dependency-deprel
python3 scripts/build_site.py --result output/penn-dependency-heads
```

표준국어대사전 조회의 오류가 남으면 해당 조회를 재실행하고 오류가 없음을 확인한 뒤 판정한다. `고`의 기본 검색 첫 페이지에는 명사 동음이의어만 나타날 수 있으므로 판정기는 전체 검색 결과에서 인용 조사 항목을 추가 확인한다. `이다`의 어휘 동음이의어를 문법적 계사와 혼동하지 않는다. 활용 원형 복원과 복합 술어의 구성 본용언 조회는 원래 형태소열의 수정과 구별한다.

`plan.jsonl`과 `decisions.csv`에 1,374건의 실제 문장·외부 지배소·원본 범위·가능 사전 문형·표준국어대사전 항목·판정 이유를 기록한다. 원본 .fid와 보존 PARSE의 일치는 112파일·5,010문장 전체에서 확인한다. 문형 후보를 조회했다는 사실과 유일 어의 확정은 구별한다. `resources/quotation-nominal-deprel-reviews.json`은 명사 보어 9건의 개별 판정과 통제 근거이다.

내용절 1,312건과 명사형 인용 발화 단편 3건은 ccomp, 명사 이차 서술 6건은 xcomp, 이름·제목 수식 53건은 nmod이다. 마지막 두 관계도 현재 인용 기능핵을 중개하는 방향으로 기록하며 표준 UD의 내용어 핵 방향과 구별한다. 원본 NP를 S로 바꾸거나 빈 노드·새 의미역을 추가하지 않는다. 명사 평가 자리가 사전에 별도로 없거나 전체 복합 술어가 사전에 없으면 그 한계를 판정 근거에 남긴다.

현재 자료의 `quotation-rejudgment.jsonl`과 `quotation-rejudgment-validation.json`에서 적용 원장과 보존 검사를 확인한다. 수정 전 자료와 전체 판정 기록을 정확히 복원하여 대상 밖 표지·모든 HEAD·원래 열·헤더의 보존을 검증한다. 사전 사본의 `quotation_relation_examples`와 `dependency_deprel_examples`에 같은 용례를 연결하고 기존 항목·예문은 보존한다. 전체 코퍼스·사전 페이지·전체 문장 목록은 Git에 포함하지 않는다. 인용 내부 판정 직후 미부착은 3,773건이었다. 후속 HEAD 유지 단계에서는 113건이 남았으나 마지막 HEAD·DEPREL 재판정에서 모두 처리했다. 현재 `output/penn-new-ud-guidelines/unassigned.csv`에는 자료 행이 없다.


## 남은 DEPREL의 사전·원본 재판정

현재 HEAD·원래 11열·문장 헤더와 대상 밖 관계표지를 보존한 채 3,773건 중 3,660건에 부착했다. 113건은 현재 HEAD와 원본 지배 범위의 대응을 확정하기 어려워 `_`와 이유를 남겼다. `RESIDUAL_DEPREL_REJUDGMENT.md`에 기준·유형별 집계·대표 예문을 기록했다. 원래 소스 파일 이름·순서와 split은 유지한다.

```sh
python3 scripts/rejudge_residual_deprels.py \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --propbank "$PENN_PROPBANK" --harmonised "$PENN_HARMONISED" \
  --dictionary "$SEJONG_DICTIONARY" --work output/penn-residual-deprel-rejudgment --prepare
```

준비 단계의 `features.jsonl`에는 모든 대상의 세종사전 조회·Penn 원본 및 통합 투사·기존 PropBank를 보존한다. 표준국어대사전 조회는 실제 종속 술어, 현재 핵과 첫 외부 지배 술어의 원형, 원형 복원 후보, 문법 성분·의존명사를 포함한다. `collect_residual_dictionary.py`로 `stdict-terms.json`의 항목을 조회한다. 재조회에는 `--reuse`를 사용하고, 조회 실패는 부재로 취급하지 않고 다시 조회한다. 여러 완료 조회를 합칠 때는 같은 스크립트의 `--merge --reuse <entries.json>`을 사용한다. 전체 사전 페이지와 조회 결과는 비공개 출력에 보존한다.

```sh
python3 scripts/collect_residual_dictionary.py \
  --terms output/penn-residual-deprel-rejudgment/stdict-terms.json \
  --out output/penn-residual-deprel-rejudgment/stdict --workers 8
python3 scripts/rejudge_residual_deprels.py \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --propbank "$PENN_PROPBANK" --penn "$PENN_RAW_TREES" \
  --dictionary "$SEJONG_DICTIONARY" --work output/penn-residual-deprel-rejudgment
python3 scripts/rejudge_residual_deprels.py \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-residual-deprel-rejudgment --apply
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/validate_deprel_assessment.py \
  --source output/penn-dependency-heads --out output/penn-dependency-deprel
python3 scripts/publish_residual_rejudgment.py --result output/penn-dependency-deprel
python3 scripts/build_deprel_assessment.py --result output/penn-dependency-deprel
python3 scripts/build_new_ud_guidelines.py \
  --result output/penn-dependency-deprel \
  --proposals output/penn-auxiliary-policy-proposals/proposals.jsonl \
  --out output/penn-new-ud-guidelines
python3 scripts/build_site.py --result output/penn-dependency-heads
```

`resources/residual-deprel-adjudications.json`에는 개별 원본 검토가 필요한 파생·수량·명명·인용 사례를 기록한다. 사전 어의의 유일 확정과 표지 판정을 구별하며 원래 PropBank 역할은 추가하거나 수정하지 않는다. 사전 사본의 `residual_relation_examples`에는 3,773건 모두, `dependency_deprel_examples`에는 해당 용례의 최신 표지를 기록한다. 입력 사전의 원래 항목·예문은 그대로이다. 검증은 수정 전 전체 자료·판정 원장의 정확한 복원, 실제 12열과 원장 대응, 모든 HEAD·원래 11열·헤더·대상 밖 표지 보존과 `_` 목록의 완전 일치를 확인한다. 공개 집계는 독립 수작업 정답률을 뜻하지 않는다.

## 마지막 113건의 HEAD·DEPREL 판정

이 단계에서는 사용자가 HEAD 수정도 허가했습니다. 앞선 HEAD 유지 단계에서 보류했던 113건 모두를 판정했고 현재 미부착은 0건입니다. 대상 HEAD 99건을 수정하고 14건은 유지했습니다. 연결 일관성을 위한 동반 수정은 34건이며 이 중 HEAD 수정은 30건입니다. 전체 147개 토큰의 근거는 `resources/open-head-deprel-adjudications.json`에 있습니다. 각 토큰의 직전 HEAD·표지·표면형을 확인하므로 다른 자료에 조용히 덮어쓰지 않습니다.

원래 10열과 파일명·토큰·ID·split·빈 노드 비추가·기존 의미역은 보존합니다. 수정 HEAD는 11열 자료층과 12열 자료층에 동일하게 반영하고 관계표지는 12열에 부착합니다. `# head_changes`는 실제 원래 HEAD와 최종 HEAD 차이에 맞춰 다시 계산합니다. 이전 HEAD 유지 검사는 이전 단계의 증명으로 보존합니다.

```sh
python3 scripts/rejudge_open_heads.py --prepare \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-open-head-rejudgment --propbank "$PENN_PROPBANK" \
  --harmonised "$PENN_HARMONISED" --dictionary "$SEJONG_DICTIONARY"
python3 scripts/rejudge_open_heads.py --queries \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-open-head-rejudgment --propbank "$PENN_PROPBANK" \
  --harmonised "$PENN_HARMONISED" --dictionary "$SEJONG_DICTIONARY" \
  --penn "$PENN_ORIGINAL_TREES"
python3 scripts/collect_residual_dictionary.py \
  --terms output/penn-open-head-rejudgment/stdict-terms.json \
  --out output/penn-open-head-rejudgment/stdict \
  --reuse output/penn-residual-deprel-rejudgment/stdict/entries.json
python3 scripts/rejudge_open_heads.py --plan \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-open-head-rejudgment --propbank "$PENN_PROPBANK" \
  --harmonised "$PENN_HARMONISED" --dictionary "$SEJONG_DICTIONARY" \
  --penn "$PENN_ORIGINAL_TREES"
python3 scripts/rejudge_open_heads.py --apply \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-open-head-rejudgment
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/rejudge_open_heads.py --validate \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads
python3 scripts/audit_guideline_heads.py \
  --result output/penn-dependency-heads --guide "$K_UD_GUIDE_HTML"
python3 scripts/publish_open_head_rejudgment.py \
  --result output/penn-dependency-deprel --work output/penn-open-head-rejudgment
python3 scripts/publish_residual_rejudgment.py --result output/penn-dependency-deprel
python3 scripts/build_new_ud_guidelines.py \
  --result output/penn-dependency-deprel \
  --proposals output/penn-auxiliary-policy-proposals/proposals.jsonl \
  --out output/penn-new-ud-guidelines
python3 scripts/build_deprel_assessment.py --result output/penn-dependency-deprel
python3 scripts/build_site.py --result output/penn-dependency-heads
```

127개 표준국어대사전 조회어를 실제로 확인했습니다. 조회용 `가능해지다`와 구성 본용언 `가능하다`·`지다`의 결과를 구별하며 사전 부재를 조회 실패와 혼동하지 않습니다. -뿐만 아니라의 대등 기능은 `아니다`·`뿐`의 사전 기술과 원본 문맥을 결합한 구성 판정입니다. 어의가 하나로 확정되지 않은 경우 가능한 문형을 보존하고 그 상태를 표시합니다.

전체 적용 원장은 `open-head-rejudgment.jsonl`, 사용자 검토용 표는 `output/penn-open-head-rejudgment/decisions.csv`입니다. 사전 사본의 `head_deprel_repair_examples`에 147건 모두를 연결하고 `dependency_deprel_examples`에 최종 HEAD·표지를 반영했습니다. 확인된 어휘 항목의 `dependency_examples`에도 출처·split·논항 범위와 같은 문장을 추가했습니다. 원래 사전 항목과 예문, 앞선 단계의 근거는 보존합니다.

변경 전 전체 CoNLL 파일과 판정 기록을 정확히 복원하여 허가한 147개 토큰과 파생 `head_changes` 헤더 이외의 보존을 검사합니다. 실제 11·12열, 두 자료층과 원장·사전 예문 연결을 대조하고 5,010문장 전체의 단일 루트·순환 부재를 확인합니다. 원본 보존 Penn 3건의 구구조·문법 기능·계층과 기존 PropBank 주석은 그대로이며 빈 술어를 추가하지 않습니다. 이전 보존 검사는 해당 시점의 기록입니다. 현재 0건은 미부착의 해소이지 독립적인 주석 정확도 100%가 아닙니다.


## 분리 표지의 중개 구조

최종 미부착 판정 다음에 분리된 서술 보어·명칭 표지를 재검토합니다. [기준과 실제 예문](https://github.com/jungyeul/LDC2023T05-revised/blob/main/SEPARATED_MARKER_REVISION.md)의 재현 명령을 사용합니다. `--prepare`는 검토 대상과 `stdict-terms.json`을 만들고, 표준국어대사전 조회 도구로 실제 항목과 의미·문법·URL을 `stdict/entries.json`에 확보한 뒤 `--plan --apply`를 실행합니다. 기존 조회 스냅숏은 `collect_residual_dictionary.py --merge`로 재사용할 수 있습니다. `--validate`는 이전 단계 전체 산출물의 정확 복원과 현재 연결을 확인하며, `--report`는 공개 집계와 선별 예문만 재생성합니다. 판정 원장은 `resources/separated-marker-adjudications.json`이고 전체 검토·원본·사전 근거는 별도 출력에 보존합니다.

수정 시 `separated-marker-rejudgment.jsonl`(80행), `separated-marker-reviews.jsonl`(66표지), `separated-marker-validation.json`과 사전 용례 사본을 함께 갱신합니다. 기존 HEAD/DEPREL 판정 원장은 이전 단계의 증거로 보존합니다. 공개 k-ud-deprel 사이트의 원문은 변경하지 않습니다.


## 공통 구성 기준의 Penn 적용

`resources/klue-policy-penn-adjudications.json`에는 사전·원본을 대조한 186개 셀 판정과 후보 보존 이유를 기록합니다. 제목 8구성, 실제 분리 계사 10구성, 공유 술어 52문장, 첫의 수식 범위 1곳과 병렬 인용의 순수 계사 오분류 1곳입니다. 현재 HEAD·DEPREL만 변경하고 원래 10열·토큰·ID·split·구구조·기존 의미역은 보존합니다. `cop`의 기능핵 방향은 현재 지침의 확장 기준입니다.

이미 수정된 자료에서는 `--validate`만 실행합니다. 적용 직전 자료에서 계획을 생성할 때는 표준국어대사전 실제 조회 사본을 작업 폴더의 `stdict/entries.json`에 제공해야 합니다. 확인하지 못한 항목은 계획 단계에서 중단하며 조회된 것으로 기록하지 않습니다. 앞선 분리 표지 단계의 조회 사본을 함께 사용합니다.

```sh
python3 scripts/apply_klue_policy_to_penn.py --plan --apply \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-klue-policy-transfer --dictionary "$SEJONG_DICTIONARY" \
  --propbank "$PENN_PROPBANK" --harmonised "$PENN_HARMONISED"
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/apply_klue_policy_to_penn.py --validate \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads
python3 scripts/audit_guideline_heads.py \
  --result output/penn-dependency-heads --guide "$K_UD_GUIDE_HTML"
python3 scripts/publish_klue_policy_transfer.py --result output/penn-dependency-deprel
python3 scripts/build_new_ud_guidelines.py \
  --result output/penn-dependency-deprel \
  --proposals output/penn-auxiliary-policy-proposals/proposals.jsonl \
  --out output/penn-new-ud-guidelines
python3 scripts/build_site.py --result output/penn-dependency-heads
```

적용 검증은 직전 자료의 정확 복원, 현재 두 층의 동일한 HEAD, 전체 단일 루트·순환 부재, 실제 행·판정 원장·사전 예문 간의 일치를 확인합니다. 원본 보존을 확정한 Penn 3문장은 변경 대상에서 제외합니다. 전체 접속 기록 4,474범위 가운데 공유 술어로 재분석한 6범위와 나머지 접속 4,468범위를 구별합니다. 전수 그래프 검증은 독립 수작업 주석 정확도 평가가 아닙니다.

## 분리 형식형태소와 orphan 재점검

셀별 근거와 이전 값은 `resources/detached-function-adjudications.json`에 있습니다. 새 관계는 원래10열·토큰·split·구구조·기존 의미역을 보존하고11·12열에 적용합니다. 일반 분리 지표는 내부 case와 실제 외부 문법 기능을 구별합니다. 인용절 안에 보조용언이 있으면 그 전체 현재 핵을 지배하며 하위 본용언 관계는 유지합니다.

```sh
python3 scripts/revise_detached_functions.py --plan --apply \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-detached-function-audit --dictionary "$SEJONG_DICTIONARY" \
  --propbank "$PENN_PROPBANK" --harmonised "$PENN_HARMONISED"
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/revise_detached_functions.py --validate \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads
python3 scripts/publish_detached_function_review.py --result output/penn-dependency-deprel
python3 scripts/build_site.py --result output/penn-dependency-heads
```

계획 생성에는 작업 폴더의 `stdict/entries.json`에 실제 사전 조회 근거가 필요합니다. 조회 실패를 사전 부재로 처리하지 않습니다.

## 마지막 접속항 직접 연결

`resources/coordination-star-adjudications.json`은 직전 단계의 토큰·HEAD·표지를 검사한 뒤 기존 conj 사슬의 마지막 대표에 직접 연결합니다. 이전 사슬 보존 기준을 대체하며 원래10열·원본 구구조·의미역·문장부호·다른 논항은 보존합니다.

```sh
python3 scripts/revise_coordination_stars.py --plan --apply \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-coordination-star-audit --dictionary "$SEJONG_DICTIONARY" \
  --propbank "$PENN_PROPBANK" --harmonised "$PENN_HARMONISED"
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/revise_coordination_stars.py --validate \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads
python3 scripts/publish_coordination_stars.py --result output/penn-dependency-deprel
```

작업 폴더의 `stdict/entries.json`에는 실제 조회한 표준국어대사전 근거가 필요합니다. 전체 자료와 원장은 Git에 포함하지 않습니다.

## 개체명 내부와 괄호 설명

`resources/name-parenthetical-adjudications.json`은 수정 전 셀을 검사한 뒤 승인된 이름·설명 범위에 적용합니다. 원래10열·토큰·source ID·split·원본 구구조·의미역을 보존합니다.

```sh
python3 scripts/revise_name_parentheticals.py --plan --apply \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads \
  --work output/penn-name-parenthetical-audit --dictionary "$SEJONG_DICTIONARY" \
  --propbank "$PENN_PROPBANK" --harmonised "$PENN_HARMONISED"
python3 scripts/link_deprel_dictionary.py \
  --source output/penn-dependency-heads/sejong-valency-with-penn-dependency-examples.sqlite \
  --result output/penn-dependency-deprel
python3 scripts/revise_name_parentheticals.py --validate \
  --result output/penn-dependency-deprel --heads output/penn-dependency-heads
python3 scripts/publish_name_parentheticals.py --result output/penn-dependency-deprel
```

계획 생성에는 작업 폴더의 `stdict/entries.json`에 실제 사전 확인 근거가 필요합니다. 전체 자료·사전·판정 원장은 Git에 포함하지 않습니다.

## 파일별 의존관계 변경 Beamer

다음 명령은 자료를 수정하지 않고, 원래7·8열과 수정11·12열 중 HEAD 또는 DEPREL이 다른 토큰만 그림으로 표시합니다. 파일별 독립 TeX를 생성하며 이전 간선은 위쪽 copper, 수정 간선은 아래쪽 grassy입니다. 긴 문장은 원래 문장 ID를 유지한 채 여러 장으로 나눕니다. 전체 자료와 발표 파일은 Git 제외 경로에 보관합니다.

```sh
python3 scripts/build_penn_change_beamers.py \
  --source output/penn-dependency-deprel/data \
  --out output/pdf/penn-files-ending-1 \
  --pattern '*1.fid.conllu' --compile
python3 scripts/validate_penn_change_beamers.py \
  --source output/penn-dependency-deprel/data \
  --out output/pdf/penn-files-ending-1 --pdf
```

기존310011.fid의 수동 배치를 그대로 쓰려면 해당 TeX가 있는 폴더를 `--reference`로 지정합니다. 컴파일은 한글 LaTeX–DVI–dvipdfmx 방식이며 각 TeX는 외부 자료 없이 독립적으로 컴파일됩니다.
