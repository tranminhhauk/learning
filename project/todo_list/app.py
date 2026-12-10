from flask import Flask, request
from models import db, User, Todo
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from status import *
import os 

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL","postgresql+psycopg://postgres:postgres@localhost:5432/todo_db")
app.config["SQLALCHEMY_ECHO"] = os.environ.get("SQL_ECHO","0") == "1"

db.init_app(app)

with app.app_context():
    db.create_all()

@app.get("/check")
def check():
    return {"status": "ok"}

@app.get("/users/<int:user_id>")
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return {"error": "User not found"}, 404
    return user_dict(user)


@app.post("/users")
def created_users():
    data = request.get_json(silent=True)
    if not data or not data.get("name") or not data.get("email"):
        return {"error": "name and email are required"}, 400
    user = User(name = data["name"], email=data["email"])
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "Email already exists"}, 409
    return user_dict(user), 201


@app.post("/users/<int:user_id>/todos")
def create_todo(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return find_user(), 404

    data = request.get_json(silent=True)
    if not data or not data.get("title"):
        return check_request(), 400
    todo = Todo(user_id=user_id, title=data["title"])
    db.session.add(todo)
    db.session.commit()
    return todo_to_dict(todo), 201

@app.get("/users/<int:user_id>/todos")
def list_todos(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return find_user(), 404
        
    done = request.args.get("done")
    limit = request.args.get("limit", default=10, type=int)
    page = request.args.get("page", default=1, type=int)

    if page < 1 or limit < 1 or limit >100:
        return error_page(), 400
    
    query = select(Todo).where(Todo.user_id == user_id)
    if done == "true":
        query = query.where(Todo.done.is_(True))
    elif done == "false":
        query = query.where(Todo.done.is_(False))
    elif done is not None:
        return 400

    total_query = select(func.count()).select_from(query.subquery())
    total = db.session.scalar(total_query)

    query = query.order_by(Todo.created_at.desc(), Todo.id.desc())
    query = query.limit(limit).offset((page - 1) * limit)

    todos = db.session.scalars(query).all()
    return query_page(page, limit, total, todos)

@app.patch("/todos/<int:todo_id>")
def update_todo(todo_id):
    data = request.get_json(silent=True)
    if not data:
        return check_request(), 400
    if "done" in data and not isinstance(data["done"], bool):
        return {"error": "done must be true or false"}, 400

    todo = db.session.get(Todo, todo_id)
    if todo is None:
        return find_user(), 404

    if "title" in data:
        todo.title = data["title"]
    if "done" in data:
        todo.done = data["done"]

    db.session.commit()
    return todo_to_dict(todo)


@app.delete("/todos/<int:todo_id>")
def delete_todo(todo_id):
    todo = db.session.get(Todo, todo_id)
    if todo is None:
        return find_todos(), 404
    db.session.delete(todo)
    db.session.commit()
    return "", 204




if __name__  == "__main__":

    app.run(debug= True)