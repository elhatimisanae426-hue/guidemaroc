import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sqlalchemy.orm import Session
from models import Utilisateur, LieuTouristique
import crud

class RecommenderSystem:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.lieux_df = None

    def train(self, db: Session):
        lieux = crud.get_all_lieux(db)
        if not lieux:
            return None

        data = []
        categories = ["Monument", "Restaurant", "Plage", "Jardin", "Musée", "Souq"]

        for lieu in lieux:
            cat_encoded = [1 if lieu.categorie == cat else 0 for cat in categories]
            data.append({
                "id": lieu.id,
                "tarif": lieu.tarif,
                **dict(zip(categories, cat_encoded))
            })

        self.lieux_df = pd.DataFrame(data)
        feature_cols = ["tarif"] + categories
        X = self.scaler.fit_transform(self.lieux_df[feature_cols].values)

        n_clusters = min(5, len(lieux))
        self.model = KMeans(n_clusters=n_clusters, random_state=42)
        self.model.fit(X)
        self.lieux_df['cluster'] = self.model.labels_

        return self.model

    def get_recommendations(self, user_id: int, db: Session, limit: int = 10):
        user = crud.get_user_by_id(db, user_id)
        if not user:
            return []

        if self.model is None:
            self.train(db)

        all_lieux = crud.get_all_lieux(db)
        if not all_lieux:
            return []

        scores = []
        for lieu in all_lieux:
            score = 0.0

            # Préférences utilisateur
            if user.preferences:
                lieu_text = (lieu.nom + " " + lieu.description).lower()
                for word in user.preferences.lower().split():
                    if word in lieu_text:
                        score += 0.3

            # Budget
            if user.budget > 0 and lieu.tarif <= user.budget / 5:
                score += 0.2

            scores.append({
                "lieu_id": lieu.id,
                "score": score,
                "nom": lieu.nom,
                "categorie": lieu.categorie
            })

        scores.sort(key=lambda x: x["score"], reverse=True)
        return scores[:limit]