"""Backend discovery, registration, and lazy loading.

An *implemented* backend is a subpackage of :mod:`ocracy.backends` that ships
two things:

- ``config.py`` defining a ``BACKEND_CONFIG`` dict (id, pip_install, capabilities,
  ``param_map``, ...), and
- ``adapter.py`` defining an ``Adapter`` class whose ``read(image, **kwargs)``
  returns an :class:`ocracy.base.OcrResult`.

This registry scans for those at first use, loads each adapter *lazily* (so
importing ocracy never imports heavy engine SDKs), and raises a friendly
``pip install`` error if a backend's dependency is missing. Third parties can
register their own backends at runtime via :func:`register_backend`.

The design mirrors the sibling ``denote`` facade, adapted for OCR: the primary
capability is ``"read"`` (image -> text+layout), with optional extra capabilities
(``"tables"``, ``"math"``, ...) declared per backend.
"""

from __future__ import annotations

import importlib
import pkgutil
import warnings
from typing import Any, Dict, List, Optional

# Module-level registry: backend_id -> {config, adapter (lazy), module_path}
_registry: Dict[str, Dict[str, Any]] = {}
_discovered = False

#: The capability every general OCR backend provides.
PRIMARY_CAPABILITY = "read"


def _discover_backends() -> None:
    """Scan ``ocracy.backends.*`` for ``BACKEND_CONFIG`` dicts (runs once)."""
    global _discovered
    if _discovered:
        return
    _discovered = True

    try:
        import ocracy.backends as backends_pkg
    except ImportError:  # pragma: no cover
        return

    for _importer, modname, ispkg in pkgutil.iter_modules(
        backends_pkg.__path__, prefix="ocracy.backends."
    ):
        if not ispkg:
            continue
        leaf = modname.rsplit(".", 1)[-1]
        if leaf.startswith("_"):  # _template and friends are not real backends
            continue
        try:
            config_mod = importlib.import_module(f"{modname}.config")
            config = getattr(config_mod, "BACKEND_CONFIG", None)
            if config is None:
                continue
            backend_id = config.get("id") or config["name"]
            _registry[backend_id] = {
                "config": config,
                "adapter": None,  # lazy
                "module_path": modname,
            }
        except Exception as e:  # pragma: no cover - defensive
            warnings.warn(
                f"Failed to load backend config from {modname}: {e}", stacklevel=2
            )


def _load_adapter(backend_id: str):
    """Lazily import + instantiate a backend's ``Adapter`` (friendly ImportError)."""
    entry = _registry.get(backend_id)
    if entry is None:
        raise KeyError(f"Unknown backend: {backend_id!r}")
    if entry["adapter"] is not None:
        return entry["adapter"]

    module_path = entry["module_path"]
    config = entry["config"]
    try:
        adapter_mod = importlib.import_module(f"{module_path}.adapter")
        adapter_cls = getattr(adapter_mod, "Adapter")
        entry["adapter"] = adapter_cls(config)
    except ImportError as e:
        raise _missing_dependency(backend_id, e) from e
    return entry["adapter"]


def _missing_dependency(backend_id: str, error: ImportError) -> ImportError:
    """The error that says how to install what ``backend_id`` needs."""
    pip_install = _registry[backend_id]["config"].get("pip_install", backend_id)
    return ImportError(
        f"Backend {backend_id!r} requires: pip install {pip_install}\n"
        f"Full install guidance (the ocracy extra, system deps, GPU, weights): "
        f"ocracy.requirements({backend_id!r}).instructions()  "
        f"or: ocracy install {backend_id}\n"
        f"To use another backend, name it: backend=...\n"
        f"Original error: {error}"
    )


def _is_available(backend_id: str) -> bool:
    """Cheap probe: can this backend's primary dependency be imported, and is what it
    needs besides (the config's ``ready_check``, e.g. for a system binary) there?

    Uses the config without instantiating the adapter, so it is safe to call for every
    backend during default selection.
    """
    _discover_backends()
    entry = _registry.get(backend_id)
    if entry is None:
        return False
    return _is_importable(entry["config"]) and _passes_ready_check(entry["config"])


