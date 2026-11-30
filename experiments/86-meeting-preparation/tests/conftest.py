import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.brief import reset_stores  # noqa: E402
from src.graph import reset_reads  # noqa: E402


@pytest.fixture(autouse=True)
def _clean_runtime():
    reset_stores()
    reset_reads()
    yield
    reset_stores()
    reset_reads()
