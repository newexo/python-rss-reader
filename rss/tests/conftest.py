import pytest
import pathlib

from ..directories import test_data


def _load_xml(name: str) -> str:
    """
    Loads a test RSS XML file from tests/data/, returning text.
    """
    path = pathlib.Path(test_data(name))
    return path.read_text(encoding="utf-8")


@pytest.fixture
def xml_basic():
    """
    Returns the minimal RSS sample as a Unicode string.
    """
    return _load_xml("sample_basic.xml")


@pytest.fixture
def xml_cdata():
    """
    Returns the CDATA/HTML-heavy RSS sample as a Unicode string.
    """
    return _load_xml("sample_with_cdata.xml")


@pytest.fixture
def xml_rbrasher():
    """
    Returns the real rbrasher.com RSS feed as a Unicode string.
    """
    return _load_xml("rbrasher.xml")