def _is_importable(config: dict) -> bool:
    import_name = config.get("import_name")
    if not import_name:
        # No declared import probe: assume available and let usage surface errors.
        return True
    # ``import_alternatives``: other packages that also provide the engine (an older install).
    for name in (import_name, *config.get("import_alternatives", ())):
        try:
            importlib.import_module(name)
            return True
        except Exception:
            continue
    return False


def _passes_ready_check(config: dict) -> bool:
    ready_check = config.get("ready_check")
    if ready_check is None:
        return True
    try:
        return bool(ready_check())
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def register_backend(backend_id: str, config: dict, adapter: Any = None) -> None:
    """Register a backend at runtime (for third-party plugins).

    Args:
        backend_id: Unique identifier.
        config: ``BACKEND_CONFIG``-shaped dict (needs at least ``name``).
        adapter: Optional pre-instantiated adapter; else loaded lazily from
            ``config['module_path']`` when first used.
    """
    _discover_backends()
    _registry[backend_id] = {
        "config": config,
        "adapter": adapter,
        "module_path": config.get("module_path", ""),
    }


def list_backends(capability: Optional[str] = None) -> List[str]:
    """Sorted ids of implemented backends, optionally filtered by capability.

    A backend matches ``capability`` if it appears in the backend's
    ``capabilities`` list (the primary ``"read"`` is implied for all).
    """
    _discover_backends()
    if capability is None:
        return sorted(_registry)
    return sorted(
        bid
        for bid, entry in _registry.items()
        if capability == PRIMARY_CAPABILITY
        or capability in entry["config"].get("capabilities", [])
    )


def get_config(backend_id: str) -> dict:
    """A backend's ``BACKEND_CONFIG`` without loading its adapter."""
    _discover_backends()
    if backend_id not in _registry:
        raise KeyError(
            f"Unknown backend: {backend_id!r}. Available: {sorted(_registry)}"
        )
    return _registry[backend_id]["config"]


def get_backend(backend_id: str) -> dict:
    """Config + lazily-loaded adapter for a backend (raises on missing deps)."""
    _discover_backends()
    if backend_id not in _registry:
        raise KeyError(
            f"Unknown backend: {backend_id!r}. Available: {sorted(_registry)}"
        )
    return {
        "config": _registry[backend_id]["config"],
        "adapter": _load_adapter(backend_id),
    }


def get_default_backend(
    capability: str = PRIMARY_CAPABILITY, *, require_available: bool = True
) -> str:
    """Pick a sensible default backend id for a capability.

    Only **local** engines (``is_local`` and not ``is_remote`` in their config) are
    considered; a remote service is used when it is named (``backend=...``).

    Strategy (OCR-tuned): prefer a backend explicitly flagged ``default_for`` the
    capability *and* available (or installed but lacking something else, such as a
    binary: its error says what); then any available backend
    for the capability; then — if ``require_available`` is False or nothing is
    installed — the first registered local candidate (using it will raise a helpful
    install error).
    """
    _discover_backends()
    candidates = [bid for bid in list_backends(capability) if _is_local(bid)]
    if not candidates:
        remote = ", ".join(list_backends(capability))
        if not remote:
            raise ValueError(f"No backend has the capability {capability!r}.")
        raise ValueError(
            f"No local backend is implemented for capability {capability!r}: "
            f"name a backend (backend=...). Remote ones that have it: {remote}."
        )

    flagged = [
        bid
        for bid in candidates
        if capability in _registry[bid]["config"].get("default_for", [])
    ]

    if require_available:
        for bid in flagged:
            if _is_available(bid):
                return bid
        for bid in flagged:
            config = _registry[bid]["config"]
            if _is_importable(config) and not _passes_ready_check(config):
                # Installed, but something else is missing: its own error says what,
                # which is more use than a silent switch to another engine.
                return bid
        for bid in candidates:
            if _is_available(bid):
                return bid
    # Fall back to a declared default, else the first candidate.
    return flagged[0] if flagged else candidates[0]


def _is_local(backend_id: str) -> bool:
    """Whether a backend runs on this machine; one that does not say so counts as not."""
    config = _registry[backend_id]["config"]
    return bool(config.get("is_local")) and not config.get("is_remote")


def clear_registry() -> None:
    """Clear all registered backends (useful for tests)."""
    global _discovered
    _registry.clear()
    _discovered = False
