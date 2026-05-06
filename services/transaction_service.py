from database.db import SessionLocal
from database.models import Transaction, Category
from sqlalchemy.orm import joinedload


def create_transaction(
    amount: float, type_: str, category_id: int, description: str = ""
):
    with SessionLocal() as session:
        transaction = Transaction(
            amount=amount,
            type=type_,
            category_id=category_id,
            description=description,
        )
        session.add(transaction)
        session.commit()
        session.refresh(transaction)
        return transaction


def delete_transaction(transaction_id: int):
    with SessionLocal() as session:
        transaction = session.get(Transaction, transaction_id)
        if transaction:
            session.delete(transaction)
            session.commit()
            return True
        return False


def get_all_transactions(type_filter: str = None, category_id: int = None):
    with SessionLocal() as session:
        query = (
            session.query(Transaction)
            .options(joinedload(Transaction.category))
            .order_by(Transaction.created_at.desc())
        )

        if type_filter in ("income", "expense"):
            query = query.filter(Transaction.type == type_filter)
        if category_id is not None:
            query = query.filter(Transaction.category_id == category_id)

        return query.all()


def get_categories():
    with SessionLocal() as session:
        return session.query(Category).order_by(Category.name).all()


def get_balance():
    with SessionLocal() as session:
        incomes = session.query(Transaction).filter(Transaction.type == "income").all()
        expenses = (
            session.query(Transaction).filter(Transaction.type == "expense").all()
        )

        income_sum = sum(t.amount for t in incomes)
        expense_sum = sum(t.amount for t in expenses)
        return income_sum - expense_sum
