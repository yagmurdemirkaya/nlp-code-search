"""Build queries, indexed documents and candidate pools from the raw CodeSearchNet files.

Queries are the first docstring paragraph without parameter/return/raise sections; documents are
function code with the docstring removed via `ast` (parse only, regex fallback for unparsable code).
Applies the filters of CLAUDE.md section 3 in order, logs counts, and builds nested pools (seed 42).
"""
