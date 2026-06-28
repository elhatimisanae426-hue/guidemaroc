from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Ville, LieuTouristique

def seed_data():
    db = SessionLocal()

    try:
        # Créer les tables
        Base.metadata.create_all(bind=engine)

        # Vérifier si des données existent déjà
        if db.query(Ville).count() > 0:
            print("⚠️ Des données existent déjà. Arrêt du seed.")
            return

        # Villes
        villes = [
            {
                "nom": "Marrakech",
                "region": "Marrakech-Safi",
                "description": "La ville ocre, joyau du Maroc, célèbre pour sa place Jemaa el-Fna et ses jardins.",
                "latitude": 31.6295,
                "longitude": -7.9811
            },
            {
                "nom": "Fès",
                "region": "Fès-Meknès",
                "description": "La ville spirituelle du Maroc, avec sa médina classée à l'UNESCO.",
                "latitude": 34.0333,
                "longitude": -5.0000
            },
            {
                "nom": "Chefchaouen",
                "region": "Tanger-Tétouan-Al Hoceïma",
                "description": "La ville bleue du Maroc, nichée dans les montagnes du Rif.",
                "latitude": 35.1686,
                "longitude": -5.2697
            },
            {
                "nom": "Casablanca",
                "region": "Casablanca-Settat",
                "description": "La capitale économique, célèbre pour la mosquée Hassan II.",
                "latitude": 33.5731,
                "longitude": -7.5898
            },
            {
                "nom": "Essaouira",
                "region": "Marrakech-Safi",
                "description": "La ville des alizés, charmante cité portuaire avec ses remparts.",
                "latitude": 31.5085,
                "longitude": -9.7595
            }
        ]

        for v in villes:
            ville = Ville(**v)
            db.add(ville)
        db.commit()

        # Lieux touristiques
        marrakech = db.query(Ville).filter(Ville.nom == "Marrakech").first()
        if marrakech:
            lieux = [
                {
                    "nom": "Jemaa el-Fna",
                    "description": "La place emblématique de Marrakech, animée jour et nuit",
                    "categorie": "Monument",
                    "localisation": "Centre de Marrakech",
                    "tarif": 0.0,
                    "ville_id": marrakech.id
                },
                {
                    "nom": "Jardin Majorelle",
                    "description": "Magnifique jardin botanique créé par Jacques Majorelle",
                    "categorie": "Jardin",
                    "localisation": "Quartier Guéliz",
                    "tarif": 70.0,
                    "ville_id": marrakech.id
                },
                {
                    "nom": "Palais Bahia",
                    "description": "Palais du 19ème siècle avec des jardins magnifiques",
                    "categorie": "Monument",
                    "localisation": "Médina de Marrakech",
                    "tarif": 70.0,
                    "ville_id": marrakech.id
                }
            ]
            for lieu in lieux:
                db.add(LieuTouristique(**lieu))
            db.commit()

        print("✅ Données initiales ajoutées avec succès !")

    except Exception as e:
        print(f"❌ Erreur : {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()