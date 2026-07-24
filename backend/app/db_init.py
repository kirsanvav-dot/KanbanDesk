from app.database import Base, get_engine, get_session_factory
from app.seed import seed_database


def init_database() -> None:
    engine = get_engine()
    Base.metadata.create_all(bind=engine)

    db = get_session_factory()()
    try:
        seed_database(db)
    finally:
        db.close()
