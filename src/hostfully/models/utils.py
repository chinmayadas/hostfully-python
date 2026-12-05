# In src/hostfully/models/utils.py

from typing import Optional, Type, TypeVar
from pydantic import BaseModel, create_model

T = TypeVar("T", bound=BaseModel)

def make_partial(model: Type[T]) -> Type[T]:
    """Dynamically creates a new Pydantic model where all fields are optional."""
    optional_fields = {
        name: (Optional[field.annotation], None)
        for name, field in model.model_fields.items()
    }
    return create_model(
        f"Partial{model.__name__}",
        **optional_fields,
        __base__=model,
    )