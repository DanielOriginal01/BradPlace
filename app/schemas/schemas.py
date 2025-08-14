from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from enum import Enum

class StatusReservation(str, Enum):
    EN_ATTENTE = "en_attente"
    CONFIRMEE = "confirmee"
    ANNULEE = "annulee" 
    TERMINEE = "terminee"

# Schémas de base
class TypeUserBase(BaseModel):
    libelle: str
    description: Optional[str] = None

class TypeUserCreate(TypeUserBase):
    pass

class TypeUser(TypeUserBase):
    id: int
    
    class Config:
        from_attributes = True

# Schémas User
class UserBase(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str
    id_type_user: Optional[int] = None

class UserLogin(BaseModel):
    username: str
    password: str

class User(UserBase):
    id: int
    id_type_user: Optional[int] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Token schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None


# Schémas Categorie
class CategorieEspaceBase(BaseModel):
    libelle_categorie: str

class CategorieEspaceCreate(CategorieEspaceBase):
    pass

class CategorieEspace(CategorieEspaceBase):
    id: int
    
    class Config:
        from_attributes = True

# Schémas Espace
class EspaceBase(BaseModel):
    nom: str
    description: Optional[str] = None
    prix_heure: float
    capacite: Optional[int] = None
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    adresse: Optional[str] = None
    image1: Optional[str] = None
    image2: Optional[str] = None
    image3: Optional[str] = None

class EspaceCreate(EspaceBase):
    id_categorie: Optional[int] = None

class EspaceUpdate(BaseModel):
    nom: Optional[str] = None
    description: Optional[str] = None
    disponibilite: Optional[bool] = None
    prix_heure: Optional[float] = None
    capacite: Optional[int] = None
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    adresse: Optional[str] = None
    image1: Optional[str] = None
    image2: Optional[str] = None
    image3: Optional[str] = None

class Espace(EspaceBase):
    id: int
    id_categorie: Optional[int] = None
    disponibilite: Optional[bool] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Schémas Avis
class AvisBase(BaseModel):
    message: str
    note: Optional[int] = None

class AvisCreate(AvisBase):
    espace_id: int

class Avis(AvisBase):
    id: int
    user_id: int
    espace_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Schémas Reservation
class ReservationBase(BaseModel):
    date_debut: datetime
    date_fin: datetime
    message_client: Optional[str] = None

class ReservationCreate(ReservationBase):
    espace_id: int

class Reservation(ReservationBase):
    id: int
    user_id: int
    espace_id: int
    prix_total: float
    status: StatusReservation
    created_at: datetime
    
    class Config:
        from_attributes = True

# Schémas Favoris
class FavorisCreate(BaseModel):
    espace_id: int

class Favoris(BaseModel):
    id: int
    user_id: int
    espace_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True