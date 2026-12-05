"""
This module defines the base Pydantic model from which all other models in the
SDK will inherit. It includes shared configuration.
"""
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

class HostfullyBaseModel(BaseModel):
    """
    The base model for all Hostfully API data objects.

    Configures Pydantic to:
    - Convert snake_case field names to lowerCamelCase for JSON serialization.
    - Allow population of model fields by their alias name.
    - Ignore extra fields from the API response to prevent errors.
    - Allow arbitrary types to resolve schema generation issues on import.
    """
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        extra="ignore",
        arbitrary_types_allowed=True  # Add this line
    )