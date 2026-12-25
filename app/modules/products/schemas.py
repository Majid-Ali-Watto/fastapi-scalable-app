from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., ge=0)
    owner_ids: list[int] = Field(..., min_length=1)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    price: float | None = Field(default=None, ge=0)
    owner_ids: list[int] | None = Field(default=None, min_length=1)


class ProductInDB(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_ids: list[int]  # may be empty: deleting a user removes them as an owner
