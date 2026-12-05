"""The admin page at /admin: lists of reviews, users and apartments, for admins only."""

from uuid import UUID

from fastapi import FastAPI
from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from sqlalchemy.orm import sessionmaker
from starlette.requests import Request
from starlette.responses import Response

from config import admin_without_sign_in
from models import Apartment, FeatureFlag, Review, User


class AdminsOnly(AuthenticationBackend):
    """Lets in whoever is signed in on the site and marked as an admin."""

    def __init__(self, session_maker: sessionmaker) -> None:
        # No middleware of its own: main.py already reads the session cookie.
        self.middlewares = []
        self.session_maker = session_maker

    async def authenticate(self, request: Request) -> Response | bool:
        if admin_without_sign_in:
            return True
        user_uid = request.session.get("user_uid")
        with self.session_maker() as db:
            user = db.get(User, UUID(user_uid)) if user_uid else None
        if user is None or not user.is_admin:
            return Response("Admins only", status_code=403)
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True


class ReviewAdmin(ModelView, model=Review):
    column_list = [
        Review.created_at,
        Review.status,
        Review.content,
        Review.unit_number,
    ]
    column_default_sort = (Review.created_at, True)
    column_searchable_list = [Review.content]
    form_columns = [Review.status, Review.content]
    can_create = False


class UserAdmin(ModelView, model=User):
    column_list = [User.name, User.email, User.is_admin, User.created_at]
    column_searchable_list = [User.name, User.email]
    can_create = False
    can_edit = False
    can_delete = False


class ApartmentAdmin(ModelView, model=Apartment):
    column_list = [Apartment.display_name, Apartment.created_at]
    column_searchable_list = [Apartment.display_name]
    can_create = False
    can_edit = False
    can_delete = False


class FeatureFlagAdmin(ModelView, model=FeatureFlag):
    column_list = [FeatureFlag.name, FeatureFlag.enabled]
    form_columns = [FeatureFlag.enabled]
    can_create = False
    can_delete = False


def add_admin(app: FastAPI, session_maker: sessionmaker) -> Admin:
    admin = Admin(
        app,
        session_maker=session_maker,
        authentication_backend=AdminsOnly(session_maker),
    )
    admin.add_view(ReviewAdmin)
    admin.add_view(UserAdmin)
    admin.add_view(ApartmentAdmin)
    admin.add_view(FeatureFlagAdmin)
    return admin
