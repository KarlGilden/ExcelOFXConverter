from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path


@dataclass
class TransactionRow:
    Transaction_Date: str = ""
    Processed_Date: str = ""
    Type: str = ""
    Details: str = ""
    Particulars: str = ""
    Code: str = ""
    Reference: str = ""
    Amount: str = ""
    Balance: str = ""

    def __post_init__(self):
        import pandas as pd

        for f in fields(self):
            val = getattr(self, f.name)
            setattr(self, f.name, "" if pd.isna(val) else str(val).strip())


class ExcelOFXConverter:
    @staticmethod
    def parse_excel_date(value):
        """Parse an Excel cell using the existing day-first date convention."""
        import pandas as pd

        return pd.to_datetime(value, dayfirst=True)

    @staticmethod
    def format_ofx_date(date_value):
        """Format a parsed date as YYYYMMDD."""
        return date_value.strftime("%Y%m%d")

    @staticmethod
    def format_ofx_timestamp(date_value):
        """Format a parsed datetime as YYYYMMDDHHMMSS, retaining its time."""
        return date_value.strftime("%Y%m%d%H%M%S")

    def format_posted_timestamp(self, date_value):
        """Use midnight for transaction dates, preserving existing OFX output."""
        return self.format_ofx_date(date_value) + "000000"

    @staticmethod
    def format_amount(amount):
        """Format a numeric amount with two decimal places and its original sign."""
        return f"{amount:.2f}"

    @staticmethod
    def transaction_type(amount):
        """Classify zero and positive amounts as deposits, negatives as payments."""
        return "DEP" if amount >= 0 else "PAYMENT"

    def create_fitid(self, date_value, amount, row_number):
        amount_part = str(abs(amount)).replace(".", "")
        return (
            f"{self.format_ofx_date(date_value)}"
            f"{amount_part}"
            f"{row_number}"
        )
        
    def build_transaction(self, date_value, amount, memo, name, row_number):
        memo = str(memo).strip()
        name = str(name).strip()
        fitid = self.create_fitid(date_value, amount, row_number)
        trntype = self.transaction_type(amount)
        return f"""
<STMTTRN>
<TRNTYPE>{trntype}

<DTPOSTED>{self.format_posted_timestamp(date_value)}
<TRNAMT>{self.format_amount(amount)}
<FITID>{fitid}
<NAME>{name}
<MEMO>{memo}
</STMTTRN>
"""

    def build_transactions(self, df):
        """Build transaction text and collect its date range and row count."""
        transactions = []
        count = 0
        dates = []
        
        valid_fields = {f.name for f in fields(TransactionRow)}    
        for idx, row in df.iterrows():
            clean_row = {
                k.replace(" ", "_"): v 
                for k, v in row.items() 
                if k.replace(" ", "_") in valid_fields
            }
            typed_row = TransactionRow(**clean_row)
            
            date_value = self.parse_excel_date(typed_row.Transaction_Date)
            dates.append(date_value)
            amount = float(typed_row.Amount)
            
            type = typed_row.Type or ""
            particulars = typed_row.Particulars or ""
            details = typed_row.Details or ""
            reference = typed_row.Reference or ""
            
            memo = " ".join(part for part in (type, particulars, reference) if part)
            
            transaction = self.build_transaction(
                date_value, amount, memo, details, idx + 1
            )
            
            transactions.append(transaction)
            count += 1
        return (
            "\n".join(transactions),
            min(dates),
            max(dates),
            count
        )
        
    def build_ofx(self, df):
        transactions, start_date, end_date, count = (
            self.build_transactions(df)
        )
        now = datetime.now()
        ofx = f"""OFXHEADER:100
DATA:OFXSGML
VERSION:102
SECURITY:NONE
ENCODING:USASCII
CHARSET:1252
COMPRESSION:NONE
OLDFILEUID:NONE
NEWFILEUID:NONE

<OFX>
<SIGNONMSGSRSV1>
<SONRS>
<STATUS>
<CODE>0
<SEVERITY>INFO
</STATUS>
<DTSERVER>{self.format_ofx_timestamp(now)}
<LANGUAGE>ENG
</SONRS>
</SIGNONMSGSRSV1>
<BANKMSGSRSV1>
<STMTTRNRS>
<TRNUID>1
<STATUS>
<CODE>0
<SEVERITY>INFO
</STATUS>
<STMTRS>
<CURDEF>NZD
<BANKACCTFROM>
<ACCTTYPE>CHECKING
</BANKACCTFROM>
<BANKTRANLIST>
<DTSTART>{self.format_ofx_date(start_date)}
<DTEND>{self.format_ofx_date(end_date)}
{transactions}
</BANKTRANLIST>
<LEDGERBAL>

<BALAMT>0.00
<DTASOF>{self.format_ofx_date(end_date)}
</LEDGERBAL>
<AVAILBAL>
<BALAMT>0.00
<DTASOF>{self.format_ofx_date(end_date)}
</AVAILBAL>
</STMTRS>
</STMTTRNRS>
</BANKMSGSRSV1>
</OFX>
"""
        return ofx, count

    @staticmethod
    def validate_columns(df):
        """Reject missing required columns before generating or writing OFX."""
        required_columns = [
            "Transaction Date",
            "Details",
            "Reference",
            "Amount"

        ]
        missing = [
            column
            for column in required_columns
            if column not in df.columns
        ]
        if missing:
            raise Exception(
                "Missing columns:\n\n"
                + "\n".join(missing)
            )

    @staticmethod
    def get_output_path(excel_file):
        """Place the OFX file beside the source workbook with the same stem."""
        source_path = Path(
            excel_file
        )
        return (
            source_path.parent
            / f"{source_path.stem}.ofx"
        )

    def convert_file(self, excel_file):
        """Convert an Excel file and return its OFX path and transaction count."""
        # Keep pandas off the desktop startup path until conversion begins.
        import pandas as pd

        df = pd.read_excel(excel_file)
        self.validate_columns(df)
        ofx_text, count = self.build_ofx(df)
        output_file = self.get_output_path(excel_file)
        with open(
            output_file,
            "w",
            encoding="utf-8"
        ) as file:
            file.write(ofx_text)
        return output_file, count
