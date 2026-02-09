"""
Database initialization and seeding script
Run this to setup the database with initial data
"""
from app.core.database import engine, Base, SessionLocal
from app.models.models import User, UserSettings
from app.core.security import get_password_hash
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db():
    """Initialize database tables"""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully!")

def seed_demo_data():
    """Seed database with demo data"""
    db = SessionLocal()
    try:
        # Check if demo user exists
        existing = db.query(User).filter(User.email == "demo@example.com").first()
        
        if not existing:
            logger.info("Creating demo user...")
            
            # Create demo user
            demo_user = User(
                email="demo@example.com",
                username="demo_user",
                hashed_password=get_password_hash("demo123"),
                full_name="Demo User"
            )
            db.add(demo_user)
            db.flush()
            
            # Create user settings
            settings = UserSettings(user_id=demo_user.id)
            db.add(settings)
            db.commit()
            
            logger.info(f"Demo user created: {demo_user.email}")
        else:
            logger.info("Demo user already exists")
    
    except Exception as e:
        logger.error(f"Error seeding data: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
    seed_demo_data()
    logger.info("Database initialization complete!")
