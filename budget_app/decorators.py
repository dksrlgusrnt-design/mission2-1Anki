import csv
import sys

from functools import wraps
from collections.abc import Callable
from typing import ParamSpec

P = ParamSpec("P")


def handle_errors(func: Callable[P, int | None]) -> Callable[P, int]:
    """CLI 실행 중 발생하는 공통 오류를 처리하는 데코레이터."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> int:

        try:
            result = func(*args, **kwargs)

            # 반환값이 없으면 정상 종료 코드 반환
            return 0 if result is None else result

        except UnicodeDecodeError:
            print(
                "오류: 파일 인코딩이 올바르지 않습니다.",
                file=sys.stderr
            )
            print(
                "해결 방법: 파일을 UTF-8 형식으로 저장해 주세요.",
                file=sys.stderr
            )
            return 1

        except ValueError as error:
            print(
                f"오류: {error}",
                file=sys.stderr
            )
            print(
                "해결 방법: 입력값과 명령어 옵션을 확인해 주세요.",
                file=sys.stderr
            )
            return 1

        except FileNotFoundError as error:
            print(
                f"오류: 파일을 찾을 수 없습니다: {error}",
                file=sys.stderr
            )
            print(
                "해결 방법: 파일 경로를 확인해 주세요.",
                file=sys.stderr
            )
            return 1

        except PermissionError:
            print(
                "오류: 파일 접근 권한이 없습니다.",
                file=sys.stderr
            )
            print(
                "해결 방법: 파일 읽기 및 쓰기 권한을 확인해 주세요.",
                file=sys.stderr
            )
            return 1

        except csv.Error as error:
            print(
                f"오류: CSV 형식이 올바르지 않습니다: {error}",
                file=sys.stderr
            )
            print(
                "해결 방법: CSV 헤더와 데이터 형식을 확인해 주세요.",
                file=sys.stderr
            )
            return 1

        except OSError as error:
            print(
                f"오류: 파일 처리에 실패했습니다: {error}",
                file=sys.stderr
            )
            print(
                "해결 방법: 파일 경로와 저장 공간을 확인해 주세요.",
                file=sys.stderr
            )
            return 1

        except KeyboardInterrupt:
            print(
                "\n사용자가 실행을 취소했습니다.",
                file=sys.stderr
            )
            return 130

        except EOFError:
            print(
                "오류: 사용자 입력이 중단되었습니다.",
                file=sys.stderr
            )
            print(
                "해결 방법: 명령어를 다시 실행해 주세요.",
                file=sys.stderr
            )
            return 1

    return wrapper
