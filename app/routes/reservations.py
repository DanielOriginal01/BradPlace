from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.database import get_db
from app.models.models import Reservation, Espace
from app.schemas.schemas import (
    Reservation as ReservationSchema,
    ReservationCreate,
    StatusReservation
)
from app.utils.dependencies import get_current_active_user

router = APIRouter(prefix="/reservations", tags=["Reservations"])

@router.post("/", response_model=ReservationSchema)
def create_reservation(
    reservation: ReservationCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # Vérifier que l'espace existe et est disponible
    espace = db.query(Espace).filter(Espace.id == reservation.espace_id).first()
    if not espace:
        raise HTTPException(status_code=404, detail="Espace non trouvé")
    if not espace.disponibilite:
        raise HTTPException(status_code=400, detail="Espace non disponible")
    
    # Vérifier qu'il n'y a pas de conflit de réservation
    conflicting_reservation = db.query(Reservation).filter(
        Reservation.espace_id == reservation.espace_id,
        Reservation.status.in_([StatusReservation.CONFIRMEE, StatusReservation.EN_ATTENTE]),
        Reservation.date_debut < reservation.date_fin,
        Reservation.date_fin > reservation.date_debut
    ).first()
    
    if conflicting_reservation:
        raise HTTPException(status_code=400, detail="Créneaux déjà réservé")
    
    # Calculer le prix total
    duration_hours = (reservation.date_fin - reservation.date_debut).total_seconds() / 3600
    prix_total = duration_hours * espace.prix_heure
    
    db_reservation = Reservation(
        user_id=current_user.id,
        espace_id=reservation.espace_id,
        date_debut=reservation.date_debut,
        date_fin=reservation.date_fin,
        message_client=reservation.message_client,
        prix_total=prix_total
    )
    db.add(db_reservation)
    db.commit()
    db.refresh(db_reservation)
    return db_reservation

@router.get("/", response_model=List[ReservationSchema])
def get_my_reservations(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return db.query(Reservation).filter(Reservation.user_id == current_user.id).all()

@router.get("/{reservation_id}", response_model=ReservationSchema)
def get_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id,
        Reservation.user_id == current_user.id
    ).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Réservation non trouvée")
    return reservation

@router.patch("/{reservation_id}/cancel")
def cancel_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id,
        Reservation.user_id == current_user.id
    ).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Réservation non trouvée")
    
    if reservation.status == StatusReservation.ANNULEE:
        raise HTTPException(status_code=400, detail="Réservation déjà annulée")
    
    reservation.status = StatusReservation.ANNULEE
    db.commit()
    return {"message": "Réservation annulée avec succès"}