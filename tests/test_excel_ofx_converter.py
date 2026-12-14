"""Direct tests for reusable conversion units and their integration."""

from datetime import datetime
from pathlib import Path
import unittest
from unittest.mock import mock_open, patch

import pandas as pd

from services.excel_ofx_converter import ExcelOFXConverter


MODULE = "services.excel_ofx_converter"


class ExcelOFXConverterTests(unittest.TestCase):
    def setUp(self):
        self.service = ExcelOFXConverter()
        self.frame = pd.DataFrame({
            "Transaction Date": ["05/03/2026", "02/03/2026"],
            "Details": [" Rent ", "Repair"],
            "Reference": [" A1 ", "B2"],
            "Amount": [125.50, -20.25],
        })

    def test_parse_excel_date(self):
        # Ambiguous dates must remain day-first; Excel datetime cells should
        # retain their time so each caller can choose its output precision.
        for value, expected in [
            ("05/03/2026", datetime(2026, 3, 5)),
            (datetime(2026, 3, 5, 14, 30), datetime(2026, 3, 5, 14, 30)),
        ]:
            with self.subTest(value=value):
                self.assertEqual(self.service.parse_excel_date(value), expected)

    def test_parse_excel_date_rejects_invalid_text(self):
        # Bad date text must propagate an error rather than silently selecting
        # a date that could misrepresent the financial transaction.
        with self.assertRaises(ValueError):
            self.service.parse_excel_date("not a date")

    def test_format_ofx_date(self):
        # Date-only fields discard time and zero-pad month/day, including leap day.
        self.assertEqual(
            self.service.format_ofx_date(datetime(2024, 2, 29, 12)), "20240229"
        )

    def test_format_ofx_timestamp(self):
        # Server timestamps must preserve time and zero-pad every component.
        self.assertEqual(
            self.service.format_ofx_timestamp(datetime(2026, 3, 5, 4, 2, 1)),
            "20260305040201",
        )

    def test_format_posted_timestamp(self):
        # Posted dates intentionally use midnight even if the source cell has
        # a time; this protects the converter's existing output convention.
        date = self.service.parse_excel_date(datetime(2026, 3, 5, 14, 30))
        self.assertEqual(self.service.format_posted_timestamp(date), "20260305000000")

    def test_format_amount(self):
        # Preserve sign, two-decimal padding and Python's existing rounding;
        # changing these could alter the monetary values written to OFX.
        for amount, expected in [
            (125.5, "125.50"), (-20.25, "-20.25"), (0, "0.00"),
            (1.125, "1.12"), (1.375, "1.38"), (-0.0, "-0.00"),
        ]:
            with self.subTest(amount=amount):
                self.assertEqual(self.service.format_amount(amount), expected)

    def test_transaction_type(self):
        # Explicitly cover the zero boundary so it stays a deposit, not a payment.
        for amount, expected in [(10, "DEP"), (0, "DEP"), (-1, "PAYMENT")]:
            with self.subTest(amount=amount):
                self.assertEqual(self.service.transaction_type(amount), expected)

    def test_create_fitid(self):
        # IDs retain their old amount representation and row-number suffix;
        # display amount formatting must not change transaction identifiers.
        date = datetime(2026, 3, 5)
        self.assertEqual(self.service.create_fitid(date, -125.5, 1), "2026030512551")
        self.assertEqual(self.service.create_fitid(date, 125.5, 2), "2026030512552")

    def test_build_transaction(self):
        # A single transaction is renderable without a DataFrame; verify the
        # entire record, including trimming and numeric reference conversion.
        text = self.service.build_transaction(
            datetime(2026, 3, 5, 14), -20.25, " Repair ", 123, 2
        )
        self.assertEqual(text,
            "\n<STMTTRN>\n<TRNTYPE>PAYMENT\n\n<DTPOSTED>20260305000000\n"
            "<TRNAMT>-20.25\n<FITID>2026030520252\n<NAME>Repair\n"
            "<MEMO>123\n</STMTTRN>\n"
        )

    def test_build_transactions(self):
        # Aggregation must preserve row order and report chronological bounds
        # even when the spreadsheet rows are not sorted by date.
        text, start, end, count = self.service.build_transactions(self.frame)
        self.assertEqual(count, 2)
        self.assertEqual(start, datetime(2026, 3, 2))
        self.assertEqual(end, datetime(2026, 3, 5))
        self.assertEqual(text.count("<STMTTRN>"), 2)
        self.assertLess(text.index("<NAME>Rent"), text.index("<NAME>Repair"))
        self.assertIn("<FITID>2026030220252\n", text)

    def test_build_ofx(self):
        # Freeze the server clock to verify that statement fields use the right
        # date format while transaction timestamps continue to use midnight.
        with patch(f"{MODULE}.datetime") as clock:
            clock.now.return_value = datetime(2026, 11, 1, 12, 34, 56)
            text, count = self.service.build_ofx(self.frame)
        self.assertEqual(count, 2)
        self.assertIn("<DTSERVER>20261101123456\n", text)
        self.assertIn("<DTSTART>20260302\n<DTEND>20260305\n", text)
        self.assertIn("<DTPOSTED>20260305000000\n", text)
        self.assertEqual(text.count("<DTASOF>20260305\n"), 2)
        self.assertTrue(text.endswith("</OFX>\n"))

    def test_validate_columns_accepts_extra_columns(self):
        # Unrelated spreadsheet columns should not prevent a valid conversion.
        self.frame["Notes"] = "optional"
        self.service.validate_columns(self.frame)

    def test_validate_columns_reports_missing_columns(self):
        # Each required field is independently validated and multiple omissions
        # are reported together in the original column order.
        columns = list(self.frame.columns)
        for missing in [[column] for column in columns] + [columns]:
            with self.subTest(missing=missing):
                with self.assertRaises(Exception) as caught:
                    self.service.validate_columns(self.frame.drop(columns=missing))
                self.assertEqual(str(caught.exception), "Missing columns:\n\n" + "\n".join(missing))

    def test_get_output_path(self):
        # Both supported Excel extensions and multi-dot names must retain their
        # parent directory and stem without accessing the filesystem.
        for source in ["data/rent.xlsx", Path("data/rent.xls"), "data/rent.march.xlsx"]:
            with self.subTest(source=source):
                self.assertEqual(self.service.get_output_path(source), Path(source).with_suffix(".ofx"))

    def test_convert_file(self):
        # Verify that orchestration still reads the requested workbook and
        # writes UTF-8 output beside it after using the extracted helpers.
        with patch(f"{MODULE}.pd.read_excel", return_value=self.frame) as read, \
                patch(f"{MODULE}.open", mock_open()) as output:
            path, count = self.service.convert_file("data/rent.xlsx")
        read.assert_called_once_with("data/rent.xlsx")
        self.assertEqual((path, count), (Path("data/rent.ofx"), 2))
        output.assert_called_once_with(path, "w", encoding="utf-8")
        self.assertIn("<TRNAMT>-20.25\n", output().write.call_args.args[0])

    def test_convert_file_does_not_write_when_validation_fails(self):
        # Validation must occur before opening the destination to avoid
        # truncating a previous conversion when the new workbook is invalid.
        with patch(f"{MODULE}.pd.read_excel", return_value=pd.DataFrame()), \
                patch(f"{MODULE}.open", mock_open()) as output:
            with self.assertRaises(Exception):
                self.service.convert_file("rent.xlsx")
        output.assert_not_called()


if __name__ == "__main__":
    unittest.main()
