from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

class StatusReservation(enum.Enum):
    EN_ATTENTE = "en_attente"
    CONFIRMEE = "confirmee" 
    ANNULEE = "annulee"
    TERMINEE = "terminee"

class TypeUser(Base):
    __tablename__ = "type_utilisateurs"
    
    id = Column(Integer, primary_key=True, index=True)
    libelle = Column(String(100), nullable=False)
    description = Column(Text)
    
    users = relationship("User", back_populates="type_user")
 
class User(Base):
    __tablename__ = "utilisateurs"
    
    id = Column(Integer, primary_key=True, index=True)
    id_type_user = Column(Integer, ForeignKey("type_utilisateurs.id"))
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    
    type_user = relationship("TypeUser", back_populates="users")
    avis = relationship("Avis", back_populates="user")
    reservations = relationship("Reservation", back_populates="user")
    favoris = relationship("Favoris", back_populates="user")

class CategorieEspace(Base):
    __tablename__ = "categorie_espace"
    
    id = Column(Integer, primary_key=True, index=True)
    libelle_categorie = Column(String(100), nullable=False)
    
    espaces = relationship("Espace", back_populates="categorie")

class Espace(Base):
    __tablename__ = "espace"
    
    id = Column(Integer, primary_key=True, index=True)
    id_categorie = Column(Integer, ForeignKey("categorie_espace.id"))
    nom = Column(String(200), nullable=False)
    description = Column(Text)
    disponibilite = Column(Boolean, default=True)
    prix_heure = Column(Float, nullable=False)
    capacite = Column(Integer)
    longitude = Column(Float)
    latitude = Column(Float)
    adresse = Column(String(500))
    image1 = Column(Text)
    image2 = Column(Text)
    image3 = Column(Text)
    caracteristiques = Column(String, default="[]")  # Stocke un tableau JSON sous forme de chaîne, peut être vide
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    categorie = relationship("CategorieEspace", back_populates="espaces")
    avis = relationship("Avis", back_populates="espace")
    reservations = relationship("Reservation", back_populates="espace")
    favoris = relationship("Favoris", back_populates="espace")

class Avis(Base):
    __tablename__ = "avis"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("utilisateurs.id"))
    espace_id = Column(Integer, ForeignKey("espace.id"))
    message = Column(Text, nullable=False)
    note = Column(Integer)  # Note sur 5
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="avis")
    espace = relationship("Espace", back_populates="avis")

class Reservation(Base):
    __tablename__ = "reservations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("utilisateurs.id"))
    espace_id = Column(Integer, ForeignKey("espace.id"))
    date_debut = Column(DateTime, nullable=False)
    date_fin = Column(DateTime, nullable=False)
    prix_total = Column(Float, nullable=False)
    status = Column(Enum(StatusReservation), default=StatusReservation.EN_ATTENTE)
    message_client = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="reservations")
    espace = relationship("Espace", back_populates="reservations")

class Favoris(Base):
    __tablename__ = "favoris"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("utilisateurs.id"))
    espace_id = Column(Integer, ForeignKey("espace.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="favoris")
    espace = relationship("Espace", back_populates="favoris")