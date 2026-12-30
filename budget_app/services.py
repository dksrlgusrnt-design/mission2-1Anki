import csv
from pathlib import Path
from datetime import datetime
from calendar import monthrange
from collections.abc import Iterator
from typing import Any, TypedDict

from budget_app.models import Transaction, Category, Budget
from budget_app.repository import (
    TransactionRepository,
    CategoryRepository,
    BudgetRepository
)


class MonthlySummary(TypedDict):
    month: str
    total_income: int
    total_expense: int
    balance: int
    transaction_count: int
    top_categories: list[tuple[str, int]]
    budget_amount: int | None
    budget_usage_rate: float | None
    budget_remaining: int | None
    budget_exceeded: bool | None


class TransactionService:
    def __init__(self, data_dir: str | Path = "data") -> None:
        self.transaction_repo = TransactionRepository(data_dir)
        self.category_repo = CategoryRepository(data_dir)
        self.budget_service = BudgetService(data_dir)

    def add_transaction(
        self, transaction_type: str, date: str, amount: int, category: str,
        memo: str = "", tags: list[str] | None = None
    ) -> Transaction:
        # 등록된 카테고리 확인
        categories = list(self.category_repo.load())
        category_names = [item.name for item in categories]

        if category not in category_names:
            raise ValueError(f"등록되지 않은 카테고리입니다: {category}")

        # 기존 거래 ID 확인
        transactions = list(self.transaction_repo.load())

        # 기존 거래 ID의 최댓값 확인
        max_id = max(
            (int(item.id.split("-")[1]) for item in transactions),
            default=0
        )

        # 새로운 거래 ID 생성
        next_id = max_id + 1
        transaction_id = f"TX-{next_id:06d}"

        # 거래 객체 생성
        transaction = Transaction(
            id=transaction_id,
            type=transaction_type,
            date=date,
            amount=amount,
            category=category,
            memo=memo,
            tags=tags or []
        )

        # 거래 저장
        self.transaction_repo.save(transaction)

        return transaction

    def list_transactions(self, limit: int | None = None) -> Iterator[Transaction]:
        # 전체 CSV를 작은 묶음으로 정렬하고 최신순으로 하나씩 반환
        from budget_app.streaming import latest_transactions

        yield from latest_transactions(self.transaction_repo.load(), limit)

    def update_transaction(self, transaction_id: str, **changes: Any) -> Transaction:
        # 기존 거래 전체 불러오기
        transactions = list(self.transaction_repo.load())

        # 수정할 거래 검색
        for index, transaction in enumerate(transactions):
            if transaction.id == transaction_id:

                # 수정할 거래 객체 생성
                updated_transaction = Transaction(
                    id=transaction.id,
                    type=changes.get("type", transaction.type),
                    date=changes.get("date", transaction.date),
                    amount=changes.get("amount", transaction.amount),
                    category=changes.get("category", transaction.category),
                    memo=changes.get("memo", transaction.memo),
                    tags=changes.get("tags", transaction.tags)
                )

                # 카테고리 유효성 검사
                category_names = [
                    item.name for item in self.category_repo.load()
                ]

                if updated_transaction.category not in category_names:
                    raise ValueError("등록되지 않은 카테고리입니다.")

                # 기존 거래를 수정된 거래로 교체
                transactions[index] = updated_transaction

                # 전체 거래 다시 저장
                self.transaction_repo.save_all(transactions)

                return updated_transaction

        raise ValueError(f"거래를 찾을 수 없습니다: {transaction_id}")

    def delete_transaction(self, transaction_id: str) -> Transaction:
        # 기존 거래 전체 불러오기
        transactions = list(self.transaction_repo.load())

        # 삭제할 거래 검색
        for index, transaction in enumerate(transactions):
            if transaction.id == transaction_id:

                # 해당 거래 삭제
                deleted_transaction = transactions.pop(index)

                # 남은 거래 데이터를 CSV에 다시 저장
                self.transaction_repo.save_all(transactions)

                return deleted_transaction

        raise ValueError(f"거래를 찾을 수 없습니다: {transaction_id}")

    def search_transactions(
        self,
        from_date: str | None = None,
        to_date: str | None = None,
        category: str | None = None,
        transaction_type: str | None = None,
        q: str | None = None,
        tag: str | None = None
    ) -> Iterator[Transaction]:
        # 검색 날짜 유효성 검사
        for date_value in (from_date, to_date):
            if date_value is not None:
                try:
                    parsed_date = datetime.strptime(
                        date_value, "%Y-%m-%d"
                    )

                    if parsed_date.strftime("%Y-%m-%d") != date_value:
                        raise ValueError

                except ValueError:
                    raise ValueError(
                        "검색 날짜는 올바른 YYYY-MM-DD 형식이어야 합니다."
                    )

        # 검색 날짜 범위 검사
        if from_date and to_date and from_date > to_date:
            raise ValueError(
                "검색 시작일은 종료일보다 늦을 수 없습니다."
            )

        # 거래 유형 검사
        if transaction_type is not None:
            if transaction_type not in ("income", "expense"):
                raise ValueError(
                    "거래 유형은 income 또는 expense만 가능합니다."
                )

        # 최신순으로 거래 불러오기
        transactions = self.list_transactions()

        # 검색 조건 확인
        for transaction in transactions:

            if from_date and transaction.date < from_date:
                continue

            if to_date and transaction.date > to_date:
                continue

            if category and transaction.category != category:
                continue

            if transaction_type and transaction.type != transaction_type:
                continue

            if q and q.casefold() not in transaction.memo.casefold():
                continue

            if tag and tag not in transaction.tags:
                continue

            # 모든 검색 조건을 충족하는 거래 반환
            yield transaction

    def monthly_summary(self, month: str, top: int = 5) -> MonthlySummary:
        # 월 형식 유효성 검사
        try:
            parsed_month = datetime.strptime(month, "%Y-%m")

            if parsed_month.strftime("%Y-%m") != month:
                raise ValueError

        except ValueError:
            raise ValueError("조회 월은 YYYY-MM 형식이어야 합니다.")

        # TOP N 입력값 검사
        if type(top) is not int or top <= 0:
            raise ValueError("TOP N은 1 이상의 정수여야 합니다.")

        # 통계 계산에 사용할 변수 초기화
        total_income = 0
        total_expense = 0
        transaction_count = 0
        category_expenses = {}

        # 전체 거래를 하나씩 불러오기
        for transaction in self.transaction_repo.load():

            # 조회하려는 월이 아니면 건너뛰기
            if not transaction.date.startswith(month + "-"):
                continue

            transaction_count += 1

            # 수입 합산
            if transaction.type == "income":
                total_income += transaction.amount

            # 지출 합산
            elif transaction.type == "expense":
                total_expense += transaction.amount

                category = transaction.category

                category_expenses[category] = (
                    category_expenses.get(category, 0)
                    + transaction.amount
                )

        # 카테고리별 지출 금액 내림차순 정렬
        top_categories = sorted(
            category_expenses.items(),
            key=lambda item: (-item[1], item[0])
        )[:top]

        # 해당 월의 예산 조회
        budget = self.budget_service.get_budget(month)

        # 예산 관련 변수 초기화
        budget_amount = None
        budget_usage_rate = None
        budget_remaining = None
        budget_exceeded = None

        # 설정된 예산이 있는 경우
        if budget is not None:
            budget_amount = budget.amount

            # 예산 사용률 계산
            budget_usage_rate = (
                total_expense / budget_amount * 100
            )

            # 남은 예산 계산
            budget_remaining = (
                budget_amount - total_expense
            )

            # 예산 초과 여부 확인
            budget_exceeded = (
                total_expense > budget_amount
            )

        # 월별 통계 결과 반환
        return {
            "month": month,
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": total_income - total_expense,
            "transaction_count": transaction_count,
            "top_categories": top_categories,
            "budget_amount": budget_amount,
            "budget_usage_rate": budget_usage_rate,
            "budget_remaining": budget_remaining,
            "budget_exceeded": budget_exceeded
        }



    def import_transactions(self, csv_path: str | Path) -> int:
        # 가져올 CSV 파일 경로 설정
        csv_path = Path(csv_path)

        # 파일 존재 여부 검사
        if not csv_path.is_file():
            raise ValueError(
                f"CSV 파일을 찾을 수 없습니다: {csv_path}"
            )

        # 등록된 카테고리 확인
        category_names = {
            item.name
            for item in self.category_repo.load()
        }

        # 기존 거래 불러오기
        transactions = list(
            self.transaction_repo.load()
        )

        # 기존 거래 ID 최댓값 확인
        max_id = max(
            (int(item.id.split("-")[1])
             for item in transactions),
            default=0
        )

        # 필수 CSV 필드
        required_fields = {
            "date", "type", "category", "amount"
        }

        # 신규 거래를 임시로 보관할 리스트
        imported_transactions = []

        try:
            with csv_path.open(
                "r", newline="", encoding="utf-8-sig"
            ) as file:

                reader = csv.DictReader(file, strict=True)

                # 중복 CSV 헤더 검사
                fieldnames = reader.fieldnames or []

                if len(fieldnames) != len(set(fieldnames)):
                    raise ValueError(
                        "CSV 헤더에 중복된 필드가 있습니다."
                    )

                # CSV 헤더 유효성 검사
                if not required_fields.issubset(
                    reader.fieldnames or []
                ):
                    raise ValueError(
                        "CSV 필수 필드가 누락되었습니다."
                    )

                # CSV 거래 데이터 검증
                for row in reader:
                    line_number = reader.line_num

                    try:
                        if None in row or any(
                            row[field] is None
                            for field in required_fields
                        ):
                            raise ValueError(
                                "CSV 열 개수가 올바르지 않습니다."
                            )

                        category = row["category"].strip()

                        if category not in category_names:
                            raise ValueError(
                                f"등록되지 않은 카테고리: {category}"
                            )

                        # 금액을 정수로 변환
                        try:
                            amount = int(row["amount"])

                        except ValueError as error:
                            raise ValueError(
                                "금액은 1 이상의 정수로 입력해야 합니다."
                            ) from error

                        # 태그 문자열을 리스트로 변환
                        tags = [
                            tag.strip()
                            for tag in (row.get("tags") or "").split(",")
                            if tag.strip()
                        ]

                        # 신규 거래 ID 생성
                        max_id += 1

                        transaction = Transaction(
                            id=f"TX-{max_id:06d}",
                            type=row["type"].strip(),
                            date=row["date"].strip(),
                            amount=amount,
                            category=category,
                            memo=row.get("memo") or "",
                            tags=tags
                        )

                        imported_transactions.append(
                            transaction
                        )

                    except ValueError as error:
                        raise ValueError(
                            f"CSV {line_number}행 오류: {error}"
                        ) from error

        except UnicodeDecodeError as error:
            raise ValueError(
                "CSV 인코딩 오류: 파일을 UTF-8 형식으로 저장해 주세요."
            ) from error

        except csv.Error as error:
            raise ValueError(
                f"CSV 형식 오류: {error}"
            ) from error

        except OSError as error:
            raise ValueError(
                f"CSV 파일 읽기 실패: {csv_path}. "
                "파일 경로와 읽기 권한을 확인해 주세요."
            ) from error

        # 모든 데이터의 검증이 끝난 후 저장
        if imported_transactions:
            self.transaction_repo.save_all(
                transactions + imported_transactions
            )

        # 등록된 거래 건수 반환
        return len(imported_transactions)



    def export_transactions(
        self,
        csv_path: str | Path,
        month: str | None = None,
        from_date: str | None = None,
        to_date: str | None = None
    ) -> int:
        # 월별 조건과 기간별 조건의 동시 사용 방지
        if month is not None and (
            from_date is not None or to_date is not None
        ):
            raise ValueError(
                "월별 조건과 기간별 조건은 동시에 사용할 수 없습니다."
            )

        # 월별 내보내기 조건 처리
        if month is not None:
            try:
                parsed_month = datetime.strptime(
                    month, "%Y-%m"
                )

                if parsed_month.strftime("%Y-%m") != month:
                    raise ValueError

            except ValueError:
                raise ValueError(
                    "조회 월은 YYYY-MM 형식이어야 합니다."
                )

            # 해당 월의 마지막 날짜 계산
            last_day = monthrange(
                parsed_month.year,
                parsed_month.month
            )[1]

            from_date = f"{month}-01"
            to_date = f"{month}-{last_day:02d}"

        # 기간 조건 필수 검사
        elif from_date is None or to_date is None:
            raise ValueError(
                "조회 월 또는 시작일과 종료일을 입력해 주세요."
            )

        # 출력 파일 경로 설정
        csv_path = Path(csv_path)

        # 원본 데이터 파일 보호
        protected_paths = [
            self.transaction_repo.file_path,
            self.category_repo.file_path,
            self.budget_service.budget_repo.file_path
        ]

        if any(
            csv_path.resolve() == item.resolve()
            for item in protected_paths
        ):
            raise ValueError(
                "원본 데이터 파일에는 내보낼 수 없습니다."
            )

        # 기존 파일 덮어쓰기 방지
        if csv_path.exists():
            raise ValueError(
                f"이미 존재하는 파일입니다: {csv_path}"
            )

        # 기존 검색 기능을 활용하여 거래 조회
        transactions = self.search_transactions(
            from_date=from_date,
            to_date=to_date
        )

        # 날짜 검증 및 첫 번째 거래 조회
        first_transaction = next(transactions, None)

        # 외부 CSV 필드 구성
        fieldnames = [
            "date",
            "type",
            "category",
            "amount",
            "memo",
            "tags"
        ]

        count = 0
        created = False

        try:
            with csv_path.open(
                "x", newline="", encoding="utf-8-sig"
            ) as file:

                created = True

                writer = csv.DictWriter(
                    file, fieldnames=fieldnames
                )

                writer.writeheader()

                # 첫 번째 거래를 포함하여 순차 처리
                transaction = first_transaction

                while transaction is not None:

                    writer.writerow({
                        "date": transaction.date,
                        "type": transaction.type,
                        "category": transaction.category,
                        "amount": transaction.amount,
                        "memo": transaction.memo,
                        "tags": ",".join(transaction.tags)
                    })

                    count += 1

                    transaction = next(
                        transactions, None
                    )

        except OSError as error:
            # 이번 실행에서 생성한 불완전한 파일 제거
            if created:
                try:
                    csv_path.unlink(missing_ok=True)
                except OSError:
                    pass

            raise ValueError(
                f"CSV 파일 저장 실패: {csv_path}. "
                "파일 경로와 쓰기 권한을 확인해 주세요."
            ) from error

        # 내보낸 거래 건수 반환
        return count


