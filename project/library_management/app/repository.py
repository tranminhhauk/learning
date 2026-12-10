from sqlalchemy import select, or_, func
from .extensions import db
from .models import User, Book, BookStatus


class BaseRepository:
    model = None

    def get(self, obj_id):
        return db.session.get(self.model, obj_id)

    def list_all(self):
        return db.session.execute(select(self.model)).scalars().all()

    def add(self, obj):
        db.session.add(obj)

    def delete(self, obj):
        db.session.delete(obj)

    def commit(self):
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise 

class UserRepository(BaseRepository):
    model = User

class BookRepository(BaseRepository):
    model = Book

    def count_borrowed_by(self, user_id: int) -> int:
        stmt = select(func.count(Book.book_id)).where(
        Book.borrowed_by == user_id,
        Book.status == BookStatus.BORROWED,
    )
        return db.session.execute(stmt).scalar_one()


    def search(self, keyword: str):
        pattern = f"%{keyword.strip()}%"
        stmt = select(Book).where(
            or_(
                Book.title.ilike(pattern),
                Book.author.ilike(pattern),
            )
        )
        return db.session.execute(stmt).scalars().all()


    def get_for_update(self, book_id: int):
        stmt = (
            select(Book).where(Book.book_id == book_id).with_for_update()
        )
        return db.session.execute(stmt).scalar_one_or_none()