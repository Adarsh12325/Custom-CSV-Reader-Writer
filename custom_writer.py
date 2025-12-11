"""
custom_writer.py

CustomCSVWriter: writes lists of fields to a CSV file.
It quotes fields containing comma, newline or quote, and escapes quotes as "".
"""

from typing import Iterable, List, Optional, TextIO


class CustomCSVWriter:
    def __init__(self, file_path: str, encoding: str = "utf-8"):
        self.fp: TextIO = open(file_path, "w", encoding=encoding, newline="")

    def _needs_quote(self, value: str) -> bool:
        return any(ch in value for ch in [',', '\n', '\r', '"'])

    def _escape_and_quote(self, value: Optional[str]) -> str:
        if value is None:
            value = ""
        value = str(value)
        if '"' in value:
            # escape quotes by doubling them
            value = value.replace('"', '""')
            return f'"{value}"'
        if self._needs_quote(value):
            return f'"{value}"'
        return value

    def write_row(self, row: Iterable):
        processed = [self._escape_and_quote(str(x) if x is not None else "") for x in row]
        self.fp.write(",".join(processed) + "\n")

    def write_rows(self, rows: Iterable[Iterable]):
        for r in rows:
            self.write_row(r)

    def close(self):
        self.fp.close()
