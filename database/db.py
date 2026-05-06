import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base, Category

DATABASE_URL = os.path.join(os.path.abspath(os.path.dirname(__file__)), "finance.db")
ENGINE = create_engine(f"sqlite:///{DATABASE_URL}", echo=False, future=True)
SessionLocal = sessionmaker(bind=ENGINE, expire_on_commit=False)


def init_db():
    Base.metadata.create_all(ENGINE)
    with SessionLocal() as session:
        existing = session.query(Category).count()
        if existing == 0:
            default_categories = [
                "Еда",
                "Транспорт",
                "Зарплата",
                "Развлечения",
                "Покупки",
                "Прочее",
            ]
            for name in default_categories:
                session.add(Category(name=name))
            session.commit()