class CategoryService:
    def __init__(self, data_dir: str | Path = "data") -> None:
        self.category_repo = CategoryRepository(data_dir)
        self.transaction_repo = TransactionRepository(data_dir)

    def add_category(self, name: str) -> Category:
        # 카테고리 이름의 앞뒤 공백 제거
        name = name.strip()

        # 카테고리 객체 생성 및 유효성 검사
        category = Category(name=name)

        # 기존 카테고리 이름 확인
        category_names = [
            item.name for item in self.category_repo.load()
        ]

        # 중복 등록 방지
        if name in category_names:
            raise ValueError(
                f"이미 등록된 카테고리입니다: {name}"
            )

        # 새로운 카테고리 저장
        self.category_repo.save(category)

        return category

    def list_categories(self) -> Iterator[Category]:
        # 등록된 카테고리를 하나씩 반환
        yield from self.category_repo.load()

    def remove_category(self, name: str) -> Category:
        # 카테고리 이름의 앞뒤 공백 제거
        name = name.strip()

        # 기존 카테고리 전체 불러오기
        categories = list(self.category_repo.load())

        # 삭제할 카테고리 검색
        for index, category in enumerate(categories):
            if category.name == name:

                # 기존 거래에서 사용 중인지 확인
                for transaction in self.transaction_repo.load():
                    if transaction.category == name:
                        raise ValueError(
                            f"사용 중인 카테고리는 삭제할 수 없습니다: {name}"
                        )

                # 카테고리 삭제
                removed_category = categories.pop(index)

                # 남은 카테고리 전체 저장
                self.category_repo.save_all(categories)

                return removed_category

        raise ValueError(
            f"등록되지 않은 카테고리입니다: {name}"
        )


