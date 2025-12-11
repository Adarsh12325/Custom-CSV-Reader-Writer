"""
custom_reader.py

CustomCSVReader: a streaming CSV reader implemented as an iterator.
Reads text files and yields rows (lists of strings).
This implementation uses an internal pushback buffer for single-character lookahead,
so it doesn't rely on file.seek().
"""

from typing import List, Optional, TextIO


class CustomCSVReader:
    def __init__(self, file_path: str, encoding: str = "utf-8"):
        self.fp: TextIO = open(file_path, "r", encoding=encoding, newline="")
        # pushback buffer for unread characters (list used like a stack)
        self._pushback = []

        # end-of-file state once we've consumed everything
        self._closed = False

    def __iter__(self):
        return self

    def __next__(self) -> List[str]:
        if self._closed:
            raise StopIteration

        row = self._read_next_row()
        if row is None:
            # no more rows
            self._closed = True
            self.fp.close()
            raise StopIteration
        return row

    # low-level char read with pushback support
    def _read_char(self) -> str:
        if self._pushback:
            return self._pushback.pop()
        ch = self.fp.read(1)
        return ch

    # push a char back so it will be returned by the next _read_char call
    def _unread_char(self, ch: str):
        if ch:
            self._pushback.append(ch)

    def _read_next_row(self) -> Optional[List[str]]:
        field_chars = []
        row = []
        in_quoted = False
        saw_any = False  # whether we've read any char for this row

        while True:
            ch = self._read_char()
            if ch == "":
                # EOF
                if not saw_any and not field_chars and not row:
                    return None  # nothing read at all -> EOF
                # finalize last field and return row
                row.append("".join(field_chars))
                return row

            saw_any = True

            if in_quoted:
                if ch == '"':
                    # possible end of quoted field or escaped quote
                    nxt = self._read_char()
                    if nxt == '"':
                        # escaped quote -> append a single quote to field
                        field_chars.append('"')
                    else:
                        # end of quoted field; nxt is the char after the closing quote
                        in_quoted = False
                        # handle the nxt character as if we just read it outside quotes
                        # push it back so outside-quoted logic processes it
                        self._unread_char(nxt)
                else:
                    # inside quoted field: everything (including newlines and commas) is data
                    field_chars.append(ch)
            else:
                # not in a quoted field
                if ch == ',':
                    row.append("".join(field_chars))
                    field_chars = []
                elif ch == '\n':
                    row.append("".join(field_chars))
                    return row
                elif ch == '\r':
                    # tolerate \r\n (Windows). Peek next char.
                    nxt = self._read_char()
                    if nxt == '\n':
                        row.append("".join(field_chars))
                        return row
                    else:
                        # stray \r: treat it as end-of-row but push back the peeked char
                        self._unread_char(nxt)
                        row.append("".join(field_chars))
                        return row
                elif ch == '"':
                    # start quoted field (even if we already had chars; common CSVs quote the whole field)
                    in_quoted = True
                else:
                    field_chars.append(ch)
