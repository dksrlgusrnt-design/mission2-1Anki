import argparse
import sys
from collections.abc import Iterable

from budget_app.models import Transaction

from budget_app.decorators import handle_errors
from budget_app.services import (
    TransactionService,
    CategoryService,
    BudgetService
)


DEFAULT_LIMIT = 20


class BudgetArgumentParser(argparse.ArgumentParser):
    """명령어 입력 오류에도 해결 방법을 함께 제공한다."""

    def error(self, message: str) -> None:
        self.print_usage(file=sys.stderr)
        self.exit(2, f"오류: {message}\n해결 방법: --help로 명령어 사용법을 확인해 주세요.\n")


# 양의 정수 검증
def positive_int(value: str) -> int:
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


# 태그 문자열을 리스트로 변환
def parse_tags(value: str) -> list[str]:
    return [
        tag.strip()
        for tag in value.split(",")
        if tag.strip()
    ]


# CLI 명령어 및 옵션 정의
def build_parser() -> argparse.ArgumentParser:
    parser = BudgetArgumentParser(
        prog="python3 -m budget_app",
        description="Anki의 나만의 용돈 기입장 프로그램"
    )

    parser.add_argument(
        "--data-dir",
        default="data",
        help="CSV 데이터 저장 경로 (기본값: data)"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # list
    list_parser = subparsers.add_parser(
        "list", help="거래 목록 조회"
    )
    list_parser.add_argument(
        "--limit", type=positive_int, default=DEFAULT_LIMIT,
        help=f"최대 조회 건수 (기본값: {DEFAULT_LIMIT})"
    )
    list_parser.set_defaults(handler=handle_list)

    # add
    add_parser = subparsers.add_parser(
        "add", help="수입 및 지출 거래 추가"
    )
    add_parser.set_defaults(handler=handle_add)

    # update
    update_parser = subparsers.add_parser(
        "update", help="기존 거래 수정"
    )
    update_parser.add_argument(
        "--id", required=True, help="거래 ID"
    )
    update_parser.add_argument(
        "--date", help="거래 날짜 (YYYY-MM-DD)"
    )
    update_parser.add_argument(
        "--type", choices=["income", "expense"],
        help="거래 유형"
    )
    update_parser.add_argument(
        "--category", help="카테고리"
    )
    update_parser.add_argument(
        "--amount", type=positive_int, help="금액"
    )
    update_parser.add_argument(
        "--memo", help="메모"
    )
    update_parser.add_argument(
        "--tags", help="태그 (쉼표로 구분)"
    )
    update_parser.set_defaults(handler=handle_update)

    # delete
    delete_parser = subparsers.add_parser(
        "delete", help="거래 삭제"
    )
    delete_parser.add_argument(
        "--id", required=True, help="거래 ID"
    )
    delete_parser.set_defaults(handler=handle_delete)

    # search
    search_parser = subparsers.add_parser(
        "search", help="조건별 거래 검색"
    )
    search_parser.add_argument(
        "--from", dest="from_date",
        help="검색 시작일 (YYYY-MM-DD)"
    )
    search_parser.add_argument(
        "--to", dest="to_date",
        help="검색 종료일 (YYYY-MM-DD)"
    )
    search_parser.add_argument(
        "--category", help="카테고리"
    )
    search_parser.add_argument(
        "--type", choices=["income", "expense"],
        help="거래 유형"
    )
    search_parser.add_argument(
        "--q", help="메모 검색어"
    )
    search_parser.add_argument(
        "--tag", help="태그 검색"
    )
    search_parser.set_defaults(handler=handle_search)

    # summary
    summary_parser = subparsers.add_parser(
        "summary", help="월별 수입 및 지출 통계"
    )
    summary_parser.add_argument(
        "--month", required=True,
        help="조회 월 (YYYY-MM)"
    )
    summary_parser.add_argument(
        "--top", type=positive_int, default=5,
        help="카테고리별 지출 순위 개수"
    )
    summary_parser.set_defaults(handler=handle_summary)

    # category
    category_parser = subparsers.add_parser(
        "category", help="카테고리 관리"
    )

    category_subparsers = category_parser.add_subparsers(
        dest="category_command",
        required=True
    )

    category_add = category_subparsers.add_parser(
        "add", help="카테고리 추가"
    )
    category_add.add_argument(
        "--name", help="카테고리 이름 (생략 시 대화형 입력)"
    )
    category_add.set_defaults(handler=handle_category_add)

    category_list = category_subparsers.add_parser(
        "list", help="카테고리 조회"
    )
    category_list.set_defaults(handler=handle_category_list)

    category_remove = category_subparsers.add_parser(
        "remove", help="카테고리 삭제"
    )
    category_remove.add_argument(
        "--name", help="카테고리 이름 (생략 시 대화형 입력)"
    )
    category_remove.set_defaults(handler=handle_category_remove)

    # budget
    budget_parser = subparsers.add_parser(
        "budget", help="월별 예산 관리"
    )

    budget_subparsers = budget_parser.add_subparsers(
        dest="budget_command",
        required=True
    )

    budget_set = budget_subparsers.add_parser(
        "set", help="월별 예산 설정"
    )
    budget_set.add_argument(
        "--month", required=True, help="예산 월 (YYYY-MM)"
    )
    budget_set.add_argument(
        "--amount", required=True,
        type=positive_int, help="예산 금액"
    )
    budget_set.set_defaults(handler=handle_budget_set)

    # import
    import_parser = subparsers.add_parser(
        "import", help="CSV 거래 가져오기"
    )
    import_parser.add_argument(
        "--from", dest="csv_path",
        required=True, help="가져올 CSV 파일"
    )
    import_parser.set_defaults(handler=handle_import)

    # export
    export_parser = subparsers.add_parser(
        "export", help="CSV 거래 내보내기"
    )
    export_parser.add_argument(
        "--out", required=True, help="출력 CSV 파일"
    )
    export_parser.add_argument(
        "--month", help="조회 월 (YYYY-MM)"
    )
    export_parser.add_argument(
        "--from", dest="from_date",
        help="시작일 (YYYY-MM-DD)"
    )
    export_parser.add_argument(
        "--to", dest="to_date",
        help="종료일 (YYYY-MM-DD)"
    )
    export_parser.set_defaults(handler=handle_export)

    return parser


# 거래 한 건 출력
def print_transaction(transaction: Transaction) -> None:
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


# 거래 목록 공통 출력
def print_transactions(transactions: Iterable[Transaction]) -> None:
    count = 0

    for transaction in transactions:
        print_transaction(transaction)
        count += 1

    if count == 0:
        print("조회할 거래가 없습니다.")

    print(f"조회된 거래: {count}건")


# 거래 목록 조회
def handle_list(args: argparse.Namespace) -> None:
    service = TransactionService(args.data_dir)

    print("===== 거래 목록 =====")

    print_transactions(
        service.list_transactions(limit=args.limit)
    )


# 거래 추가
def handle_add(args: argparse.Namespace) -> None:
    service = TransactionService(args.data_dir)
    category_service = CategoryService(args.data_dir)

    categories = [
        item.name
        for item in category_service.list_categories()
    ]

    if not categories:
        raise ValueError(
            "등록된 카테고리가 없습니다. "
            "category add 명령어로 먼저 등록해 주세요."
        )

    print("===== 거래 추가 =====")

    date = input(
        "거래 날짜 (YYYY-MM-DD): "
    ).strip()

    transaction_type = input(
        "거래 유형 (income/expense): "
    ).strip().lower()

    print("등록된 카테고리: " + ", ".join(categories))

    category = input("카테고리: ").strip()

    try:
        amount = int(input("금액: ").strip())
    except ValueError:
        raise ValueError(
            "금액은 1 이상의 정수로 입력해 주세요."
        )

    if amount <= 0:
        raise ValueError(
            "금액은 1 이상의 정수로 입력해 주세요."
        )

    memo = input("메모 (선택): ").strip()

    tags = parse_tags(
        input("태그 (쉼표로 구분, 선택): ")
    )

    transaction = service.add_transaction(
        transaction_type=transaction_type,
        date=date,
        amount=amount,
        category=category,
        memo=memo,
        tags=tags
    )

    print("거래 등록이 완료되었습니다.")
    print_transaction(transaction)


# 거래 수정
def handle_update(args: argparse.Namespace) -> None:
    service = TransactionService(args.data_dir)

    changes = {}

    for field in (
        "date", "type", "category", "amount", "memo", "tags"
    ):
        value = getattr(args, field)

        if value is not None:
            changes[field] = value

    if not changes:
        raise ValueError(
            "수정할 항목을 하나 이상 입력해 주세요."
        )

    if "tags" in changes:
        changes["tags"] = parse_tags(changes["tags"])

    transaction = service.update_transaction(
        args.id, **changes
    )

    print("거래 수정이 완료되었습니다.")
    print_transaction(transaction)


# 거래 삭제
def handle_delete(args: argparse.Namespace) -> None:
    service = TransactionService(args.data_dir)

    transaction = service.delete_transaction(args.id)

    print("거래 삭제가 완료되었습니다.")
    print_transaction(transaction)


# 거래 검색
def handle_search(args: argparse.Namespace) -> None:
    service = TransactionService(args.data_dir)

    transactions = service.search_transactions(
        from_date=args.from_date,
        to_date=args.to_date,
        category=args.category,
        transaction_type=args.type,
        q=args.q,
        tag=args.tag
    )

    print("===== 거래 검색 결과 =====")
    print_transactions(transactions)


# 월별 통계
def handle_summary(args: argparse.Namespace) -> None:
    service = TransactionService(args.data_dir)

    result = service.monthly_summary(
        args.month, top=args.top
    )

    print("===== 월별 통계 =====")
    print(f"조회 월: {result['month']}")
    print(f"거래 건수: {result['transaction_count']}건")

    if result["transaction_count"] == 0:
        print("해당 월의 거래가 없습니다.")

    print(f"총 수입: {result['total_income']:,}원")
    print(f"총 지출: {result['total_expense']:,}원")
    print(f"잔액: {result['balance']:,}원")

    print(f"===== 카테고리별 지출 TOP {args.top} =====")

    if not result["top_categories"]:
        print("지출 내역이 없습니다.")

    for index, (category, amount) in enumerate(
        result["top_categories"], start=1
    ):
        print(f"{index}. {category}: {amount:,}원")

    print("===== 예산 현황 =====")

    if result["budget_amount"] is None:
        print("설정된 예산이 없습니다.")
    else:
        print(f"설정 예산: {result['budget_amount']:,}원")
        print(f"예산 사용률: {result['budget_usage_rate']:.2f}%")
        print(f"남은 예산: {result['budget_remaining']:,}원")

        if result["budget_exceeded"]:
            print("경고: 설정된 예산을 초과했습니다.")


# 카테고리 추가
def handle_category_add(args: argparse.Namespace) -> None:
    service = CategoryService(args.data_dir)

    name = args.name if args.name is not None else input("카테고리명: ")
    category = service.add_category(name)

    print(f"카테고리 등록 완료: {category.name}")


# 카테고리 조회
def handle_category_list(args: argparse.Namespace) -> None:
    service = CategoryService(args.data_dir)

    print("===== 카테고리 목록 =====")

    count = 0

    for category in service.list_categories():
        count += 1
        print(f"{count}. {category.name}")

    if count == 0:
        print("등록된 카테고리가 없습니다.")

    print(f"전체 카테고리: {count}개")


# 카테고리 삭제
def handle_category_remove(args: argparse.Namespace) -> None:
    service = CategoryService(args.data_dir)

    name = args.name if args.name is not None else input("삭제할 카테고리명: ")
    category = service.remove_category(name)

    print(f"카테고리 삭제 완료: {category.name}")


# 월별 예산 설정
def handle_budget_set(args: argparse.Namespace) -> None:
    service = BudgetService(args.data_dir)

    budget = service.set_budget(
        args.month, args.amount
    )

    print("월별 예산 설정 완료")
    print(f"예산 월: {budget.month}")
    print(f"예산 금액: {budget.amount:,}원")


# CSV 가져오기
def handle_import(args: argparse.Namespace) -> None:
    service = TransactionService(args.data_dir)

    count = service.import_transactions(
        args.csv_path
    )

    print(f"CSV 가져오기 완료: {count}건")


# CSV 내보내기
def handle_export(args: argparse.Namespace) -> None:
    service = TransactionService(args.data_dir)

    count = service.export_transactions(
        args.out,
        month=args.month,
        from_date=args.from_date,
        to_date=args.to_date
    )

    print(f"CSV 내보내기 완료: {count}건")
    print(f"저장 경로: {args.out}")


# 프로그램 메인 실행 함수
@handle_errors
def main(argv: list[str] | None = None) -> int:
    parser = build_parser()

    args = parser.parse_args(argv)

    args.handler(args)

    return 0
