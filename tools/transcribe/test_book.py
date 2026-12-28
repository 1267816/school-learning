import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from book import process, check


class BookTest(unittest.TestCase):
    @patch("book.subprocess.check_output", return_value=b"Pages: 5")
    @patch("book.render", return_value=[])
    def test_resume(self, render, info):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "教材.pdf"
            output = pdf.with_suffix(".md")
            parts = pdf.parent / ".transcribe" / pdf.name / "1-5/parts"
            process(pdf,1,None,None)
            self.assertEqual(render.call_args.args[-2:], (1,4))
            first = parts / "p0001-0004.md"
            first.write_text("<!-- PDF第1页 -->", encoding="utf8")
            with self.assertRaises(ValueError):
                process(pdf,1,None,None)
            first.write_text("".join(f"<!-- PDF第{i}页 -->\n" for i in range(1,5)), encoding="utf8")
            process(pdf,1,None,None)
            self.assertEqual(render.call_args.args[-2:], (5,5))
            with self.assertRaises(ValueError):
                process(pdf,1,None,output)
            last = parts / "p0005-0005.md"
            last.write_text("<!-- PDF第5页 -->\n$x", encoding="utf8")
            with self.assertRaises(ValueError):
                check(last)
            last.write_text("<!-- PDF第5页 -->\n$x$", encoding="utf8")
            process(pdf,1,None,output)
            self.assertEqual(output.read_text(encoding="utf8").count("<!--"),5)
            with self.assertRaises(FileExistsError):
                process(pdf,1,None,output)


if __name__ == "__main__":
    unittest.main()
