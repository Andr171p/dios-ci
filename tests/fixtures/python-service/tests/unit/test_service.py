from fixture_service import normalize_name


def test_normalize_name() -> None:
    assert normalize_name(" DIOS ") == "dios"
