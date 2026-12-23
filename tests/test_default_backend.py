"""The default backend is a local engine; a remote service is used when named."""

import sys
from types import SimpleNamespace

import pytest

import ocracy
from ocracy import registry


def _available(monkeypatch, *backend_ids):
    monkeypatch.setattr(registry, "_is_available", lambda bid: bid in backend_ids)


REMOTE = [b for b in registry.list_backends() if registry.get_config(b)["is_remote"]]


def test_a_local_engine_is_chosen_whatever_else_is_installed(monkeypatch):
    _available(monkeypatch, "rapidocr", *REMOTE)
    assert registry.get_default_backend() == "rapidocr"


@pytest.mark.parametrize("remote", REMOTE)
def test_without_a_local_engine_the_default_is_the_one_to_install(monkeypatch, remote):
    _available(monkeypatch, remote)
    monkeypatch.setattr(registry, "_is_importable", lambda config: False)
    assert registry.get_default_backend() == "tesseract"


class _Far:
    """A remote adapter that notes what it is asked to read."""

    def __init__(self):
        self.asked = []

    def read(self, image, **kwargs):
        self.asked.append(image)
        return SimpleNamespace(text="far")


@pytest.fixture
def far(monkeypatch):
    """The only backend that can run here is a remote one."""
    adapter = _Far()
    config = {"id": "far", "is_remote": True, "param_map": {}}
    monkeypatch.setitem(registry._registry, "far", {"config": config, "adapter": adapter})
    monkeypatch.setattr(ocracy.services, "_handles", {})
    monkeypatch.setattr(registry, "_is_importable", lambda c: c is config)
    monkeypatch.setitem(sys.modules, "pytesseract", None)  # importing it fails
    return adapter


@pytest.mark.parametrize("backend", [None, ""])
@pytest.mark.parametrize("read", [ocracy.ocr, ocracy.read_text])
def test_reading_without_a_name_says_how_to_install_a_local_engine(far, read, backend):
    with pytest.raises(ImportError, match=r"(?s)pip install .*tesseract.*name it: backend="):
        read(b"an image", backend=backend)
    assert far.asked == []


def test_a_remote_backend_that_is_named_is_used(far):
    assert ocracy.read_text(b"an image", backend="far") == "far"
    assert far.asked == [b"an image"]


@pytest.mark.parametrize("says", [{}, {"is_local": True, "is_remote": True}])
def test_a_capability_with_no_local_engine_asks_for_a_name(monkeypatch, says):
    config = {"id": "far", "capabilities": ["fly"], **says}
    monkeypatch.setitem(registry._registry, "far", {"config": config, "adapter": None})
    with pytest.raises(ValueError, match="name a backend.*: far"):
        registry.get_default_backend("fly", require_available=False)


def test_a_capability_that_nothing_has_is_said_so():
    with pytest.raises(ValueError, match="No backend has the capability 'tabels'"):
        registry.get_default_backend("tabels")


def test_an_installed_engine_keeps_its_own_import_error(monkeypatch):
    error = ImportError("inner")

    def read(image, **kwargs):
        raise error

    entry = {"config": {"import_name": "json"}, "adapter": SimpleNamespace(read=read)}
    monkeypatch.setitem(registry._registry, "near", entry)
    monkeypatch.setattr(ocracy.services, "_handles", {})
    with pytest.raises(ImportError) as raised:
        ocracy.services["near"].read(b"an image")
    assert raised.value is error


def _backends_scored(corpus, **kwargs):
    asked = []

    def read(image, *, backend, **kw):
        asked.append(backend)
        return SimpleNamespace(text="a")

    ocracy.benchmark(corpus, read=read, **kwargs)
    return asked


def test_a_benchmark_scores_the_installed_local_backends(monkeypatch):
    _available(monkeypatch, "rapidocr", "tesseract", *REMOTE)
    assert _backends_scored({"a.png": "a"}) == ["rapidocr", "tesseract"]


@pytest.mark.parametrize("remote", REMOTE)
def test_a_benchmark_scores_a_remote_backend_that_is_named(monkeypatch, remote):
    _available(monkeypatch, "rapidocr", remote)
    assert _backends_scored({"a.png": "a"}, backends=[remote]) == [remote]


def test_a_benchmark_without_a_local_backend_says_so(monkeypatch, far):
    with pytest.raises(ValueError, match="no local one is installed"):
        ocracy.benchmark({"a.png": "a"})
    assert far.asked == []
    (row,) = ocracy.benchmark({"a.png": "a"}, "far")
    assert row["backend"] == "far"
