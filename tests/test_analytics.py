from csv import DictReader
from io import StringIO

import pytest

from src.analytics import FIELDS, report, summary


def test_counts():
    rows = [dict(category=c, confidence=n) for c, n in zip(["car", "bus", "car"], [.6, .7, .8])]
    counts, avg = summary(rows)
    assert counts == {"car": 2, "bus": 1}
    assert avg == pytest.approx(.7)


def test_empty():
    assert summary([]) == ({}, None)
    assert report([]).decode().strip().split(",") == FIELDS


def test_csv():
    row = dict(category="person", confidence=.9, x1=1, x2=9, y1=2, y2=8)
    assert list(DictReader(StringIO(report([row]).decode()))) == [
        {key: str(value) for key, value in row.items()}]
