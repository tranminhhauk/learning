from .extensions import db
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Date, ForeignKey
from datetime import date
from typing import Optional

class User(db.Model):
    __tablename__ = "users"

    user_id : Mapped[int] = mapped_column(primary_key=True)
    name : Mapped[str] = mapped_column(String(50))
    date_of_birth: Mapped[date] = mapped_column(Date)
    is_active : Mapped[bool] = mapped_column(default=True)


    def deactivate(self):
        self.is_active = False

    def activate(self):
        self.is_active = True

    def update_info(self, name = None, date_of_birth = None):
        if name:
            self.name = name
        if date_of_birth:
            self.date_of_birth = date_of_birth

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "name": self.name,
            "date_of_birth" : self.date_of_birth.isoformat(), 
            "is_active" : self.is_active
        }
    
    @classmethod
    def create_new_user(cls, name, date_of_birth):
        return cls(name=name, date_of_birth=date_of_birth, is_active=True)

class BookStatus:
    AVAILABLE = 'AVAILABLE'
    BORROWED = 'BORROWED'

class Book(db.Model):
    __tablename__ = "books"

    book_id : Mapped[int] = mapped_column(primary_key=True)
    title : Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(default=BookStatus.AVAILABLE)
    borrowed_by : Mapped[Optional[int]] = mapped_column(ForeignKey("users.user_id"))

    
    def check_out(self, user_id) -> bool:
        if self.status == BookStatus.BORROWED:
            return False
        else:
            self.status = BookStatus.BORROWED
            self.borrowed_by = user_id
            return True
    def return_book(self):
        self.status = BookStatus.AVAILABLE
        self.borrowed_by = None

    def is_borrowed(self) -> bool:
        return self.status == BookStatus.BORROWED or self.borrowed_by is not None

    def to_dict(self):
        return {"book_id": self.book_id, 
                "title": self.title, 
                "author": self.author, 
                "status": self.status, 
                "borrowed_by": self.borrowed_by
                }
    

    @classmethod
    def create_new_book(cls, title, author):
        return cls(title=title, author=author, status=BookStatus.AVAILABLE, borrowed_by=None)
    



