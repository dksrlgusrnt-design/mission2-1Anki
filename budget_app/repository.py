import csv
from pathlib import Path
from collections.abc import Iterable, Iterator

from budget_app.models import Transaction, Category, Budget


def read_rows(path: Path, expected_fields: list[str]) -> Iterator[dict[str, str]]:
    """저장된 CSV의 헤더와 행 형식을 확인하고 한 행씩 반환한다."""
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file, strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)) or set(headers) != set(expected_fields):
            raise ValueError(f"{path.name}: CSV 헤더가 올바르지 않습니다.")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path.name} {reader.line_num}행: CSV 열 개수가 올바르지 않습니다.")
            yield row


class TransactionRepository:
    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "transactions.csv"

        if not self.file_path.exists():
            self.file_path.touch()

    def save(self, transaction: Transaction) -> None:
        file_exists = self.file_path.stat().st_size > 0

        with self.file_path.open("a", newline="", encoding="utf-8-sig") as file:
            fieldnames = [
                "id",
                "type",
                "date",
                "amount",
                "category",
                "memo",
                "tags",
            ]

            writer = csv.DictWriter(file, fieldnames=fieldnames)

            if not file_exists:
                writer.writeheader()

            writer.writerow({
                "id": transaction.id,
                "type": transaction.type,
                "date": transaction.date,
                "amount": transaction.amount,
                "category": transaction.category,
                "memo": transaction.memo,
                "tags": ",".join(transaction.tags),
            })

    def load(self) -> Iterator[Transaction]:
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            return

        for row in read_rows(self.file_path, ['id', 'type', 'date', 'amount', 'category', 'memo', 'tags']):
            yield Transaction(
                id=row["id"],
                type=row["type"],
                date=row["date"],
                amount=int(row["amount"]),
                category=row["category"],
                memo=row["memo"],
                tags=row["tags"].split(",") if row["tags"] else [],
            )

    def save_all(self, transactions: Iterable[Transaction]) -> None:
        # 임시 파일에 전체 거래 데이터 저장
        temp_path = self.file_path.with_suffix(".csv.tmp")

        with temp_path.open("w", newline="", encoding="utf-8-sig") as file:
            fieldnames = [
                "id",
                "type",
                "date",
                "amount",
                "category",
                "memo",
                "tags",
            ]

            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for transaction in transactions:
                writer.writerow({
                    "id": transaction.id,
                    "type": transaction.type,
                    "date": transaction.date,
                    "amount": transaction.amount,
                    "category": transaction.category,
                    "memo": transaction.memo,
                    "tags": ",".join(transaction.tags),
                })

        # 저장 완료 후 기존 CSV 파일 교체
        temp_path.replace(self.file_path)


class CategoryRepository:
    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "categories.csv"

        if not self.file_path.exists():
            self.file_path.touch()

    def save(self, category: Category) -> None:
        file_exists = self.file_path.stat().st_size > 0

        with self.file_path.open("a", newline="", encoding="utf-8-sig") as file:
            fieldnames = ["name"]

            writer = csv.DictWriter(file, fieldnames=fieldnames)

            if not file_exists:
                writer.writeheader()

            writer.writerow({
                "name": category.name
            })

    def load(self) -> Iterator[Category]:
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            return

        for row in read_rows(self.file_path, ['name']):
            yield Category(
                name=row["name"]
            )


    def save_all(self, categories: Iterable[Category]) -> None:
        # 임시 파일 경로 생성
        temp_path = self.file_path.with_suffix(".csv.tmp")

        # 전체 카테고리를 임시 파일에 저장
        with temp_path.open(
            "w", newline="", encoding="utf-8-sig"
        ) as file:

            fieldnames = ["name"]

            writer = csv.DictWriter(
                file, fieldnames=fieldnames
            )

            writer.writeheader()

            for category in categories:
                writer.writerow({
                    "name": category.name
                })

        # 저장 완료 후 기존 CSV 파일 교체
        temp_path.replace(self.file_path)


class BudgetRepository:
    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "budgets.csv"

        if not self.file_path.exists():
            self.file_path.touch()

    def save(self, budget: Budget) -> None:
        file_exists = self.file_path.stat().st_size > 0

        with self.file_path.open("a", newline="", encoding="utf-8-sig") as file:
            fieldnames = ["month", "amount"]

            writer = csv.DictWriter(file, fieldnames=fieldnames)

            if not file_exists:
                writer.writeheader()

            writer.writerow({
                "month": budget.month,
                "amount": budget.amount
            })

    def load(self) -> Iterator[Budget]:
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            return

        for row in read_rows(self.file_path, ['month', 'amount']):
            yield Budget(
                month=row["month"],
                amount=int(row["amount"])
            )


    def save_all(self, budgets: Iterable[Budget]) -> None:
        # 임시 파일 경로 생성
        temp_path = self.file_path.with_suffix(".csv.tmp")

        # 전체 예산 데이터를 임시 파일에 저장
        with temp_path.open(
            "w", newline="", encoding="utf-8-sig"
        ) as file:

            fieldnames = ["month", "amount"]

            writer = csv.DictWriter(
                file, fieldnames=fieldnames
            )

            writer.writeheader()

            for budget in budgets:
                writer.writerow({
                    "month": budget.month,
                    "amount": budget.amount
                })

        # 저장 완료 후 기존 CSV 파일 교체
        temp_path.replace(self.file_path)
