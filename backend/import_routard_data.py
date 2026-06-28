import re
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Ville, LieuTouristique

# Données extraites du guide HTML
DATA = [
    {
        "id": "marrakech",
        "name": "Marrakech",
        "tag": "Ville Ocre",
        "places": [
            {"name": "Jemaa el-Fna", "type": "Place publique / Animation", "free": True, "hours": "Toute la journée — animations dès 17h"},
            {"name": "Palais Bahia", "type": "Palais historique", "free": False, "price": "70 MAD", "hours": "9h–17h (sam–jeu), 9h–11h30 & 15h–17h (ven)"},
            {"name": "Tombeaux Saadiens", "type": "Site historique", "free": False, "price": "70 MAD", "hours": "9h–17h (tlj)"},
            {"name": "Musée de Marrakech", "type": "Musée", "free": False, "price": "80 MAD", "hours": "9h–18h30 (tlj)"},
            {"name": "Jardin Majorelle", "type": "Jardin / Musée", "free": False, "price": "150 MAD (jardin) + 100 MAD (Musée Berbère)", "hours": "8h–18h (oct–avr), 8h–18h30 (mai–sept)"},
            {"name": "Médersa Ben Youssef", "type": "Monument islamique", "free": False, "price": "70 MAD", "hours": "9h–18h (tlj)"},
            {"name": "Koutoubia (extérieur)", "type": "Mosquée / Architecture", "free": True, "hours": "Visible 24h/24 (intérieur non-musulmans : fermé)"},
            {"name": "Souk de Marrakech", "type": "Marché traditionnel", "free": True, "hours": "9h–20h (tlj)"}
        ]
    },
    {
        "id": "fes",
        "name": "Fès",
        "tag": "Ville Impériale",
        "places": [
            {"name": "Médina de Fès (Fès el-Bali)", "type": "Site UNESCO — centre historique", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Tanneries Chouara", "type": "Artisanat traditionnel", "free": True, "hours": "8h–17h (vue depuis les terrasses des boutiques)"},
            {"name": "Médersa Bou Inania", "type": "Monument islamique", "free": False, "price": "20 MAD", "hours": "8h30–17h30 (tlj)"},
            {"name": "Musée Dar Batha", "type": "Musée des arts", "free": False, "price": "20 MAD", "hours": "8h30–16h30 (mer–lun, fermé mar)"},
            {"name": "Borj Nord — Musée des Armes", "type": "Musée", "free": False, "price": "20 MAD", "hours": "9h–16h30 (mer–lun)"},
            {"name": "Médersa el-Attarine", "type": "Monument islamique", "free": False, "price": "20 MAD", "hours": "9h–17h (tlj)"},
            {"name": "Fontaine Nejjarine", "type": "Architecture / Fontaine", "free": True, "hours": "Visible en permanence"}
        ]
    },
    {
        "id": "casablanca",
        "name": "Casablanca",
        "tag": "Métropole économique",
        "places": [
            {"name": "Mosquée Hassan II", "type": "Mosquée — 2e plus grande au monde", "free": False, "price": "120 MAD (visite guidée)", "hours": "Visites guidées : 9h, 10h, 11h, 14h (sam–jeu)"},
            {"name": "Corniche Aïn Diab", "type": "Boulevard balnéaire", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Médina de Casablanca", "type": "Vieille ville", "free": True, "hours": "9h–19h (tlj)"},
            {"name": "Quartier Habous (Nouvelle Médina)", "type": "Architecture coloniale", "free": True, "hours": "9h–19h (tlj)"},
            {"name": "Musée du Judaïsme Marocain", "type": "Musée", "free": False, "price": "30 MAD", "hours": "10h–17h (lun–ven)"},
            {"name": "Villa des Arts", "type": "Galerie d'art", "free": False, "price": "20 MAD", "hours": "10h–19h (mar–sam)"}
        ]
    },
    {
        "id": "rabat",
        "name": "Rabat",
        "tag": "Capitale du Royaume",
        "places": [
            {"name": "Tour Hassan", "type": "Monument historique (XIIe s.)", "free": True, "hours": "8h–18h30 (tlj)"},
            {"name": "Mausolée Mohammed V", "type": "Mausolée royal", "free": True, "hours": "8h–18h30 (tlj, sauf prières)"},
            {"name": "Kasbah des Oudayas", "type": "Forteresse — site UNESCO", "free": True, "hours": "8h–20h (été), 8h–18h (hiver)"},
            {"name": "Chellah (Nécropole)", "type": "Ruines romaines et médiévales", "free": False, "price": "70 MAD", "hours": "8h30–17h30 (tlj)"},
            {"name": "Musée National d'Archéologie", "type": "Musée", "free": False, "price": "20 MAD", "hours": "9h–16h30 (mer–lun)"},
            {"name": "Médina de Rabat", "type": "Souk / Artisanat", "free": True, "hours": "9h–20h (tlj)"},
            {"name": "Musée Mohammed VI d'Art Moderne", "type": "Musée d'art contemporain", "free": False, "price": "60 MAD", "hours": "10h–18h (mar–dim)"}
        ]
    },
    {
        "id": "chefchaouen",
        "name": "Chefchaouen",
        "tag": "Ville Bleue",
        "places": [
            {"name": "Médina bleue", "type": "Centre historique — architecture unique", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Kasbah (Musée local)", "type": "Musée / Forteresse", "free": False, "price": "10 MAD", "hours": "9h–13h & 15h–18h (mer–lun)"},
            {"name": "Place Outa el-Hammam", "type": "Place centrale", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Ras el-Maa (cascade)", "type": "Site naturel", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Sentier du Parc Talassemtane", "type": "Randonnée / Nature", "free": True, "hours": "Accessible toute la journée"}
        ]
    },
    {
        "id": "essaouira",
        "name": "Essaouira",
        "tag": "Cité des Alizés",
        "places": [
            {"name": "Remparts (Skala de la Ville)", "type": "Fortification historique", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Skala du Port", "type": "Forteresse portuaire", "free": False, "price": "10 MAD", "hours": "8h30–12h & 14h30–18h (tlj)"},
            {"name": "Médina d'Essaouira", "type": "Centre historique — site UNESCO", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Musée Sidi Mohammed ben Abdallah", "type": "Musée régional", "free": False, "price": "10 MAD", "hours": "8h30–12h & 14h30–18h (mer–lun)"},
            {"name": "Plage d'Essaouira", "type": "Plage / Sports nautiques", "free": True, "hours": "Accessible 24h/24"}
        ]
    },
    {
        "id": "meknes",
        "name": "Meknès",
        "tag": "Ville Impériale",
        "places": [
            {"name": "Bab Mansour", "type": "Porte monumentale (XVIIIe s.)", "free": True, "hours": "Visible 24h/24"},
            {"name": "Mausolée Moulay Ismail", "type": "Mausolée royal", "free": True, "hours": "9h–12h & 15h–18h (ven fermé matin)"},
            {"name": "Volubilis (site romain)", "type": "Ruines romaines — site UNESCO", "free": False, "price": "70 MAD", "hours": "8h–19h30 (tlj)"},
            {"name": "Musée Dar Jamaï", "type": "Musée des arts marocains", "free": False, "price": "20 MAD", "hours": "9h–16h30 (mer–lun)"},
            {"name": "Greniers & Écuries royales (Heri es-Souani)", "type": "Monument historique", "free": False, "price": "30 MAD", "hours": "9h–12h & 15h–18h (tlj)"}
        ]
    },
    {
        "id": "agadir",
        "name": "Agadir",
        "tag": "Ville Balnéaire",
        "places": [
            {"name": "Plage d'Agadir", "type": "Plage — 10 km de sable", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Kasbah d'Agadir Oufella", "type": "Ruines — vue panoramique", "free": True, "hours": "8h–20h (été), 8h–18h (hiver)"},
            {"name": "Souk El Had", "type": "Grand marché couvert", "free": True, "hours": "8h–18h30 (tlj sauf ven matin)"},
            {"name": "Musée du Patrimoine Amazigh", "type": "Musée berbère", "free": False, "price": "20 MAD", "hours": "9h30–17h30 (lun–sam)"},
            {"name": "Marina d'Agadir", "type": "Port de plaisance / Promenade", "free": True, "hours": "Accessible 24h/24"},
            {"name": "Vallée des Oiseaux (parc)", "type": "Jardin zoologique", "free": False, "price": "10 MAD", "hours": "9h–12h30 & 14h30–18h (tlj)"}
        ]
    }
]

def extract_price(price_str):
    if not price_str:
        return 0.0
    match = re.search(r'(\d+\.?\d*)', price_str)
    if match:
        return float(match.group(1))
    return 0.0

def import_data():
    db = SessionLocal()
    try:
        Base.metadata.create_all(bind=engine)
        existing = db.query(Ville).count()
        if existing > 0:
            print(f"⚠️ {existing} villes existent déjà.")
            confirm = input("Voulez-vous supprimer toutes les données existantes et les réimporter ? (oui/non) : ")
            if confirm.lower() != 'oui':
                print("❌ Importation annulée.")
                return
            db.query(LieuTouristique).delete()
            db.query(Ville).delete()
            db.commit()
            print("🗑️ Données existantes supprimées.")

        print("📥 Importation des données en cours...")
        for city_data in DATA:
            ville = Ville(
                nom=city_data["name"],
                region=city_data["tag"],
                description=f"Ville {city_data['tag']} — {city_data['name']}",
                image_url=f"https://via.placeholder.com/300x200?text={city_data['name']}",
                latitude=0.0,
                longitude=0.0
            )
            db.add(ville)
            db.flush()
            for place in city_data["places"]:
                price_str = place.get("price", "0 MAD")
                tarif = extract_price(price_str) if not place["free"] else 0.0
                lieu = LieuTouristique(
                    nom=place["name"],
                    description=place["type"],
                    categorie=place["type"].split(" — ")[0] if " — " in place["type"] else place["type"],
                    localisation=city_data["name"],
                    tarif=tarif,
                    horaires=place["hours"],
                    ville_id=ville.id
                )
                db.add(lieu)
            print(f"  ✅ {city_data['name']}: {len(city_data['places'])} lieux importés")
        db.commit()
        print("\n✅ Importation terminée avec succès !")
        print(f"📊 {len(DATA)} villes et {sum(len(c['places']) for c in DATA)} lieux importés.")
    except Exception as e:
        print(f"❌ Erreur : {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    import_data()