"""
Unit tests for the compatibility and override loader module.
"""
from unittest.mock import patch, MagicMock
import pytest

from hostfully._compat import find_resource_override, find_model_override

# --- Mock Classes for Testing ---

class DefaultResource:
    """Represents a default resource implementation."""
    pass

class V3_0_ResourceOverride(DefaultResource):
    """Represents an overridden resource for v3.0."""
    pass

class DefaultModel:
    """Represents a default model implementation."""
    pass

class V3_1_ModelOverride(DefaultModel):
    """Represents an overridden model for v3.1."""
    pass


@patch('importlib.import_module')
def test_find_resource_override_loads_specific_version(mock_import_module):
    """
    Tests that the loader correctly imports and returns the resource class
    from an override module when it exists.
    """
    # Configure the mock to simulate the existence of the v3.0 override module
    mock_v3_0_module = MagicMock()
    mock_v3_0_module.LeadsResource = V3_0_ResourceOverride
    
    # The import of the override path should succeed.
    mock_import_module.side_effect = lambda path: {
        "hostfully.overrides.v3_0.endpoints.leads": mock_v3_0_module
    }.get(path)

    # Attempt to load the 'leads' resource for v3.0
    LoadedResource = find_resource_override(name="leads", version="v3.0")

    # Assert that the overridden class was returned
    assert LoadedResource is V3_0_ResourceOverride
    mock_import_module.assert_called_once_with("hostfully.overrides.v3_0.endpoints.leads")

@patch('importlib.import_module')
def test_find_model_override_falls_back_to_default(mock_import_module):
    """
    Tests that the loader gracefully falls back to the default model class
    when no version-specific override exists.
    """
    # Configure the mock to simulate the default model's existence
    mock_default_module = MagicMock()
    mock_default_module.Property = DefaultModel

    # The import of the override path will fail with ModuleNotFoundError,
    # triggering the fallback to the default path, which will succeed.
    def import_side_effect(path):
        if path == "hostfully.overrides.v3_2.models.property":
            raise ModuleNotFoundError(f"No module named '{path}'", name=path)
        if path == "hostfully.models.property":
            return mock_default_module
        raise ImportError("Should not be called")

    mock_import_module.side_effect = import_side_effect

    # Attempt to load the 'property' model for v3.2 (which has no override)
    LoadedModel = find_model_override(name="property", version="v3.2")

    # Assert that the default class was returned
    assert LoadedModel is DefaultModel
    assert mock_import_module.call_count == 2
    mock_import_module.assert_any_call("hostfully.overrides.v3_2.models.property")
    mock_import_module.assert_any_call("hostfully.models.property")

@patch('importlib.import_module')
def test_find_override_raises_error_if_nothing_found(mock_import_module):
    """
    Tests that a comprehensive ImportError is raised if neither the override
    nor the default module/class can be found.
    """
    # Configure the mock to fail on all import attempts with ModuleNotFoundError
    def import_side_effect(path):
        raise ModuleNotFoundError(f"No module named '{path}'", name=path)

    mock_import_module.side_effect = import_side_effect

    with pytest.raises(ImportError) as exc_info:
        find_resource_override(name="nonexistent", version="v3.2")

    # Assert that the final error message is the detailed, custom one from our function
    assert "Could not find class 'NonexistentResource'" in str(exc_info.value)
    assert "hostfully.overrides.v3_2.endpoints.nonexistent" in str(exc_info.value)
    assert "hostfully.endpoints.nonexistent" in str(exc_info.value)


def test_blank_override_marks_resource_unavailable():
    """
    An override module that exists but omits the class means the resource is
    not part of that API version (e.g. `dbs` was added in v3.2).
    """
    assert find_resource_override(name="dbs", version="v3.0") is None
    assert find_resource_override(name="dbs", version="v3.1") is None
    assert find_resource_override(name="dbs", version="v3.2") is not None


def test_error_inside_existing_override_is_not_swallowed():
    """A broken import inside an override module must propagate."""
    def import_side_effect(path):
        raise ModuleNotFoundError("No module named 'some_missing_dep'", name="some_missing_dep")

    with patch("importlib.import_module", side_effect=import_side_effect):
        with pytest.raises(ModuleNotFoundError):
            find_resource_override(name="leads", version="v3.0")


def test_resolve_model_for_version_uses_override():
    """Canonical models are swapped for their version override when one exists."""
    from hostfully._compat import resolve_model_for_version
    from hostfully.models.message import Message
    from hostfully.models.property import Property
    from hostfully.overrides.v3_1.models.message import Message as MessageV31

    assert resolve_model_for_version(Message, "v3.1") is MessageV31
    assert resolve_model_for_version(Message, "v3.2") is Message
    assert resolve_model_for_version(Property, "v3.0") is Property
