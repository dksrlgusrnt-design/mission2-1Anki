"""미션 2-1 통합 테스트: 각 테스트는 임시 저장소만 변경한다."""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.streaming import latest_transactions

ROOT = Path(__file__).resolve().parents[1]


class MissionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        for name in ("식비", "급여", "교통비"):
            self.cli("category", "add", "--name", name)

    def cli(self, *args, inputs=None, code=0):
        result = subprocess.run(
            [sys.executable, "-m", "budget_app", "--data-dir", str(self.data), *args],
            cwd=ROOT, input=inputs, capture_output=True, text=True,
            encoding="utf-8", timeout=20)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout + result.stderr

    def add(self, date="2026-12-23", type="expense", category="식비",
            amount="15000", memo="점심 식사", tags="점심,외식"):
        return self.cli("add", inputs="\n".join(
            (date,type,category,amount,memo,tags))+"\n")

    def snapshot(self):
        return {p.name:p.read_bytes() for p in self.data.glob("*.csv")}

    def test_help(self):
        for args in [(),("add",),("list",),("search",),("summary",),
                     ("update",),("delete",),("category",),("category","add"),
                     ("category","list"),("category","remove"),("budget",),
                     ("budget","set"),("import",),("export",)]:
            with self.subTest(args=args):
                self.assertIn("usage:", self.cli(*args,"--help"))

    def test_01_add_and_persist(self):
        self.assertIn("TX-000001", self.add())
        self.assertIn("거래 등록이 완료되었습니다.", self.add(date="2026-12-28"))
        self.assertIn("TX-000002", self.cli("list"))
        self.assertIn("15,000원", self.cli("list"))

    def test_02_list_latest_limit(self):
        self.add(date="2026-12-28")
        self.add(date="2026-12-24")
        self.add(date="2026-12-28")
        out=self.cli("list")
        self.assertLess(out.index("TX-000003"),out.index("TX-000001"))
        self.assertLess(out.index("TX-000001"),out.index("TX-000002"))
        out=self.cli("list","--limit","1")
        self.assertIn("TX-000003",out)
        self.assertNotIn("TX-000001",out)

    def test_03_search_all_filters(self):
        self.add(date="2026-12-22")
        self.add(date="2026-12-28",memo="커피",tags="카페")
        self.add(date="2026-12-27",category="교통비",memo="커피",tags="카페")
        out=self.cli("search","--from","2026-12-25","--to","2026-12-31",
                     "--category","식비","--type","expense","--q","커피","--tag","카페")
        self.assertIn("TX-000002",out)
        self.assertNotIn("TX-000001",out)
        self.assertNotIn("TX-000003",out)

    def test_04_summary_top(self):
        self.add(type="income",category="급여",amount="1000000")
        self.add(amount="40000")
        self.add(category="교통비",amount="10000")
        out=self.cli("summary","--month","2026-12","--top","1")
        self.assertIn("총 수입: 1,000,000원",out)
        self.assertIn("총 지출: 50,000원",out)
        self.assertIn("잔액: 950,000원",out)
        self.assertIn("1. 식비: 40,000원",out)
        self.assertNotIn("교통비:",out)

    def test_05_budget_over(self):
        self.add(amount="15000")
        self.cli("budget","set","--month","2026-12","--amount","10000")
        result=self.cli("summary","--month","2026-12")
        self.assertIn("150.00%",result)
        self.assertIn("예산을 초과했습니다",result)
        self.cli("budget","set","--month","2026-12","--amount","30000")
        result=self.cli("summary","--month","2026-12")
        self.assertIn("50.00%",result)
        self.assertNotIn("예산을 초과했습니다",result)

    def test_06_category_management(self):
        self.cli("category","add","--name","기타")
        self.assertIn("기타",self.cli("category","list"))
        self.cli("category","remove","--name","기타")
        self.assertNotIn("기타",self.cli("category","list"))
        self.add()
        self.cli("category","remove","--name","식비",code=1)
        self.cli("category","add","--name","식비",code=1)

    def test_07_update(self):
        self.add()
        out=self.cli("update","--id","TX-000001","--amount","23000","--memo","수정 메모")
        self.assertIn("거래 수정이 완료되었습니다.",out)
        self.assertIn("23,000원",self.cli("list"))
        self.assertIn("수정 메모",self.cli("list"))
        self.cli("update","--id","TX-999999","--amount","1",code=1)

    def test_08_delete(self):
        self.add()
        self.assertIn("거래 삭제가 완료되었습니다.",self.cli("delete","--id","TX-000001"))
        self.assertIn("조회할 거래가 없습니다",self.cli("list"))
        self.cli("delete","--id","TX-000001",code=1)

    def test_09_import_export(self):
        src=self.root/"in.csv"
        with src.open("w",encoding="utf-8-sig",newline="") as handle:
            writer=csv.writer(handle)
            writer.writerow(["date","type","category","amount","memo","tags"])
            writer.writerow(["2026-12-23","expense","식비",12345,'쉼표, "따옴표"\n줄바꿈',"점심,외식"])
            writer.writerow(["2026-11-01","income","급여",100000,"이전 월","급여"])
        self.cli("import","--from",str(src))
        out=self.root/"out.csv"
        self.cli("export","--month","2026-12","--out",str(out))
        with out.open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["memo"],'쉼표, "따옴표"\n줄바꿈')
        self.assertEqual(rows[0]["tags"],"점심,외식")
        self.cli("export","--month","2026-12","--out",str(out),code=1)
        day=self.root/"day.csv"
        self.cli("export","--from","2026-11-01","--to","2026-11-01","--out",str(day))
        self.assertIn("100000",day.read_text(encoding="utf-8-sig"))

    def test_10_three_csv_files(self):
        self.add()
        self.cli("budget","set","--month","2026-12","--amount","20000")
        self.assertEqual(set(self.snapshot()), {"transactions.csv","categories.csv","budgets.csv"})
        for p in self.data.glob("*.csv"):
            self.assertGreater(p.stat().st_size,0)
        self.assertTrue((ROOT/"README.md").is_file())

    def test_invalid_input_preserves_data(self):
        self.add()
        self.cli("budget","set","--month","2026-12","--amount","20000")
        before=self.snapshot()
        self.cli("add",inputs="2026-02-30\nexpense\n식비\n1000\n\n\n",code=1)
        self.cli("add",inputs="2026-12-01\nexpense\n식비\n-1\n",code=1)
        self.cli("search","--from","2026-12-30","--to","2026-12-01",code=1)
        self.cli("update","--id","TX-000001","--amount","0",code=2)
        self.cli("list","--limit","0",code=2)
        self.cli("budget","set","--month","2026-13","--amount","123",code=1)
        self.assertEqual(before,self.snapshot())

    def test_bad_import_atomic(self):
        self.add()
        before=self.snapshot()
        src=self.root/"invalid.csv"
        src.write_text("date,type,category,amount\n2026-12-01,expense,식비,1000\n2026-12-02,expense,식비,-2\n",encoding="utf-8")
        self.cli("import","--from",str(src),code=1)
        self.assertEqual(before,self.snapshot())
        src.write_bytes(b"date,type,category,amount\n\xff")
        self.cli("import","--from",str(src),code=1)
        self.assertEqual(before,self.snapshot())

    def test_export_protects_source(self):
        self.add()
        p=self.data/"transactions.csv"
        before=p.read_bytes()
        self.cli("export","--month","2026-12","--out",str(p),code=1)
        self.assertEqual(before,p.read_bytes())


    def test_default_list_limit_and_unlimited_search(self):
        repo = TransactionRepository(self.data)
        repo.save_all(
            Transaction(f"TX-{i:06d}", "expense", "2026-12-20", i, "식비")
            for i in range(1, 26)
        )
        self.assertIn("조회된 거래: 20건", self.cli("list"))
        self.assertIn("조회된 거래: 25건", self.cli("list", "--limit", "25"))
        self.assertIn("조회된 거래: 25건", self.cli("search", "--category", "식비"))

    def test_interactive_category_and_empty_store(self):
        for path in self.data.glob("*.csv"):
            path.unlink()
        self.assertIn("category add", self.cli("add", code=1))
        self.cli("category", "add", inputs="식비\n")
        self.assertIn("식비", self.cli("category", "list"))
        self.cli("category", "remove", inputs="식비\n")
        self.assertIn("전체 카테고리: 0개", self.cli("category", "list"))

    def test_empty_month(self):
        self.cli("budget", "set", "--month", "2027-01", "--amount", "100000")
        out = self.cli("summary", "--month", "2027-01")
        self.assertIn("해당 월의 거래가 없습니다", out)
        self.assertIn("예산 사용률: 0.00%", out)
        self.assertIn("총 지출: 0원", out)

    def test_malformed_stored_csv(self):
        p = self.data / "transactions.csv"
        for contents in (
            "wrong,header\n1,2\n",
            "id,type,date,amount,category,memo,tags\nTX-000001,expense,2026-12-01,5000,식비\n",
            "id,type,date,amount,category,memo,tags\ninvalid,expense,2026-12-01,5000,식비,,\n",
        ):
            with self.subTest(contents=contents):
                p.write_text(contents, encoding="utf-8")
                before = p.read_bytes()
                out = self.cli("list", code=1)
                self.assertIn("해결 방법:", out)
                self.assertEqual(before, p.read_bytes())

    def test_option_error_hint(self):
        self.assertIn("해결 방법:", self.cli("list", "--limit", "0", code=2))


class StreamingTests(unittest.TestCase):
    def test_chunk_merge_and_limit(self):
        rows=[Transaction(id=f"TX-{i:06d}",type="expense",
               date=f"2026-12-{i%31+1:02d}",amount=i,category="식비")
               for i in range(1,250)]
        expected=sorted(rows,key=lambda x:(x.date,int(x.id[3:])),reverse=True)
        with patch("budget_app.streaming.CHUNK_SIZE",7),patch("budget_app.streaming.FAN_IN",3):
            self.assertEqual(list(latest_transactions(iter(rows))),expected)
            self.assertEqual(list(latest_transactions(iter(rows),3)),expected[:3])
            self.assertEqual(list(latest_transactions(iter(rows),40)),expected[:40])
            self.assertEqual(list(latest_transactions(iter([]))),[])


if __name__ == "__main__":
    unittest.main()
