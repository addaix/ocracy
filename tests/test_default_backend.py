"""The default backend is a local engine; a remote service is used when named."""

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


def test_a_named_remote_backend_is_used(monkeypatch):
    class Adapter:
        def read(self, image, **kwargs):
            return "remote"

    config = {"id": "far", "is_remote": True, "capabilities": ["read"], "param_map": {}}
    monkeypatch.setitem(registry._registry, "far", {"config": config, "adapter": Adapter()})
    assert ocracy.services["far"].adapter.read(b"") == "remote"
    assert registry.get_default_backend(require_available=False) == "tesseract"


@pytest.mark.parametrize("says", [{}, {"is_local": True, "is_remote": True}])
def test_a_capability_with_no_local_engine_asks_for_a_name(monkeypatch, says):
    config = {"id": "far", "capabilities": ["fly"], **says}
    monkeypatch.setitem(registry._registry, "far", {"config": config, "adapter": None})
    with pytest.raises(ValueError, match="name a backend"):
        registry.get_default_backend("fly", require_available=False)
