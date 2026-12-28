import argparse

from budget_app.decorators import handle_errors
from budget_app.services import TransactionService


def positive_int(value):
    """1 이상의 정수만 허용하는 옵션 검사 함수."""

    try:
        number = int(value)

    except ValueError:
        raise argparse.ArgumentTypeError(
            "1 이상의 정수를 입력해 주세요."
        )

    if number <= 0:
        raise argparse.ArgumentTypeError(
            "1 이상의 정수를 입력해 주세요."
        )

    return number


def build_parser():
    """CLI 명령어와 옵션을 정의한다."""

    parser = argparse.ArgumentParser(
        prog="python3 -m budget_app",
        description="Anki의 나만의 용돈 기입장 프로그램"
    )

    # 데이터 저장 경로 설정
    parser.add_argument(
        "--data-dir",
        default="data",
        help="CSV 데이터 저장 경로 (기본값: data)"
    )

    # 하위 명령어 생성
    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # 거래 목록 조회 명령어
    list_parser = subparsers.add_parser(
        "list",
        help="거래 목록 조회",
        description="저장된 거래를 최신순으로 조회합니다."
    )

    list_parser.add_argument(
        "--limit",
        type=positive_int,
        default=None,
        help="조회할 최대 거래 건수"
    )

    return parser


def print_transaction(transaction):
    """거래 한 건을 터미널에 출력한다."""

    transaction_type = (
        "수입" if transaction.type == "income"
        else "지출"
    )

    memo = transaction.memo or "-"
    tags = ", ".join(transaction.tags) or "-"

    print(f"거래 ID: {transaction.id}")
    print(f"날짜: {transaction.date}")
    print(f"유형: {transaction_type}")
    print(f"카테고리: {transaction.category}")
    print(f"금액: {transaction.amount:,}원")
    print(f"메모: {memo}")
    print(f"태그: {tags}")
    print("-" * 40)


def handle_list(args):
    """거래 목록 조회 명령어를 실행한다."""

    service = TransactionService(args.data_dir)

    transactions = service.list_transactions(
        limit=args.limit
    )

    print("===== 거래 목록 =====")

    count = 0

    for transaction in transactions:
        print_transaction(transaction)
        count += 1

    if count == 0:
        print("조회할 거래가 없습니다.")

    print(f"조회된 거래: {count}건")


@handle_errors
def main(argv=None):
    """CLI 프로그램의 메인 실행 함수."""

    parser = build_parser()

    args = parser.parse_args(argv)

    if args.command == "list":
        handle_list(args)

    return 0
