"""Property-based foundation tests using Hypothesis."""

import re

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import safe_twin


@pytest.mark.property
@given(ws=st.sampled_from([" ", "\t", "\n", "\r", "\x00"]))
@settings(max_examples=25)
def test_version_string_is_valid_and_whitespace_free(ws: str) -> None:
    """Verify safe_twin.__version__ matches PEP 440 core pattern and has no whitespace."""
    version = safe_twin.__version__
    assert isinstance(version, str)
    assert ws not in version
    assert re.match(r"^\d+\.\d+\.\d+(?:(?:a|b|rc)\d+)?$", version) is not None
