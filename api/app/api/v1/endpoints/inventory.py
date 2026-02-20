from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid
import shutil
import os

from api.app.core.database import get_db
from api.app.core.permissions import get_current_user
from api.app.models.user import User
from api.app.services.inventory_service import InventoryService
from api.app.schemas.inventory import (
    ItemCreate, ItemResponse, CategoryCreate, CategoryResponse,
    StockMoveCreate, StockMoveResponse, StockReportItem
)
from api.app.schemas.response import StandardResponse

router = APIRouter()

# --- CATEGORIES (Restored) ---
@router.post("/categories", response_model=StandardResponse[CategoryResponse])
async def create_category(
    data: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = InventoryService(db)
    cat = await service.create_category(data, user_id=current_user.id)
    return StandardResponse(success=True, message="Category created", data=cat)

@router.get("/categories", response_model=StandardResponse[List[CategoryResponse]])
async def list_categories(db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    cats = await service.get_categories()
    return StandardResponse(success=True, message="Categories fetched", data=cats)

@router.get("/categories/{id}", response_model=StandardResponse[CategoryResponse])
async def get_category(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    cat = await service.get_category(id)
    return StandardResponse(success=True, message="Category details", data=cat)

@router.put("/categories/{id}", response_model=StandardResponse[CategoryResponse])
async def update_category(id: uuid.UUID, data: CategoryCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = InventoryService(db)
    cat = await service.update_category(id, data.name, data.description, user.id)
    return StandardResponse(success=True, message="Category updated", data=cat)

@router.delete("/categories/{id}", response_model=StandardResponse[None])
async def delete_category(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = InventoryService(db)
    await service.delete_category(id, user.id)
    return StandardResponse(success=True, message="Category deleted", data=None)

# --- ITEMS ---
@router.post("/items", response_model=StandardResponse[ItemResponse])
async def create_item(
    data: ItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = InventoryService(db)
    # Quick fix: get company ID (replace with real context in production)
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    company_id = result.scalar_one()

    item = await service.create_item(data, company_id, current_user.id)
    return StandardResponse(success=True, message="Item created", data=item)

@router.get("/items", response_model=StandardResponse[List[ItemResponse]])
async def list_items(
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    try:
        company_id = result.scalar_one()
    except:
        return StandardResponse(success=True, message="No company found", data=[])
    
    items = await service.get_items(company_id, search)
    return StandardResponse(success=True, message="Items fetched", data=items)

@router.get("/items/{id}", response_model=StandardResponse[ItemResponse])
async def get_item(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    item = await service.get_item(id)
    return StandardResponse(success=True, message="Item details", data=item)

@router.put("/items/{id}", response_model=StandardResponse[ItemResponse])
async def update_item(id: uuid.UUID, data: ItemCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = InventoryService(db)
    item = await service.update_item(id, data, user.id)
    return StandardResponse(success=True, message="Item updated", data=item)

@router.delete("/items/{id}", response_model=StandardResponse[None])
async def delete_item(id: uuid.UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = InventoryService(db)
    await service.delete_item(id, user.id)
    return StandardResponse(success=True, message="Item deleted", data=None)

@router.post("/items/{id}/image", response_model=StandardResponse[ItemResponse])
async def upload_item_image(
    id: uuid.UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    service = InventoryService(db)
    item = await service.get_item(id)
    
    # 1. Validation
    if not file.content_type.startswith("image/"):
        raise HTTPException(400, "File must be an image")
    
    # 2. Save File
    # Create filename: {ITEM_UUID}.{ext} (e.g., 1234-5678.png)
    file_ext = file.filename.split(".")[-1]
    filename = f"{id}.{file_ext}"
    file_location = f"api/uploads/{filename}"
    
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # 3. Update DB
    # We store the URL path relative to the static mount
    web_path = f"/static/{filename}"
    
    # We manually update here for simplicity, or add update_image to service
    item.image_path = web_path
    db.add(item)
    await db.commit()
    await db.refresh(item)
    
    return StandardResponse(success=True, message="Image uploaded", data=item)

# --- MOVES ---
@router.post("/moves", response_model=StandardResponse[StockMoveResponse])
async def create_stock_move(
    data: StockMoveCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = InventoryService(db)
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    company_id = result.scalar_one()
    
    move = await service.create_stock_move(data, company_id, current_user.id)
    return StandardResponse(success=True, message="Stock move posted", data=move)

@router.get("/moves", response_model=StandardResponse[List[StockMoveResponse]])
async def list_moves(
    skip: int = 0, 
    limit: int = 50, 
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    try:
        company_id = result.scalar_one()
    except:
        return StandardResponse(success=True, message="No company found", data=[])
    
    moves = await service.get_stock_moves(company_id, skip, limit)
    return StandardResponse(success=True, message="Moves fetched", data=moves)

@router.get("/moves/{id}", response_model=StandardResponse[StockMoveResponse])
async def get_stock_move(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    move = await service.get_stock_move(id)
    return StandardResponse(success=True, message="Stock move details", data=move)

# --- REPORTS ---
@router.get("/reports/stock", response_model=StandardResponse[List[StockReportItem]])
async def get_stock_report(db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    from api.app.models.company import Company
    from sqlalchemy import select
    result = await db.execute(select(Company.id).limit(1))
    try:
        company_id = result.scalar_one()
    except:
        return StandardResponse(success=True, message="No company found", data=[])
    
    report = await service.get_stock_report(company_id)
    return StandardResponse(success=True, message="Stock report generated", data=report)