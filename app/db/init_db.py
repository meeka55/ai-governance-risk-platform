from app.db.database import Base, engine
from app.models import (
    AISystem,
    AuditLog,
    GovernanceReview,
    ModelCard,
    RiskAssessment,
)


def initialize_database():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    initialize_database()
    print("Database tables created successfully.")
    print(", ".join(Base.metadata.tables.keys()))
