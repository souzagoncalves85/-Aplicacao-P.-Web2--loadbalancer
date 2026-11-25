 
from flask import Blueprint

from ..models import User

users_bp = Blueprint("users", __name__)


@users_bp.get("/users")
def list_users():
    users = User.query.order_by(User.id).all()
    return [
        {"id": user.id, "name": user.name, "email": user.email}
        for user in users
    ]