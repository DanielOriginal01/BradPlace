from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import Espace, CategorieEspace, Favoris
from app.schemas.schemas import (
    Espace as EspaceSchema,
    EspaceCreate,
    EspaceUpdate,
    FavorisCreate,
    Favoris as FavorisSchema
)
from app.utils.dependencies import get_current_active_user

router = APIRouter(prefix="/espaces", tags=["Espaces"])

@router.get("/", response_model=List[EspaceSchema])
def get_espaces(
    skip: int = 0,
    limit: int = 100,
    categorie_id: Optional[int] = Query(None),
    disponible_only: bool = Query(True),
    db: Session = Depends(get_db)
):
    query = db.query(Espace)
    if categorie_id:
        query = query.filter(Espace.id_categorie == categorie_id)
    if disponible_only:
        query = query.filter(Espace.disponibilite == True)
    
    return query.offset(skip).limit(limit).all()

@router.get("/{espace_id}", response_model=EspaceSchema)
def get_espace(espace_id: int, db: Session = Depends(get_db)):
    espace = db.query(Espace).filter(Espace.id == espace_id).first()
    if not espace:
        raise HTTPException(status_code=404, detail="Espace non trouvé")
    return espace

@router.post("/", response_model=EspaceSchema)
def create_espace(
    espace: EspaceCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # Vérifier que la catégorie existe
    if espace.id_categorie is not None:
        categorie = db.query(CategorieEspace).filter(CategorieEspace.id == espace.id_categorie).first()
        if not categorie:
            raise HTTPException(status_code=404, detail="Catégorie non trouvée")
    
    db_espace = Espace(**espace.dict())
    db.add(db_espace)
    db.commit()
    db.refresh(db_espace)
    return db_espace

@router.put("/{espace_id}", response_model=EspaceSchema)
def update_espace(
    espace_id: int,
    espace_update: EspaceUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    db_espace = db.query(Espace).filter(Espace.id == espace_id).first()
    if not db_espace:
        raise HTTPException(status_code=404, detail="Espace non trouvé")
    
    update_data = espace_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_espace, field, value)
    
    db.commit()
    db.refresh(db_espace)
    return db_espace

@router.delete("/{espace_id}")
def delete_espace(
    espace_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    db_espace = db.query(Espace).filter(Espace.id == espace_id).first()
    if not db_espace:
        raise HTTPException(status_code=404, detail="Espace non trouvé")
    
    db.delete(db_espace)
    db.commit()
    return {"message": "Espace supprimé avec succès"}

# Routes pour les favoris
@router.post("/favoris", response_model=FavorisSchema)
def add_to_favoris(
    favoris: FavorisCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # Vérifier si déjà en favoris
    existing_favoris = db.query(Favoris).filter(
        Favoris.user_id == current_user.id,
        Favoris.espace_id == favoris.espace_id
    ).first()
    
    if existing_favoris:
        raise HTTPException(status_code=400, detail="Espace déjà en favoris")
    
    db_favoris = Favoris(user_id=current_user.id, espace_id=favoris.espace_id)
    db.add(db_favoris)
    db.commit()
    db.refresh(db_favoris)
    return db_favoris

@router.get("/favoris/", response_model=List[EspaceSchema])
def get_favoris(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    favoris = db.query(Favoris).filter(Favoris.user_id == current_user.id).all()
    espace_ids = [f.espace_id for f in favoris]
    espaces = db.query(Espace).filter(Espace.id.in_(espace_ids)).all()
    return espaces

@router.delete("/favoris/{espace_id}")
def remove_from_favoris(
    espace_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    favoris = db.query(Favoris).filter(
        Favoris.user_id == current_user.id,
        Favoris.espace_id == espace_id
    ).first()
    
    if not favoris:
        raise HTTPException(status_code=404, detail="Favoris non trouvé")
    
    db.delete(favoris)
    db.commit()
    return {"message": "Supprimé des favoris"}