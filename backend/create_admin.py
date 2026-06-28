from database import SessionLocal
from models import Utilisateur
from auth import get_password_hash

def create_admin():
    db = SessionLocal()

    admin = db.query(Utilisateur).filter(Utilisateur.email == "admin@guidmaroc.com").first()
    if admin:
        print("✅ Le compte administrateur existe déjà.")
        print(f"   Email : {admin.email}")
        db.close()
        return

    admin = Utilisateur(
        nom="Administrateur",
        email="admin@guidmaroc.com",
        mot_de_passe=get_password_hash("Admin123!"),
        budget=0.0,
        preferences="",
        is_admin=True
    )
    db.add(admin)
    db.commit()
    print("✅ Compte administrateur créé avec succès !")
    print("   📧 Email : admin@guidmaroc.com")
    print("   🔑 Mot de passe : Admin123!")
    db.close()

if __name__ == "__main__":
    create_admin()