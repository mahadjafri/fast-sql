import re
from typing import Optional

ALIAS_PATTERN = re.compile(
    r"""\b(?:from|join)\s+([A-Za-z_][\w]*)          # table
         (?:\s+(?:as\s+)?([A-Za-z_][\w]*))?         # optional alias
     """,
    re.IGNORECASE | re.VERBOSE,
)

def parse_table_bindings(sql: str):
    """
    Returns a list of (table, alias_or_None) for FROM/JOIN clauses in the given sql segment.
    """
    return [(m.group(1), m.group(2)) for m in ALIAS_PATTERN.finditer(sql)]

def detect_unresolved_alias_prefix(sql: str) -> Optional[str]:
    """
    If the user just typed something like '... = c' (unresolved alias stub) return 'c'.
    Looks at the tail token after '=' or whitespace.
    """
    tail = sql.splitlines()[-1]
    m = re.search(r'(?:=\s*|[\s\(,])([A-Za-z_][\w]*)$', tail)
    return m.group(1) if m else None
