from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import app.cruds.company_master as cruds
import app.schemas.company_master as schemas
from ..database import get_db
from ..routers.auth import get_current_user
from app.models.user import User

router = APIRouter(tags=["companies"])


@router.get("/", response_model=list[schemas.CompanyMasterRead])
def list_companies(
    skip: int = 0,
    limit: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return cruds.get_companies(db, skip, limit)


@router.post(
    "/",
    response_model=schemas.CompanyMasterRead,
    status_code=status.HTTP_201_CREATED,
)
def create_company(
    c: schemas.CompanyMasterCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return cruds.create_company(db, c)


@router.get("/{cid}", response_model=schemas.CompanyMasterRead)
def read_company(
    cid: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = cruds.get_company(db, cid)
    if not obj:
        raise HTTPException(404, "Company not found")
    return obj


@router.put("/{cid}", response_model=schemas.CompanyMasterRead)
def replace_company(
    cid: int,
    c: schemas.CompanyMasterCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = cruds.get_company(db, cid)
    if not obj:
        raise HTTPException(404, "Company not found")

    # Instead of updating fields manually here, delegate to CRUD
    updated = cruds.update_company(db, cid, c)
    if not updated:
        raise HTTPException(404, "Company not found")
    return updated


@router.patch("/{cid}", response_model=schemas.CompanyMasterRead)
def update_company(
    cid: int,
    c: schemas.CompanyMasterUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = cruds.update_company(db, cid, c)
    if not obj:
        raise HTTPException(404, "Company not found")
    return obj


@router.delete("/{cid}", response_model=schemas.CompanyMasterRead)
def delete_company(
    cid: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = cruds.delete_company(db, cid)
    if not obj:
        raise HTTPException(404, "Company not found")
    return obj
