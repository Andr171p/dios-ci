import idna

from fixture_service import normalize_name


def test_normalized_hostname_with_optional_dependency() -> None:
    assert idna.encode(normalize_name(" DIOS.EXAMPLE ")) == b"dios.example"
