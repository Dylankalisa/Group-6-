
import bcrypt
from models import User, APIKey, Base
import uuid
from database import SessionLocal, engine

# Create tables
Base.metadata.create_all(bind=engine)

def seed_data():
    db = SessionLocal()
    try:
        # Create admin user
        admin_password = "admin_password"
        hashed_admin_password = bcrypt.hashpw(admin_password.encode('utf-8'), bcrypt.gensalt())
        admin_tenant_id = str(uuid.uuid4())
        admin_user = User(
            tenant_id=admin_tenant_id,
            username="admin",
            hashed_password=hashed_admin_password.decode('utf-8'),
            role="admin"
        )
        db.add(admin_user)
        db.commit()

        # Create API key for admin
        admin_api_key = APIKey(
            tenant_id=admin_tenant_id,
            api_key=str(uuid.uuid4()),
            user_id=admin_user.id,
            tier="Pro"
        )
        db.add(admin_api_key)
        db.commit()

        # Create regular user
        user_password = "user_password"
        hashed_user_password = bcrypt.hashpw(user_password.encode('utf-8'), bcrypt.gensalt())
        user_tenant_id = str(uuid.uuid4())
        regular_user = User(
            tenant_id=user_tenant_id,
            username="testuser",
            hashed_password=hashed_user_password.decode('utf-8'),
            role="user"
        )
        db.add(regular_user)
        db.commit()

        # Create API key for regular user
        user_api_key = APIKey(
            tenant_id=user_tenant_id,
            api_key=str(uuid.uuid4()),
            user_id=regular_user.id,
            tier="Free"
        )
        db.add(user_api_key)
        db.commit()

        print("Database seeded with an admin and a regular user.")
        print(f"Admin API Key: {admin_api_key.api_key}")
        print(f"User API Key: {user_api_key.api_key}")

    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
