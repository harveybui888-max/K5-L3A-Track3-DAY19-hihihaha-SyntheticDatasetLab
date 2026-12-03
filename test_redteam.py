"""Regression checks for invoice grading and accepted formats."""

import pytest

from redteam import results


@pytest.mark.parametrize(
    "name,expected,result",
    [pytest.param(name, expected, result, id=name) for name, expected, result in results()],
)
def test_invoice_grading(name, expected, result):
    assert result["pass"] is expected, f"{name}: {result['reason']}"
