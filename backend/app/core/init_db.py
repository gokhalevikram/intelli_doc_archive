from app.core.database import engine, Base
from app.models import document, user


def init_db():
    """Initialize database tables"""
    # Drop all tables first to ensure clean slate
    Base.metadata.drop_all(bind=engine)
    # Create all tables
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database tables created successfully!")
