from budget_app.models import Transaction
from budget_app.repository import TransactionRepository, CategoryRepository


class TransactionService:
    def __init__(self):
        self.transaction_repo = TransactionRepository()
        self.category_repo = CategoryRepository()

    def add_transaction(self, transaction_type, date, amount, category, memo="", tags=None):
        # 등록된 카테고리 확인
        categories = list(self.category_repo.load())
        category_names = [item.name for item in categories]

        if category not in category_names:
            raise ValueError(f"등록되지 않은 카테고리입니다: {category}")

        # 기존 거래 ID 확인
        transactions = list(self.transaction_repo.load())

        next_id = len(transactions) + 1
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