class BudgetService:
    def __init__(self, data_dir: str | Path = "data") -> None:
        self.budget_repo = BudgetRepository(data_dir)

    def set_budget(self, month: str, amount: int) -> Budget:
        # 예산 금액 자료형 검사
        if type(amount) is not int or amount <= 0:
            raise ValueError(
                "예산 금액은 1 이상의 정수여야 합니다."
            )

        # 예산 객체 생성 및 유효성 검사
        budget = Budget(
            month=month,
            amount=amount
        )

        # 기존 예산 불러오기
        budgets = {
            item.month: item
            for item in self.budget_repo.load()
        }

        # 기존 예산 수정 또는 신규 등록
        budgets[month] = budget

        # 전체 예산 저장
        self.budget_repo.save_all(budgets.values())

        return budget

    def get_budget(self, month: str) -> Budget | None:
        # 조회 월 형식 검사
        try:
            parsed_month = datetime.strptime(month, "%Y-%m")

            if parsed_month.strftime("%Y-%m") != month:
                raise ValueError

        except ValueError:
            raise ValueError(
                "조회 월은 YYYY-MM 형식이어야 합니다."
            )

        # 해당 월의 예산 검색
        for budget in self.budget_repo.load():
            if budget.month == month:
                return budget

        # 등록된 예산이 없는 경우
        return None

    def list_budgets(self) -> Iterator[Budget]:
        # 전체 예산을 하나씩 반환
        yield from self.budget_repo.load()
