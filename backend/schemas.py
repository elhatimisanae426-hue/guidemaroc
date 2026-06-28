from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict
from datetime import datetime

# ==================== AUTH ====================
class UtilisateurCreate(BaseModel):
    nom: str
    email: EmailStr
    mot_de_passe: str
    budget: Optional[float] = 0.0
    preferences: Optional[str] = ""

class UtilisateurLogin(BaseModel):
    email: EmailStr
    mot_de_passe: str

class UtilisateurOut(BaseModel):
    id: int
    nom: str
    email: str
    budget: Optional[float] = 0.0
    preferences: Optional[str] = ""
    date_inscription: Optional[datetime] = None

    class Config:
        from_attributes = True

# ==================== VILLES ====================
class VilleOut(BaseModel):
    id: int
    nom: str
    region: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    class Config:
        from_attributes = True

class VilleCreate(BaseModel):
    nom: str
    region: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class VilleUpdate(VilleCreate):
    pass

# ==================== LIEUX ====================
class LieuTouristiqueCreate(BaseModel):
    nom: str
    description: Optional[str] = None
    categorie: Optional[str] = None
    localisation: Optional[str] = None
    tarif: Optional[float] = 0.0
    horaires: Optional[str] = None
    ville_id: int

class LieuTouristiqueUpdate(LieuTouristiqueCreate):
    pass

class LieuTouristiqueOut(BaseModel):
    id: int
    nom: str
    description: Optional[str] = None
    categorie: str
    localisation: Optional[str] = None
    tarif: float
    horaires: Optional[str] = None
    ville_id: int
    ville: Optional[VilleOut] = None

    class Config:
        from_attributes = True

# ==================== RECOMMANDATIONS ====================
class RecommandationOut(BaseModel):
    lieu_id: int
    score: float
    nom: str
    categorie: str

# ==================== BUDGET ====================
class BudgetRequest(BaseModel):
    nb_jours: int
    niveau_budget: str  # economique, standard, luxe

class BudgetResponse(BaseModel):
    total: float
    detail: Dict[str, float]
    nb_jours: int
    niveau_budget: str