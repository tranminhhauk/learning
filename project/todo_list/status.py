def todo_to_dict(todo):
    return {
        "id": todo.id,
        "user_id": todo.user_id,
        "title": todo.title,
        "done": todo.done,
        "created_at": todo.created_at.isoformat(),
     }
def user_dict(user):
    return {"id": user.id, "name": user.name, "email": user.email}

def find_user():    
    return {"error": "User not found"}

def find_todos():
    return {"error": "Todo not found"}

def check_request():
    return {"error": "Request body is required"}

def error_page():
    return {"error": "page must be >= 1 and limit must be 1-100"}

def query_page(page, limit,total, todos):
    return {
        "page": page,
        "limit": limit,
        "total": total,
        "items": [todo_to_dict(t) for t in todos],
    }