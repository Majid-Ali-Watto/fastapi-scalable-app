from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.products.repositories import ProductRepository
from app.modules.products.schemas import ProductCreate, ProductInDB, ProductUpdate
from app.modules.products.services import ProductService
from app.modules.users.schemas import UserResponse

router = APIRouter(prefix="/products", tags=["Products"])


async def get_product_service(db: AsyncSession = Depends(get_db)) -> ProductService:
    repo = ProductRepository(db)
    return ProductService(repo)


@router.get("/", response_model=list[ProductInDB], status_code=status.HTTP_200_OK)
async def list_products(
    owner_id: int | None = Query(default=None),
    service: ProductService = Depends(get_product_service),
):
    return await service.list_products(owner_id=owner_id)


@router.post("/", response_model=ProductInDB, status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate,
    service: ProductService = Depends(get_product_service),
):
    return await service.create_product(payload)


@router.get("/{product_id}", response_model=ProductInDB, status_code=status.HTTP_200_OK)
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    return await service.get_product(product_id)


@router.get(
    "/{product_id}/owners",
    response_model=list[UserResponse],
    status_code=status.HTTP_200_OK,
)
async def get_product_owners(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    return await service.get_product_owners(product_id)


@router.put("/{product_id}", response_model=ProductInDB, status_code=status.HTTP_200_OK)
async def update_product(
    product_id: int,
    payload: ProductUpdate,
    service: ProductService = Depends(get_product_service),
):
    return await service.update_product(product_id, payload)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    await service.delete_product(product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
