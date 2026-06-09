import re


def parse_integrity_error(err) -> str:
    error_cause = str(getattr(err, "__cause__", err))
    if hasattr(err, "__cause__") and err.__cause__ is not None:
        if hasattr(err.__cause__, "args") and err.__cause__.args:
            error_cause = str(err.__cause__.args[0])

    lines = error_cause.split("\n")
    for line in lines:
        if "FOREIGN KEY" in line or "foreign key" in line.lower():
            match = re.search(r"\((\w+)_id\)", line)
            if match:
                return match.group(1) + "_id"
        if "UNIQUE constraint failed" in line:
            parts = line.split(".")
            return parts[-1].strip()
    return "unknown"
