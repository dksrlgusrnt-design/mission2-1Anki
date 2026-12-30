"""최신순 정렬: 작은 묶음으로 정렬하여 임시 파일에 저장한 후 병합한다."""
import json
import heapq
from dataclasses import asdict
from collections.abc import Iterable, Iterator
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory

from budget_app.models import Transaction

CHUNK_SIZE = 1024
FAN_IN = 32


def key(item: Transaction) -> tuple[str, int]:
    # ID가 6자리를 넘어도 올바른 숫자 순서를 유지한다.
    return item.date, int(item.id.split("-")[1])


def write_run(path: Path, items: Iterable[Transaction]) -> None:
    with path.open("w", encoding="utf-8") as file:
        for item in items:
            file.write(json.dumps(asdict(item), ensure_ascii=False) + "\n")


def read_run(path: Path) -> Iterator[Transaction]:
    with path.open(encoding="utf-8") as file:
        for line in file:
            yield Transaction(**json.loads(line))


def merge_runs(paths: list[Path]) -> Iterator[Transaction]:
    readers = [read_run(path) for path in paths]
    try:
        yield from heapq.merge(*readers, key=key, reverse=True)
    finally:
        for reader in readers:
            reader.close()


def latest_transactions(transactions: Iterable[Transaction], limit: int | None = None) -> Iterator[Transaction]:
    """CSV 전체를 메모리에 올리지 않고 최신순으로 반환한다."""
    if limit is not None and (type(limit) is not int or limit <= 0):
        raise ValueError("조회 건수는 1 이상의 정수여야 합니다.")
    if limit is not None and limit <= CHUNK_SIZE:
        yield from heapq.nlargest(limit, transactions, key=key)
        return
    source = iter(transactions)
    first = list(islice(source, CHUNK_SIZE))
    if len(first) < CHUNK_SIZE:
        yield from islice(sorted(first, key=key, reverse=True), limit)
        return
    with TemporaryDirectory(prefix="anki-sort-") as directory:
        root = Path(directory)
        paths = []
        chunk = first
        serial = 0
        while chunk:
            path = root / f"run-{serial}.jsonl"
            serial += 1
            write_run(path, sorted(chunk, key=key, reverse=True))
            paths.append(path)
            chunk = list(islice(source, CHUNK_SIZE))
        while len(paths) > FAN_IN:
            merged_paths = []
            for start in range(0, len(paths), FAN_IN):
                group = paths[start:start + FAN_IN]
                path = root / f"run-{serial}.jsonl"
                serial += 1
                write_run(path, merge_runs(group))
                merged_paths.append(path)
                for old in group:
                    old.unlink()
            paths = merged_paths
        merged = merge_runs(paths)
        try:
            yield from islice(merged, limit)
        finally:
            merged.close()
