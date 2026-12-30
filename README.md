# 나만의 용돈 기입장 프로그램

![Python](https://img.shields.io/badge/Python-3.14.4-3776AB?logo=python&logoColor=white)
![Ubuntu](https://img.shields.io/badge/Ubuntu-WSL-E95420?logo=ubuntu&logoColor=white)
![Git](https://img.shields.io/badge/Git-2.53.0-F05032?logo=git&logoColor=white)
![Test](https://img.shields.io/badge/CLI_Tests-20%2F20_Passed-brightgreen)

> CODYSSEY AI 올인원 과정 | 개인 미션 2-1
>
> Developer: Anki

## 1. 프로젝트 소개

Python을 활용하여 개인의 수입과 지출을 관리하는
CLI(Command Line Interface) 기반 용돈 기입장 프로그램입니다.

이 제출용 패키지는 GUI 웹 서버와 HTML 실습 파일을 포함하지 않습니다.
별도 GUI 실습 HTML은 브라우저에서 연습하기 위한 모의 프로그램이며, 실제 CLI와 데이터를 공유하지 않습니다.

거래 내역 등록, 조회, 수정, 삭제뿐만 아니라
조건별 검색, 월별 통계, 예산 관리 및 CSV 데이터
가져오기와 내보내기 기능을 제공합니다.

별도의 데이터베이스나 외부 라이브러리 없이
Python 표준 라이브러리와 CSV 파일을 활용하여
데이터를 영구적으로 저장하고 관리합니다.

### 개발 목표

- Python 기본 문법 및 객체지향 프로그래밍 학습
- 클래스와 모듈을 활용한 프로그램 구조 설계
- 파일 입출력을 통한 데이터 영구 저장
- argparse를 활용한 CLI 프로그램 구현
- 제너레이터와 데코레이터 활용
- 예외 처리 및 데이터 유효성 검증
- Git과 GitHub를 활용한 소스 코드 관리

## 2. 개발 환경

| 구분 | 사용 환경 |
|---|---|
| 운영체제 | Windows 11 / Ubuntu WSL |
| 개발 언어 | Python 3.14.4 |
| 실행 환경 | Python 가상환경 (.venv) |
| 개발 도구 | Visual Studio Code |
| 버전 관리 | Git 2.53.0 |
| 원격 저장소 | GitHub |
| 데이터 저장 | CSV |
| 외부 라이브러리 | 사용하지 않음 |

## 3. 프로젝트 구조

```text
mission2-1Anki/
├── budget_app/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── models.py
│   ├── repository.py
│   ├── services.py
│   ├── streaming.py
│   ├── decorators.py
│   └── exceptions.py
├── data/
│   ├── transactions.csv
│   ├── categories.csv
│   └── budgets.csv
├── tests/
│   └── test_cli.py
├── .gitignore
├── TEST-RESULTS.txt
└── README.md
```

### 모듈별 역할

| 파일 | 역할 |
|---|---|
| __init__.py | Python 패키지 구성 |
| __main__.py | 프로그램 실행 진입점 |
| cli.py | CLI 명령어, 사용자 입력 및 결과 출력 |
| models.py | 거래, 카테고리, 예산 데이터 모델 |
| repository.py | CSV 데이터 저장 및 조회 |
| services.py | 거래 관리, 검색, 통계 등 핵심 기능 |
| streaming.py | 최신순 조회를 위한 제한 메모리 정렬 및 제너레이터 |
| tests/test_cli.py | 임시 데이터 저장소 기반 통합 테스트 |
| decorators.py | 공통 예외 처리 |
| exceptions.py | 향후 사용자 정의 예외 확장을 위한 파일 |

### 프로그램 실행 구조

```mermaid
flowchart TD
    A[사용자 명령어 입력] --> B[CLI]
    B --> C[Service]
    C --> D[Model]
    C --> E[Repository]
    E --> F[(CSV 데이터)]
    F --> E
    E --> C
    C --> B
    B --> G[실행 결과 출력]
    H[Exception Decorator] -. 예외 처리 .-> B
```

CLI, 서비스, 데이터 저장소의 역할을 분리하여
기능 수정과 유지보수가 용이하도록 구성하였습니다.

## 4. 주요 구현 기능

| 명령어 | 기능 |
|---|---|
| add | 수입 및 지출 거래 등록 |
| list | 거래 목록 최신순 조회 |
| update | 기존 거래 수정 |
| delete | 거래 삭제 |
| search | 조건별 거래 검색 |
| summary | 월별 수입, 지출, 잔액 및 통계 |
| category add | 카테고리 등록 |
| category list | 카테고리 목록 조회 |
| category remove | 카테고리 삭제 |
| budget set | 월별 예산 설정 |
| import | CSV 거래 데이터 가져오기 |
| export | CSV 거래 데이터 내보내기 |

## 5. 설치 및 실행 방법

Python 3.10 이상의 환경을 대상으로 작성하였으며,
기존 개발은 Python 3.14.4 / Ubuntu WSL에서 진행하였고, 이 패키지의 재검증은 Python 3.12.16에서 진행하였습니다.

이미 저장소를 복제했다면 기존 작업 폴더에서 `git pull --ff-only`로 최신 코드를 받습니다. 수정 중인 파일은 먼저 `git status`로 확인합니다.

### 5-1. GitHub 저장소 복제

```bash
git clone https://github.com/dksrlgusrnt-design/mission2-1Anki.git
cd mission2-1Anki
```

### 5-2. Python 가상환경 생성 및 활성화

Ubuntu / WSL 기준입니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

별도의 외부 패키지 설치는 필요하지 않습니다.

### 5-3. 프로그램 실행

```bash
python3 -m budget_app --help
```

각 명령어의 상세 사용 방법은 --help 옵션으로
확인할 수 있습니다.

```bash
python3 -m budget_app add --help
python3 -m budget_app search --help
python3 -m budget_app summary --help
```

### 5-4. 별도 데이터 저장 경로 사용

기본 데이터 저장 경로는 ./data 입니다.

--data-dir 옵션을 사용하면 별도의 저장소를
지정할 수 있습니다. 전역 옵션이므로 명령어 앞에 입력합니다.

```bash
python3 -m budget_app --data-dir ./my_data list
```

데이터 저장 경로와 필요한 CSV 파일이 존재하지 않으면
해당 저장소를 초기화하는 과정에서 자동으로 생성됩니다. 거래 조회/추가 시 세 저장소가 초기화되고, 개별 카테고리/예산 명령은 필요한 저장소만 초기화합니다.

## 6. 명령어 사용 예시

아래 예시는 사용 방법을 설명하기 위한 가상 데이터입니다.
실제 거래 ID는 list 명령어로 확인한 후 사용합니다.

### 6-1. 카테고리 등록

거래를 등록하기 전에 사용할 카테고리를 생성합니다. 초기 카테고리가 없으면 기본값을 자동 생성하지 않고 등록을 안내하며 거래 추가를 막는 방식(미션의 안 B)을 적용합니다. `category add` 또는 `category remove`만 실행하면 대화형으로 이름을 입력하고, `--name`을 주면 옵션 방식으로 실행합니다.

```bash
python3 -m budget_app category add --name 급여
python3 -m budget_app category add --name 식비
python3 -m budget_app category add --name 교통비
```

카테고리 목록 조회:

```bash
python3 -m budget_app category list
```

카테고리 삭제:

```bash
python3 -m budget_app category remove --name 교통비
```

거래에서 사용 중인 카테고리는 삭제할 수 없습니다.

### 6-2. 수입 및 지출 등록

```bash
python3 -m budget_app add
```

실행 후 대화형 입력 방식으로 거래를 등록합니다.

```text
===== 거래 추가 =====
거래 날짜 (YYYY-MM-DD): 2026-12-10
거래 유형 (income/expense): expense
카테고리: 식비
금액: 15000
메모 (선택): 점심 식사
태그 (쉼표로 구분, 선택): 점심,외식
```

- income: 수입
- expense: 지출
- 금액: 1 이상의 정수
- 메모 및 태그: 선택 입력
- 거래 ID: 자동 생성

### 6-3. 거래 목록 조회

```bash
python3 -m budget_app list
```

기본 최신 20건을 조회합니다. 최근 거래 5건 조회:

```bash
python3 -m budget_app list --limit 5
```

거래는 날짜 및 거래 ID를 기준으로 최신순 출력됩니다.

### 6-4. 거래 수정

```bash
python3 -m budget_app update \
    --id TX-000001 \
    --amount 20000 \
    --memo "식사 비용 수정"
```

수정 방식은 미션의 안 A(옵션 기반)로 고정하였습니다. 입력한 옵션에 해당하는 항목만 변경합니다.

수정 가능 항목:

- --date
- --type
- --category
- --amount
- --memo
- --tags

### 6-5. 거래 삭제

```bash
python3 -m budget_app delete --id TX-000001
```

존재하지 않는 거래 ID를 입력하면 오류 메시지를 출력합니다.

### 6-6. 거래 검색

기간별 검색:

```bash
python3 -m budget_app search \
    --from 2026-12-01 \
    --to 2026-12-31
```

카테고리 및 거래 유형 검색:

```bash
python3 -m budget_app search \
    --category 식비 \
    --type expense
```

메모 및 태그 검색:

```bash
python3 -m budget_app search --q 점심
python3 -m budget_app search --tag 외식
```

복합 조건 검색:

```bash
python3 -m budget_app search \
    --from 2026-12-01 \
    --to 2026-12-31 \
    --category 식비 \
    --type expense \
    --q 점심 \
    --tag 외식
```

여러 검색 조건을 동시에 입력하면
모든 조건을 만족하는 거래를 조회합니다.

### 6-7. 월별 통계

```bash
python3 -m budget_app summary --month 2026-12
```

카테고리별 지출 TOP 3 조회:

```bash
python3 -m budget_app summary \
    --month 2026-12 \
    --top 3
```

제공 정보:

- 월별 거래 건수
- 총 수입
- 총 지출
- 잔액
- 카테고리별 지출 순위
- 월별 설정 예산
- 예산 사용률
- 남은 예산
- 예산 초과 경고

### 6-8. 월별 예산 설정

```bash
python3 -m budget_app budget set \
    --month 2026-12 \
    --amount 500000
```

같은 월에 예산을 다시 설정하면 기존 예산을 변경합니다.

예산 현황은 summary 명령어를 통해 확인할 수 있습니다.

### 6-9. CSV 가져오기 (Import)

```bash
python3 -m budget_app import --from sample.csv
```

가져올 CSV 파일의 카테고리는 미리 등록되어 있어야 합니다.

필수 필드와 데이터 유효성을 검사한 후
새로운 거래 ID를 부여하여 저장합니다.

### 6-10. CSV 내보내기 (Export)

월별 내보내기:

```bash
python3 -m budget_app export \
    --month 2026-12 \
    --out december.csv
```

기간별 내보내기:

```bash
python3 -m budget_app export \
    --from 2026-12-01 \
    --to 2026-12-31 \
    --out transactions_export.csv
```

월별 조건 또는 시작일과 종료일을 지정해야 합니다.

원본 데이터 파일 및 이미 존재하는 출력 파일에는
덮어쓰기를 허용하지 않습니다.

## 7. 데이터 저장 구조

모든 데이터는 CSV 형식으로 저장하며
UTF-8 BOM(utf-8-sig) 인코딩을 사용합니다.

### 7-1. transactions.csv

| 필드 | 설명 |
|---|---|
| id | 거래 고유 식별자 |
| type | income 또는 expense |
| date | 거래 날짜 (YYYY-MM-DD) |
| amount | 양의 정수 금액 |
| category | 등록된 카테고리 |
| memo | 거래 메모 |
| tags | 쉼표로 구분된 태그 |

예시:

```csv
id,type,date,amount,category,memo,tags
TX-000001,expense,2026-12-10,15000,식비,점심 식사,"점심,외식"
```

### 7-2. categories.csv

```csv
name
급여
식비
교통비
```

### 7-3. budgets.csv

```csv
month,amount
2026-12,500000
```

### 7-4. Import / Export CSV 형식

```csv
date,type,category,amount,memo,tags
2026-12-10,expense,식비,15000,점심 식사,"점심,외식"
```

필수 필드:

- date
- type
- category
- amount

선택 필드:

- memo
- tags

거래 ID는 Import 과정에서 자동 생성됩니다.

## 8. 핵심 기술 적용

### 8-1. 클래스 및 객체지향 프로그래밍

데이터 모델 클래스:

- Transaction
- Category
- Budget

데이터 저장소 클래스:

- TransactionRepository
- CategoryRepository
- BudgetRepository

서비스 클래스:

- TransactionService
- CategoryService
- BudgetService

각 클래스의 역할을 분리하여 코드의 재사용성과
유지보수성을 높였습니다.

### 8-2. 제너레이터 (Generator)

CSV 데이터 조회와 거래 목록 및 검색 기능에서
yield를 활용하여 데이터를 순차적으로 반환합니다.

최신순 정렬은 작은 limit이면 heapq.nlargest로 필요한 건수만 유지하고,
그 외에는 최대 1,024개 거래씩 임시 파일로 정렬한 뒤 heapq.merge로 병합합니다.
병합 단계에서는 최대 32개 파일씩 처리하며 조회 결과를 하나씩 yield합니다.
따라서 거래 레코드 전체의 메모리 적재를 피합니다.
정렬을 위해 최초 한 건을 출력하기 전 전체 CSV를 읽어야 할 수 있으며, 임시 디스크 공간을 사용합니다.
수정, 삭제, Import 등은 기존 구현을 보존하므로 전체 데이터를 메모리에 적재할 수 있습니다.

### 8-3. 데코레이터 (Decorator)

handle_errors 데코레이터를 프로그램 진입 함수에 적용하여
공통 예외 처리 로직을 분리하였습니다.

예상 가능한 사용자 입력 오류와 파일 처리 오류에 대해
오류 원인과 해결 방법을 안내합니다.

### 8-4. 파일 입출력

Python 표준 라이브러리의 csv와 pathlib을 활용하여
데이터 파일을 생성하고 읽기 및 쓰기를 수행합니다.

거래 수정, 삭제 등 전체 데이터 재저장이 필요한 경우
임시 파일에 기록한 후 기존 파일을 교체합니다.

### 8-5. 타입 힌트 (Type Hint)

```python
def list_transactions(self, limit: int | None = None) -> Iterator[Transaction]:
    yield from latest_transactions(self.transaction_repo.load(), limit)
```

정수 또는 None을 받아 거래 객체를 순차 반환한다는 계약을 표시합니다.
`Transaction`은 dataclass이며, 서비스의 `MonthlySummary`는 TypedDict로 결과의 필드와 자료형을 표현합니다.
저장소의 `read_rows`는 헤더 및 행 검증 후 한 행씩 반환합니다.
타입 힌트는 읽기, IDE 자동완성, 정적 분석에 도움이 되지만 실행 중 검증을 대신하지 않으므로 모델에서 날짜와 금액 검사를 별도로 수행합니다.

### 8-6. CLI 구현

argparse를 활용하여 명령어와 옵션을 정의하고
각 명령어에 해당하는 처리 함수를 연결하였습니다.

## 9. 예외 처리 및 데이터 보호

| 오류 상황 | 처리 방식 |
|---|---|
| 잘못된 날짜 형식 | 오류 메시지 출력 |
| 0 이하 또는 잘못된 금액 | 입력 거부 |
| 잘못된 거래 유형 | 입력 거부 |
| 미등록 카테고리 | 거래 등록 거부 |
| 중복 카테고리 | 등록 거부 |
| 사용 중인 카테고리 삭제 | 삭제 거부 |
| 존재하지 않는 거래 ID | 오류 메시지 출력 |
| 잘못된 CSV 형식 | 가져오기 중단 |
| 존재하지 않는 파일 | 경로 확인 안내 |
| 기존 출력 파일 | 덮어쓰기 방지 |
| 사용자 실행 취소 | 프로그램 종료 |

정상 실행 시 종료 코드 0, 입력 및 파일 처리 오류는 1, 명령어/옵션 오류는 2, Ctrl+C 취소는 130을 반환합니다. 예상 가능한 잘못된 저장 CSV나 명령어 형식에도 원인과 해결 힌트를 출력합니다.

CSV Import는 전체 입력 데이터를 검증한 후 저장하여
입력 검증 오류로 인한 부분 저장을 방지합니다.

## 10. 테스트 결과

- 기존 프로젝트: 기존 개발 중 사용자의 CLI 통합 테스트 43건 통과 기록.
- 최종 CLI 코드: 2026-12-30 Python 3.12.16에서 자동 테스트 20개 통과.
- 별도의 임시 디렉터리를 사용하므로 실제 data/ 파일을 변경하지 않습니다.

실행 방법:

```bash
python3 -m unittest discover -s tests -v
```

| 검증 범위 | 결과 |
|---|---|
| 거래 추가 / 목록 / 검색 / 월별 요약 | 통과 |
| 예산 설정 및 초과 경고 / 카테고리 관리 | 통과 |
| 거래 수정 및 삭제 | 통과 |
| CSV 가져오기 / 내보내기 / 3개 파일 저장 | 통과 |
| 잘못된 입력, 원본 파일 보호, 잘못된 CSV 전체 취소 | 통과 |
| 모든 명령어 도움말 | 통과 |
| 여러 묶음의 최신순 병합 정렬 및 limit | 통과 |
| 기본 조회 20건, 검색 전체 결과, 빈 저장소/월, 카테고리 대화형 | 통과 |
| 손상된 저장 CSV 및 옵션 오류 힌트 | 통과 |

```text
Ran 20 tests
OK
```

## 11. 수행 항목 체크리스트

- [x] Python 개발 환경 및 가상환경 구성
- [x] Git 저장소 및 GitHub 원격 저장소 연결
- [x] 클래스 기반 데이터 모델 구현
- [x] CSV 파일 입출력 및 영구 저장
- [x] 수입 및 지출 거래 등록
- [x] 거래 목록 최신순 조회
- [x] 거래 조회 건수 제한
- [x] 거래 수정 및 삭제
- [x] 기간, 유형, 카테고리별 검색
- [x] 메모 및 태그 검색
- [x] 월별 수입, 지출 및 잔액 계산
- [x] 카테고리별 지출 TOP N 조회
- [x] 카테고리 등록, 조회 및 삭제
- [x] 월별 예산 설정
- [x] 예산 사용률 및 초과 경고
- [x] CSV Import / Export
- [x] 제너레이터 활용
- [x] 데코레이터 활용
- [x] 함수 인자 및 반환값 타입 힌트 적용
- [x] 카테고리 미등록 상태에서 거래 추가 차단 및 등록 안내
- [x] 사용자 입력 검증 및 예외 처리
- [x] CLI 명령어별 도움말 제공
- [x] 별도 데이터 저장 경로 지원
- [x] 기존 프로젝트 CLI 43건 테스트 완료
- [x] 최종 코드의 20개 자동 테스트 통과
- [x] 최신순 조회 스트리밍 개선
- [x] 테스트 중 원본 CSV 데이터 보호
- [x] README 기술 문서 작성

## 12. 미션 필수 기준 최종 검토

| 미션 최종 결과물 | 구현 및 확인 |
|---|---|
| 1. add | 대화형 입력, 거래 ID 출력, CSV 저장 |
| 2. list | 최신순, 기본 20건, --limit, 제한 메모리 정렬 |
| 3. search | 기간/카테고리/유형/메모/태그, 최신순 제너레이터 |
| 4. summary | 수입/지출/잔액/TOP N, 빈 월 안내 |
| 5. budget | 월별 설정, 사용률, 초과 경고 |
| 6. category | 추가/조회/삭제, 사용 중 삭제 차단 |
| 7. update | ID 및 옵션 기반 수정, 누락 ID 오류 |
| 8. delete | ID 기반 삭제, 누락 ID 오류 |
| 9. import/export | CSV 스키마 및 기간 조건, 처리 건수 |
| 10. 필수 구성 | CSV 3개, 실행/저장/명령/스키마 README |

추가 기술 기준: Python 표준 라이브러리만 사용, dataclass 및 클래스,
모듈 분리, yield, 공통 예외 데코레이터, 타입 힌트, 오류 종료 코드.
선택 과제 중 저장 원자성 강화(임시 파일 작성 후 교체)를 적용하였으며,
백업/반복 내역/테이블 출력 보너스 과제는 구현하지 않았습니다.

## 13. 개인 연습 방법

실제 제출 데이터에 영향을 주지 않도록 WSL에서 임시 저장 폴더로 실습합니다.

```bash
PRACTICE_DIR=$(mktemp -d)
python3 -m budget_app --data-dir "$PRACTICE_DIR" category add --name 식비
python3 -m budget_app --data-dir "$PRACTICE_DIR" add
python3 -m budget_app --data-dir "$PRACTICE_DIR" list --limit 3
```

별도 GUI 교육용 HTML은 브라우저 독립 실습용이며, 위 CLI와 저장소를 공유하지 않습니다.

## 14. 향후 개선 방향

- 데이터 백업 및 복원 기능
- 반복 수입 및 지출 자동 등록
- 거래 정렬 옵션 확장
- 대용량 데이터 처리 방식 개선
- 삭제된 거래 ID의 재사용 방지
- 파일 저장 안정성 및 동시 접근 처리 개선
- 사용자 정의 예외 클래스 확장
- 별도 GUI 실습 HTML을 통한 명령어 학습(제출용 CLI에서 분리)

---

CODYSSEY AI 올인원 과정 - 개인 미션 2-1

Developed by Anki
