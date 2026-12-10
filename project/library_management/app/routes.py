from flask import Blueprint, current_app, jsonify, request

from common.common import AppError

main_bp = Blueprint("main", __name__)


def services():
    return current_app.extensions["services"]


def json_body():
    data = request.get_json(silent=True)
    if data is None:
        raise 
    return data


def reply(payload, status=200):
    return jsonify(payload), status


@main_bp.app_errorhandler(AppError)
def handle_app_error(err):
    return reply({"error": err.message}, err.status_code)


@main_bp.app_errorhandler(404)
def handle_404(_):
    return reply({"error": "Not found"}, 404)


@main_bp.app_errorhandler(405)
def handle_405(_):
    return reply({"error": "Method not allowed"}, 405)


@main_bp.get("/user")
def list_users():
    users = services().users.list_users()
    return reply({"show all": [u.to_dict() for u in users]})


@main_bp.post("/user")
def create_user():
    user = services().users.register_user(json_body())
    return reply({"created new user": user.to_dict()}, 201)


@main_bp.put("/user/<int:user_id>")
def update_user(user_id):
    user = services().users.update_user(user_id, json_body())
    return reply({"update successfully": user.to_dict()})


@main_bp.delete("/user/<int:user_id>")
def delete_user(user_id):
    services().users.delete_user(user_id)
    return reply({"msg": "User deleted successfully"})


@main_bp.put("/user/deactivate/<int:user_id>")
def deactivate_user(user_id):
    user = services().users.deactivate_user(user_id)
    return reply({"Deactivate OK": user.to_dict()})


@main_bp.put("/user/activate/<int:user_id>")
def activate_user(user_id):
    user = services().users.activate_user(user_id)
    return reply({"Activate OK": user.to_dict()})


@main_bp.get("/book")
def list_books():
    books = services().books.list_books()
    return reply({"Show all Books": [b.to_dict() for b in books]})


@main_bp.post("/book")
def create_book():
    book = services().books.register_book(json_body())
    return reply({"append new book": book.to_dict()}, 201)


@main_bp.get("/book/search")
def search_books():
    books = services().books.search_books(request.args.get("keyword", ""))
    return reply({"Book info": [b.to_dict() for b in books]})


@main_bp.put("/book/<int:book_id>")
def update_book(book_id):
    book = services().books.update_book(book_id, json_body())
    return reply({"Update Successfully": book.to_dict()})


@main_bp.delete("/book/<int:book_id>")
def delete_book(book_id):
    services().books.delete_book(book_id)
    return reply({"message": "Book deleted successfully"})


@main_bp.post("/<int:user_id>/checkout/<int:book_id>")
def checkout_book(user_id, book_id):
    book = services().library.checkout(user_id, book_id)
    return reply({"Checked out OK": book.to_dict()})


@main_bp.post("/<int:user_id>/return/<int:book_id>")
def return_book(user_id, book_id):
    book = services().library.return_book(user_id, book_id)
    return reply({"Returned OK": book.to_dict()})
