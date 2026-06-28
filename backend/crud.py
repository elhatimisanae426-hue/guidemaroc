from sqlalchemy.orm import Session
from models import Utilisateur, Ville, LieuTouristique, Recommandation
from typing import Optional, List

def get_user_by_email(db: Session, email: str):
    return db.query(Utilisateur).filter(Utilisateur.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(Utilisateur).filter(Utilisateur.id == user_id).first()

def get_all_villes(db: Session):
    return db.query(Ville).all()

def get_ville_by_id(db: Session, ville_id: int):
    return db.query(Ville).filter(Ville.id == ville_id).first()

def get_all_lieux(db: Session):
    return db.query(LieuTouristique).all()

def get_lieux_by_ville(db: Session, ville_id: int):
    return db.query(LieuTouristique).filter(LieuTouristique.ville_id == ville_id).all()

def get_lieu_by_id(db: Session, lieu_id: int):
    return db.query(LieuTouristique).filter(LieuTouristique.id == lieu_id).first()

def get_lieux(db: Session, categorie: Optional[str] = None):
    query = db.query(LieuTouristique)
    if categorie:
        query = query.filter(LieuTouristique.categorie == categorie)
    return query.all()