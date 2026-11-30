import os

from fixture_service import normalize_name


def test_name_from_runtime_environment() -> None:
    assert normalize_name(os.environ["DIOS_SMOKE_NAME"]) == "dios"
