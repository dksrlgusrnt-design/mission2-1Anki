from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Transaction:
    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    def __post_init__(self):
        # 거래 유형 검사
        if self.type not in ("income", "expense"):
            raise ValueError("거래 유형은 income 또는 expense만 가능합니다.")

        # 날짜 형식 및 실제 날짜 검사
        try:
            parsed_date = datetime.strptime(self.date, "%Y-%m-%d")

            if parsed_date.strftime("%Y-%m-%d") != self.date:
                raise ValueError

        except ValueError:
            raise ValueError("날짜는 올바른 YYYY-MM-DD 형식이어야 합니다.")

        # 금액 검사
        if self.amount <= 0:
            raise ValueError("금액은 0보다 큰 양수여야 합니다.")


@dataclass
class Category:
    name: str

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("카테고리 이름은 비워둘 수 없습니다.")


@dataclass
class Budget:
    month: str
    amount: int

    def __post_init__(self):
        try:
            parsed_month = datetime.strptime(self.month, "%Y-%m")

            if parsed_month.strftime("%Y-%m") != self.month:
                raise ValueError

        except ValueError:
            raise ValueError("예산 월은 YYYY-MM 형식이어야 합니다.")

        if self.amount <= 0:
            raise ValueError("예산 금액은 0보다 커야 합니다.")
