from dataclasses import dataclass
from .models import User, Book
from .repository import UserRepository, BookRepository
from common.common import (
    NotFoundError,
    ValidationError,
    ConflictError,
    ForbiddenError,
    parse_date,
)


class UserService:
    def __init__(self, user_repo, book_repo):
        self.user_repo = user_repo
        self.book_repo = book_repo

    def list_users(self):
        return self.user_repo.list_all()

    def get_user(self, user_id):
        user = self.user_repo.get(user_id)
        if not user:
            raise NotFoundError("User not found")
        return user

    def register_user(self, data):
        name = (data.get("name") or "").strip()
        dob = parse_date(data.get("date_of_birth"))
        if not name or not dob:
            raise ValidationError("name and date_of_birth are required")
        user = User.create_new_user(name, dob)
        self.user_repo.add(user)
        self.user_repo.commit()
        return user

    def update_user(self, user_id, data):
        user = self.get_user(user_id)
        user.update_info(
            name=(data.get("name") or "").strip() or None,
            date_of_birth=parse_date(data.get("date_of_birth")),
        )
        self.user_repo.commit()
        return user

    def activate_user(self, user_id):
        user = self.get_user(user_id)
        user.activate()
        self.user_repo.commit()
        return user

    def deactivate_user(self, user_id):
        user = self.get_user(user_id)
        user.deactivate()
        self.user_repo.commit()
        return user

    def delete_user(self, user_id):
        user = self.get_user(user_id)
        if self.book_repo.count_borrowed_by(user_id) > 0:
            raise ConflictError("User still has borrowed books")
        self.user_repo.delete(user)
        self.user_repo.commit()


class BookService:
    def __init__(self, book_repo):
        self.book_repo = book_repo

    def list_books(self):
        return self.book_repo.list_all()

    def get_book(self, book_id):
        book = self.book_repo.get(book_id)
        if not book:
            raise NotFoundError("Book not found")
        return book

    def register_book(self, data):
        title = (data.get("title") or "").strip()
        author = (data.get("author") or "").strip()
        if not title or not author:
            raise ValidationError("title and author are required")
        book = Book.create_new_book(title, author)
        self.book_repo.add(book)
        self.book_repo.commit()
        return book

    def update_book(self, book_id, data):
        book = self.get_book(book_id)
        if data.get("title"):
            book.title = data["title"].strip()
        if data.get("author"):
            book.author = data["author"].strip()
        self.book_repo.commit()
        return book

    def delete_book(self, book_id):
        book = self.get_book(book_id)
        if book.is_borrowed():
            raise ConflictError("Cannot delete a borrowed book")
        self.book_repo.delete(book)
        self.book_repo.commit()

    def search_books(self, keyword):
        if not keyword or not keyword.strip():
            raise ValidationError("Missing keyword")
        return self.book_repo.search(keyword)


class LibraryService:

    def __init__(self, user_repo, book_repo):
        self.user_repo = user_repo
        self.book_repo = book_repo

    def checkout(self, user_id, book_id):
        user = self.user_repo.get(user_id)
        book = self.book_repo.get_for_update(book_id)
        if not user or not book:
            raise NotFoundError("User or book not found")
        if not user.is_active:
            raise ForbiddenError("User is not active")
        if not book.check_out(user.user_id):
            raise ConflictError("Book already borrowed")
        self.book_repo.commit()
        return book

    def return_book(self, user_id, book_id):
        book = self.book_repo.get_for_update(book_id)
        if not book:
            raise NotFoundError("Book not found")
        if book.borrowed_by != user_id:
            raise ConflictError("This user did not borrow this book")
        book.return_book()
        self.book_repo.commit()
        return book


@dataclass
class Services:
    users: UserService
    books: BookService
    library: LibraryService


def build_services() -> Services:
    user_repo = UserRepository()
    book_repo = BookRepository()
    return Services(
        users=UserService(user_repo, book_repo),
        books=BookService(book_repo),
        library=LibraryService(user_repo, book_repo),
    )
