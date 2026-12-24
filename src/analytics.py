from collections import Counter
from csv import DictWriter
from io import StringIO

FIELDS = ["category", "confidence", "x1", "y1", "x2", "y2"]


def summary(rows):
    return (Counter(row["category"] for row in rows),
            sum(row["confidence"] for row in rows) / len(rows) if rows else None)


def report(rows):
    buf = StringIO(newline="")
    writer = DictWriter(buf, FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")
