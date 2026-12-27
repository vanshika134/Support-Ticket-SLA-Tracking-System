
from getpass import getpass

from app.database import Base, engine, SessionLocal
from app.models.user import User
from app.models.ticket import Ticket
from app.services.security import hash_password


def main():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        email = input("Admin email: ").strip().lower()

        existing = db.query(User).filter(
            User.email == email
        ).first()

        if existing:
            print("This email already exists. No new admin created.")
            return

        name = input("Admin name: ").strip()
        password = getpass("Admin password (minimum 8 characters): ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        admin = User(
            name=name,
            email=email,
            hashed_password=hash_password(password),
            role="Administrator"
        )

        db.add(admin)
        db.commit()

        print("Administrator created successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    main()
