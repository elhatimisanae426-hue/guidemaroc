from sqlalchemy.orm import Session
from database import SessionLocal
from models import Ville

# Dictionnaire des images par ville
IMAGES = {
    "Marrakech": "https://images.unsplash.com/photo-1597213488560-34ba2f7e5a5f?w=600&h=400&fit=crop",
    "Chefchaouen": "https://images.unsplash.com/photo-1544654803-b69140b285a1?w=600&h=400&fit=crop",
    "Fès": "https://images.unsplash.com/photo-1583411685587-3a7c2c2d6b0b?w=600&h=400&fit=crop",
    "Casablanca": "https://images.unsplash.com/photo-1583411685587-3a7c2c2d6b0b?w=600&h=400&fit=crop",
    "Rabat": "https://images.unsplash.com/photo-1583411685587-3a7c2c2d6b0b?w=600&h=400&fit=crop",
    "Essaouira": "https://images.unsplash.com/photo-1583411685587-3a7c2c2d6b0b?w=600&h=400&fit=crop",
    "Meknès": "https://images.unsplash.com/photo-1583411685587-3a7c2c2d6b0b?w=600&h=400&fit=crop",
    "Agadir": "https://images.unsplash.com/photo-1583411685587-3a7c2c2d6b0b?w=600&h=400&fit=crop"
}

def update_images():
    db = SessionLocal()
    try:
        for nom, url in IMAGES.items():
            ville = db.query(Ville).filter(Ville.nom == nom).first()
            if ville:
                ville.image_url = url
                print(f"✅ {nom} mis à jour")
            else:
                print(f"⚠️ Ville non trouvée : {nom}")
        db.commit()
        print("\n✅ Toutes les images ont été mises à jour !")
    except Exception as e:
        print(f"❌ Erreur : {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    update_images()