"""Smoke test: the package imports and exposes a version string.

Guards the project wiring only. No business logic is tested here.
"""

import scam_classifier


def test_package_imports_and_has_version():
    assert isinstance(scam_classifier.__version__, str)
    assert scam_classifier.__version__ == "0.1.0"
