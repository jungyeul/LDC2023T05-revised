# 자료와 재현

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

[README.md](https://github.com/jungyeul/LDC2023T05-revised/blob/main/README.md)의 명령을 순서대로 실행합니다. 변환 뒤 문장부호·인용 표지 검사를 수행하고, 원본 Penn 파일을 포함한 전체 검증을 통과한 자료로 문서를 생성합니다.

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
