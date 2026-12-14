import unittest

import pandas as pd

from services.excel_ofx_converter import ExcelOFXConverter


class OFXNameAndMemoTests(unittest.TestCase):
    def test_name_and_memo(self):
        rows = pd.DataFrame(
            [
                ("Bill Payment ", "House Rent ", "T123 ", "A Smith "),
                ("Payment", None, "T456", "J Jones"),
                ("Transfer", "Bank fee", None, "Savings"),
                ("Deposit", 123, 45.5, None),
            ],
            columns=["Type", "Particulars", "Reference", "Details"],
        )
        rows["Transaction Date"] = "30/05/2026"
        rows["Amount"] = 10

        ofx, _ = ExcelOFXConverter().build_ofx(rows)

        self.assertEqual(
            [line for line in ofx.splitlines() if line.startswith(("<NAME>", "<MEMO>"))],
            [
                "<NAME>A Smith",
                "<MEMO>Bill Payment House Rent T123 A Smith",
                "<NAME>J Jones",
                "<MEMO>Payment T456 J Jones",
                "<NAME>Savings",
                "<MEMO>Transfer Bank fee Savings",
                "<NAME>",
                "<MEMO>Deposit 123 45.5",
            ],
        )
