# Penn Korean 의존구조 패치

[English patch guide](https://github.com/jungyeul/LDC2023T05-revised/blob/main/README.md) · [한국어 배경 및 상세 설명](https://github.com/jungyeul/LDC2023T05-revised/blob/main/README.ko.md)

원래 **Penn Korean Universal Dependency Treebank (LDC2023T05)**의 파일별 `.conllu`를 현재 수정본으로 변환합니다. 원본 자료는 [LDC](https://catalog.ldc.upenn.edu/LDC2023T05)에서 별도로 확보해야 합니다. 패치에는 전체 코퍼스나 원문 문장 목록을 포함하지 않습니다.

## 다운로드와 적용

저장소 최상위의 다음 두 파일을 같은 폴더에 저장합니다.

- [00-penn-korean-dependencies.patch.json.gz](https://github.com/jungyeul/LDC2023T05-revised/raw/refs/heads/main/00-penn-korean-dependencies.patch.json.gz)
- [apply_patch.py](https://github.com/jungyeul/LDC2023T05-revised/raw/refs/heads/main/apply_patch.py)

Python 3.9 이상을 사용합니다. 추가 패키지나 모델, 사전, PropBank, 구구조 자료는 필요하지 않습니다. 명령은 두 파일을 저장한 폴더에서 실행합니다. `--input`에는 원래 112개 `.fid.conllu` 파일이 있는 디렉터리를 지정합니다.

```sh
python3 apply_patch.py --input /path/to/original/data --output ./revised-data
```

출력은 원래 파일명을 유지한 **112개 파일·5,010문장·132,041토큰**입니다. train/dev/test로 합치지 않으며 분할은 문장 헤더의 `split`에 기록합니다. 통합 Penn에 대응하는 4,990문장과 추가 보존 20문장을 구분합니다. 추가 문장은 `dataset_group=additional`, `split=_`로 표시합니다. 출력 디렉터리는 새 경로여야 하며 원본 파일은 덮어쓰지 않습니다.

## 두 출력 형식

기본 `--format audit`는 현재 판정 자료와 바이트 단위로 동일한 **12열** 파일을 복원합니다.

| 열 | 내용 |
| ---: | --- |
| 1–6 | ID, FORM, LEMMA, UPOS, XPOS, FEATS |
| 7–8 | 원래 HEAD, 원래 DEPREL |
| 9–10 | 원래 DEPS, MISC |
| 11–12 | **수정 HEAD, 수정 DEPREL** |

12열의 기존 필드명은 `DEPREL_PROPOSED`이지만 이번 배포본에서는 모든 관계표지가 판정되어 미부착 값은 없습니다. 일부 헤더의 상태 설명은 작업 단계의 기록이며, 현재 수정 주석은 11·12열입니다. 7·8열은 비교를 위한 원래 주석입니다. 원본에 있던 DEPS는 모두 `_`이며 그대로 유지합니다.

일반적인 CoNLL-U 도구에 입력하려면 **표준 10열**을 선택합니다. 수정 HEAD와 DEPREL이 각각 7·8열에 들어갑니다.

```sh
python3 apply_patch.py --input /path/to/original/data --output ./revised-conllu --format conllu
```

두 형식 모두 같은 수정 의존관계를 담습니다. 표준 출력은 원래 HEAD·DEPREL의 병렬 열을 포함하지 않으며, 원래 주석은 사용자가 보유한 입력 파일에 보존됩니다.

## 패치의 범위

- HEAD **19,218셀**, DEPREL **40,716셀**이 원래 주석과 다릅니다.
- 토큰 수·순서, 원래 LEMMA·UPOS·XPOS·FEATS·HEAD·DEPREL·DEPS·MISC를 보존합니다.
- 6문장·12토큰의 `+`/`*PLUS*` 표기 차이에는 통합 자료의 FORM을 사용합니다. 해당 차이는 문장 헤더에도 기록됩니다.
- `text` 헤더 474개의 표기·공백 차이와 출처·분할·정렬 헤더를 복원합니다. 토큰을 추가하거나 삭제하지 않습니다.

일반적인 줄 단위 diff는 모든 행에 추가되는 주석 열 때문에 원문 토큰과 기존 주석을 반복해서 담게 됩니다. 이 패치는 변경된 셀과 헤더 구성 지시만 저장하는 압축 JSON 형식입니다. 따라서 시스템의 `patch` 명령 대신 함께 제공하는 `apply_patch.py`를 사용합니다. 문장 텍스트 변경은 원본 문자열의 복사 범위와 작은 삽입 문자열로 표현합니다.

## 입력 확인과 검증

출력 없이 입력 자료의 일치 여부만 확인할 수 있습니다.

```sh
python3 apply_patch.py --input /path/to/original/data --check
```

파일별 무결성 값과 문장 ID·토큰 수가 모두 일치해야 적용됩니다. UTF-8 BOM과 줄바꿈 방식의 차이는 허용하지만, 다른 자료나 수정된 입력에 추측으로 적용하지 않습니다. 파일 누락·입력 불일치·잘못된 수정 결과가 있으면 중단합니다. 모든 파일을 복원하고 단일 루트·순환 부재·관계표지 완결성을 확인한 뒤에만 출력 디렉터리를 완성합니다.

[전체 검증 결과](https://github.com/jungyeul/LDC2023T05-revised/blob/main/reports/patch-validation.json)는 원본 112개 파일로부터 현재 12열 자료의 정확한 복원, 표준 10열 변환, 입력 보존과 오류 입력 거부를 확인합니다.

## 패치 재생성

판정 자료까지 보유한 개발자는 다음과 같이 패치를 재생성하고 검증할 수 있습니다. 일반 사용자는 이 단계가 필요하지 않습니다.

```sh
python3 scripts/build_release_patch.py \
  --original /path/to/original/data \
  --revised /path/to/adjudicated/data \
  --output 00-penn-korean-dependencies.patch.json.gz

python3 scripts/validate_release_patch.py \
  --original /path/to/original/data \
  --revised /path/to/adjudicated/data
```

원본 자료의 이용 조건은 해당 LDC 배포 조건을 따릅니다. 이 저장소는 원본 코퍼스를 배포하지 않으며, 사용자가 보유한 자료에 적용할 수정 정보와 적용 도구를 제공합니다.
