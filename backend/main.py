from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional, List
import uvicorn

from database import engine, get_db
from models import Base, Utilisateur, Ville, LieuTouristique, Recommandation
from schemas import (
    UtilisateurCreate, UtilisateurOut, UtilisateurLogin,
    VilleOut, LieuTouristiqueOut, LieuTouristiqueCreate,
    RecommandationOut, BudgetRequest, BudgetResponse,
    VilleCreate, VilleUpdate, LieuTouristiqueUpdate
)
from auth import (
    create_access_token, verify_password, get_password_hash,
    get_current_user, get_current_admin
)
from recommender import RecommenderSystem
import crud

# Créer les tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Guid'Maroc API",
    description="Système de recommandation touristique pour le Maroc",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

recommender = RecommenderSystem()

# ==================== AUTH ====================
@app.post("/api/auth/register", response_model=UtilisateurOut)
def register(user: UtilisateurCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email déjà utilisé")
    hashed_password = get_password_hash(user.mot_de_passe)
    new_user = Utilisateur(
        nom=user.nom,
        email=user.email,
        mot_de_passe=hashed_password,
        budget=user.budget,
        preferences=user.preferences
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/api/auth/login")
def login(user: UtilisateurLogin, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, user.email)
    if not db_user or not verify_password(user.mot_de_passe, db_user.mot_de_passe):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")
    token = create_access_token(data={"sub": db_user.email})
    return {"access_token": token, "token_type": "bearer", "user": db_user}

# ==================== VILLES (publiques) ====================
@app.get("/api/villes", response_model=List[VilleOut])
def get_villes(db: Session = Depends(get_db)):
    return crud.get_all_villes(db)

@app.get("/api/villes/{ville_id}", response_model=VilleOut)
def get_ville(ville_id: int, db: Session = Depends(get_db)):
    ville = crud.get_ville_by_id(db, ville_id)
    if not ville:
        raise HTTPException(status_code=404, detail="Ville non trouvée")
    return ville

@app.get("/api/villes/{ville_id}/lieux", response_model=List[LieuTouristiqueOut])
def get_lieux_by_ville(ville_id: int, db: Session = Depends(get_db)):
    return crud.get_lieux_by_ville(db, ville_id)

# ==================== LIEUX (publics) ====================
@app.get("/api/lieux", response_model=List[LieuTouristiqueOut])
def get_lieux(categorie: Optional[str] = None, db: Session = Depends(get_db)):
    return crud.get_lieux(db, categorie)

@app.get("/api/lieux/{lieu_id}", response_model=LieuTouristiqueOut)
def get_lieu(lieu_id: int, db: Session = Depends(get_db)):
    lieu = crud.get_lieu_by_id(db, lieu_id)
    if not lieu:
        raise HTTPException(status_code=404, detail="Lieu non trouvé")
    return lieu

# ==================== ADMIN : VILLES (protégées) ====================
@app.post("/api/admin/villes", response_model=VilleOut)
def create_ville(
        ville: VilleCreate,
        db: Session = Depends(get_db),
        admin: Utilisateur = Depends(get_current_admin)  # <-- PROTECTION
):
    existing = db.query(Ville).filter(Ville.nom == ville.nom).first()
    if existing:
        raise HTTPException(status_code=400, detail="Cette ville existe déjà")
    new_ville = Ville(**ville.dict())
    db.add(new_ville)
    db.commit()
    db.refresh(new_ville)
    return new_ville

@app.put("/api/admin/villes/{ville_id}", response_model=VilleOut)
def update_ville(
        ville_id: int,
        ville: VilleUpdate,
        db: Session = Depends(get_db),
        admin: Utilisateur = Depends(get_current_admin)
):
    db_ville = crud.get_ville_by_id(db, ville_id)
    if not db_ville:
        raise HTTPException(status_code=404, detail="Ville non trouvée")
    for key, value in ville.dict(exclude_unset=True).items():
        setattr(db_ville, key, value)
    db.commit()
    db.refresh(db_ville)
    return db_ville

@app.delete("/api/admin/villes/{ville_id}")
def delete_ville(
        ville_id: int,
        db: Session = Depends(get_db),
        admin: Utilisateur = Depends(get_current_admin)
):
    db_ville = crud.get_ville_by_id(db, ville_id)
    if not db_ville:
        raise HTTPException(status_code=404, detail="Ville non trouvée")
    db.delete(db_ville)
    db.commit()
    return {"message": "Ville supprimée avec succès"}

# ==================== ADMIN : LIEUX (protégées) ====================
@app.post("/api/admin/lieux", response_model=LieuTouristiqueOut)
def create_lieu(
        lieu: LieuTouristiqueCreate,
        db: Session = Depends(get_db),
        admin: Utilisateur = Depends(get_current_admin)
):
    ville = crud.get_ville_by_id(db, lieu.ville_id)
    if not ville:
        raise HTTPException(status_code=404, detail="Ville non trouvée")
    new_lieu = LieuTouristique(**lieu.dict())
    db.add(new_lieu)
    db.commit()
    db.refresh(new_lieu)
    return new_lieu

@app.put("/api/admin/lieux/{lieu_id}", response_model=LieuTouristiqueOut)
def update_lieu(
        lieu_id: int,
        lieu: LieuTouristiqueUpdate,
        db: Session = Depends(get_db),
        admin: Utilisateur = Depends(get_current_admin)
):
    db_lieu = crud.get_lieu_by_id(db, lieu_id)
    if not db_lieu:
        raise HTTPException(status_code=404, detail="Lieu non trouvé")
    for key, value in lieu.dict(exclude_unset=True).items():
        setattr(db_lieu, key, value)
    db.commit()
    db.refresh(db_lieu)
    return db_lieu

@app.delete("/api/admin/lieux/{lieu_id}")
def delete_lieu(
        lieu_id: int,
        db: Session = Depends(get_db),
        admin: Utilisateur = Depends(get_current_admin)
):
    db_lieu = crud.get_lieu_by_id(db, lieu_id)
    if not db_lieu:
        raise HTTPException(status_code=404, detail="Lieu non trouvé")
    db.delete(db_lieu)
    db.commit()
    return {"message": "Lieu supprimé avec succès"}

# ==================== BUDGET ====================
@app.post("/api/budget/calculer", response_model=BudgetResponse)
def calculer_budget(request: BudgetRequest):
    couts = {
        "economique": {"hebergement": 150, "restauration": 80, "transport": 30},
        "standard": {"hebergement": 400, "restauration": 150, "transport": 50},
        "luxe": {"hebergement": 800, "restauration": 300, "transport": 100}
    }
    if request.niveau_budget not in couts:
        raise HTTPException(status_code=400, detail="Niveau de budget invalide")
    cout = couts[request.niveau_budget]
    nb = request.nb_jours
    total_hebergement = cout["hebergement"] * nb
    total_restauration = cout["restauration"] * nb
    total_transport = cout["transport"] * nb
    total_activites = 200 * nb
    total = total_hebergement + total_restauration + total_transport + total_activites
    return BudgetResponse(
        total=total,
        detail={
            "hebergement": total_hebergement,
            "restauration": total_restauration,
            "transport": total_transport,
            "activites": total_activites
        },
        nb_jours=nb,
        niveau_budget=request.niveau_budget
    )

# ==================== RECOMMANDATIONS ====================
@app.get("/api/recommandations/{user_id}", response_model=List[RecommandationOut])
def get_recommandations(user_id: int, db: Session = Depends(get_db), limit: int = 10):
    user = crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    recommandations = recommender.get_recommendations(user_id, db, limit)
    for rec in recommandations:
        db_recomm = Recommandation(
            utilisateur_id=user_id,
            lieu_id=rec["lieu_id"],
            score=rec["score"]
        )
        db.add(db_recomm)
    db.commit()
    return recommandations

@app.post("/api/recommandations/entrainer")
def entrainer_modele(db: Session = Depends(get_db)):
    recommender.train(db)
    return {"message": "Modèle entraîné avec succès"}

# ==================== GÉNÉRATION D'ITINÉRAIRE ====================
@app.post("/api/itineraires/generer")
def generer_itineraire(
        user_id: int,
        ville_id: int,
        nb_jours: int,
        db: Session = Depends(get_db)
):
    user = crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    lieux = crud.get_lieux_by_ville(db, ville_id)
    if not lieux:
        raise HTTPException(status_code=404, detail="Aucun lieu pour cette ville")
    recs = recommender.get_recommendations(user_id, db, len(lieux))
    lieux_organises = []
    for rec in recs:
        lieu = crud.get_lieu_by_id(db, rec["lieu_id"])
        if lieu and lieu.ville_id == ville_id:
            lieux_organises.append({
                "lieu": lieu,
                "score": rec["score"]
            })
    jours = []
    if lieux_organises:
        lieux_par_jour = max(1, len(lieux_organises) // nb_jours)
        for j in range(nb_jours):
            debut = j * lieux_par_jour
            fin = min(debut + lieux_par_jour, len(lieux_organises))
            jours.append({
                "jour": j + 1,
                "lieux": lieux_organises[debut:fin]
            })
        total_places = sum(len(j["lieux"]) for j in jours)
        if total_places < len(lieux_organises):
            restants = lieux_organises[total_places:]
            jours[-1]["lieux"].extend(restants)
    return {"itineraire": jours, "total_jours": nb_jours}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)