import csv
from pathlib import Path

from budget_app.models import Transaction, Category, Budget


class TransactionRepository:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "transactions.csv"

        if not self.file_path.exists():
            self.file_path.touch()

    def save(self, transaction):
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

    def load(self):
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            return

        with self.file_path.open("r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for row in reader:
                yield Transaction(
                    id=row["id"],
                    type=row["type"],
                    date=row["date"],
                    amount=int(row["amount"]),
                    category=row["category"],
                    memo=row["memo"],
                    tags=row["tags"].split(",") if row["tags"] else [],
                )
    def save_all(self, transactions):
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
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "categories.csv"

        if not self.file_path.exists():
            self.file_path.touch()

    def save(self, category):
        file_exists = self.file_path.stat().st_size > 0

        with self.file_path.open("a", newline="", encoding="utf-8-sig") as file:
            fieldnames = ["name"]

            writer = csv.DictWriter(file, fieldnames=fieldnames)

            if not file_exists:
                writer.writeheader()

            writer.writerow({
                "name": category.name
            })

    def load(self):
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            return

        with self.file_path.open("r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for row in reader:
                yield Category(
                    name=row["name"]
                )

    def save_all(self, categories):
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
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "budgets.csv"

        if not self.file_path.exists():
            self.file_path.touch()

    def save(self, budget):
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

    def load(self):
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            return

        with self.file_path.open("r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for row in reader:
                yield Budget(
                    month=row["month"],
                    amount=int(row["amount"])
                )

    def save_all(self, budgets):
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
