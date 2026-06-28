from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from database import Base
import datetime

class Utilisateur(Base):
    __tablename__ = "utilisateur"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    mot_de_passe = Column(String(255), nullable=False)
    budget = Column(Float, default=0.0)
    preferences = Column(String(255), default="")
    date_inscription = Column(DateTime, default=datetime.datetime.utcnow)
    is_admin = Column(Boolean, default=False)  # Administrateur

    # Relations : seulement les recommandations (pas d'avis)
    recommandations = relationship("Recommandation", back_populates="utilisateur")

class Ville(Base):
    __tablename__ = "ville"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(100), nullable=False)
    region = Column(String(100))
    description = Column(Text)
    image_url = Column(String(255), default="")
    latitude = Column(Float, default=0.0)
    longitude = Column(Float, default=0.0)

    lieux = relationship("LieuTouristique", back_populates="ville")

class LieuTouristique(Base):
    __tablename__ = "lieu_touristique"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(100), nullable=False)
    description = Column(Text)
    categorie = Column(String(50))
    localisation = Column(String(255))
    tarif = Column(Float, default=0.0)
    horaires = Column(String(100), default="")
    ville_id = Column(Integer, ForeignKey("ville.id", ondelete="CASCADE"))

    ville = relationship("Ville", back_populates="lieux")
    recommandations = relationship("Recommandation", back_populates="lieu")

class Recommandation(Base):
    __tablename__ = "recommandation"

    id = Column(Integer, primary_key=True, index=True)
    utilisateur_id = Column(Integer, ForeignKey("utilisateur.id", ondelete="CASCADE"))
    lieu_id = Column(Integer, ForeignKey("lieu_touristique.id", ondelete="CASCADE"))
    score = Column(Float, default=0.0)
    date_generation = Column(DateTime, default=datetime.datetime.utcnow)

    utilisateur = relationship("Utilisateur", back_populates="recommandations")
    lieu = relationship("LieuTouristique", back_populates="recommandations")