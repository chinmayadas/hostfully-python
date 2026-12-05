"""
Models shared by every API version: the base class of all generated models
and the list/pagination wrappers returned by list endpoints.
"""
from typing import Any, Generic, Iterator, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field, RootModel

T = TypeVar("T")


class HostfullyBaseModel(BaseModel):
    """
    Base class of every Hostfully API model.

    * Fields use snake_case in Python and their API (camelCase) names as aliases.
      Both names are accepted when building a model.
    * Unknown fields returned by the API are kept (``model.model_extra``), so a
      newer API response never fails to parse and no data is lost.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        extra="allow",
        protected_namespaces=(),
    )

    def to_api(self) -> dict:
        """Serializes the model the way the API expects it (camelCase, JSON types, only set fields)."""
        return self.model_dump(mode="json", by_alias=True, exclude_unset=True)


class ModelList(RootModel[List[T]], Generic[T]):
    """A list of models that also supports ``model_dump()`` on the whole list."""

    def __iter__(self) -> Iterator[T]:  # type: ignore[override]
        return iter(self.root)

    def __getitem__(self, item):
        return self.root[item]

    def __len__(self) -> int:
        return len(self.root)

    def __bool__(self) -> bool:
        return bool(self.root)

    def model_dump(self, **kwargs) -> List[Any]:  # type: ignore[override]
        return [item.model_dump(**kwargs) if isinstance(item, BaseModel) else item for item in self.root]


class PaginationMetadata(HostfullyBaseModel):
    """Cursor pagination state of a list response."""

    has_next_page: bool = False
    end_cursor: Optional[str] = None
    limit: Optional[int] = None


class ResponseMetadata(HostfullyBaseModel):
    """The ``_metadata`` block of a list response."""

    count: Optional[int] = None
    total_count: Optional[int] = Field(None, alias="totalCount")


class APIListResponse(HostfullyBaseModel, Generic[T]):
    """
    One page of a list endpoint.

    ``data`` holds the items. For paginated endpoints, pass
    ``pagination.end_cursor`` as ``cursor`` to fetch the next page while
    ``pagination.has_next_page`` is true, or use the ``list_all`` method.
    """

    data: ModelList[T]
    pagination: PaginationMetadata = Field(default_factory=PaginationMetadata)
    metadata: Optional[ResponseMetadata] = None

    def __len__(self) -> int:
        return len(self.data)
