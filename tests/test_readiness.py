"""Ready means that the engine can run, not only that its package imports."""

import importlib
import sys
from types import SimpleNamespace

import pytest

import ocracy
from ocracy import registry


@pytest.fixture
def fake_pytesseract(monkeypatch):
    """An importable pytesseract; returns the module that holds its settings."""
    settings = SimpleNamespace(tesseract_cmd="no-such-tesseract-binary")
    module = SimpleNamespace(pytesseract=settings)
    monkeypatch.setitem(sys.modules, "pytesseract", module)
    return settings


def test_tesseract_needs_its_binary(fake_pytesseract):
    assert not ocracy.check("tesseract") and not ocracy.is_set_up("tesseract")
    assert "tesseract" not in ocracy.available_backends()
    assert "tesseract" in ocracy.doctor()["missing"]
    assert "System dependency" in ocracy.requirements("tesseract").instructions()


def test_the_binary_pytesseract_is_told_to_use_counts(fake_pytesseract):
    fake_pytesseract.tesseract_cmd = sys.executable  # any executable, by full path
    assert ocracy.check("tesseract") and ocracy.is_set_up("tesseract")


def test_without_its_binary_the_default_does_not_move_to_a_remote(
    monkeypatch, fake_pytesseract
):
    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "boto3", SimpleNamespace())
    assert registry.get_default_backend("read") == "tesseract"


def test_a_ready_check_that_raises_means_not_ready(monkeypatch):
    def fails():
        raise OSError("no")

    monkeypatch.setitem(registry._registry, "x", {"config": {"ready_check": fails}})
    assert not registry._is_available("x")


@pytest.mark.parametrize(
    "backend_id, key, other",
    [
        ("mathpix", "MATHPIX_APP_KEY", "MATHPIX_APP_ID"),
        (
            "azure-document-intelligence",
            "AZURE_DOCUMENT_INTELLIGENCE_KEY",
            "AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT",
        ),
        ("aws-textract", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"),
    ],
)
def test_a_remote_needs_what_goes_with_its_key(monkeypatch, backend_id, key, other):
    install = importlib.import_module("ocracy.install")  # ocracy.install is the function
    monkeypatch.setattr(install, "check", lambda _: True)
    monkeypatch.setenv(key, "k")
    monkeypatch.delenv(other, raising=False)
    assert not ocracy.is_set_up(backend_id)
    monkeypatch.setenv(other, "o")
    assert ocracy.is_set_up(backend_id)
