"""The admin page at /admin: lists of reviews, users and apartments, for admins only."""

from datetime import datetime
from pathlib import Path
from uuid import UUID

from fastapi import FastAPI
from markupsafe import Markup, escape
from sqladmin import Admin, ModelView, expose
from sqladmin.authentication import AuthenticationBackend
from sqlalchemy.orm import sessionmaker
from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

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


class PlainList(ModelView):
    """A plain table: every change is made right in its row, with no edit pages."""

    list_template = "admin_list.html"
    can_create = False
    can_edit = False
    can_delete = False
    can_view_details = False
    can_export = False
    column_type_formatters = {
        **ModelView.column_type_formatters,
        datetime: lambda moment: moment.strftime("%-d %b %Y"),
    }

    def back(self, request: Request) -> RedirectResponse:
        """Back to the list the click came from, keeping its search and sort."""
        page = request.headers.get("referer") or request.url_for(
            "admin:list", identity=self.identity
        )
        return RedirectResponse(page, status_code=303)


def _form(action: str, inside: str, ask: str = "") -> Markup:
    confirm = f" onsubmit=\"return confirm('{ask}')\"" if ask else ""
    return Markup(
        f'<form method="post" action="{escape(action)}"{confirm}>{inside}</form>'
    )


def _switch(action: str, on: bool) -> Markup:
    """An on/off switch that saves with one click."""
    checked = " checked" if on else ""
    return _form(
        action,
        '<label class="form-check form-switch m-0">'
        f'<input class="form-check-input" type="checkbox"{checked}'
        ' onchange="this.form.submit()"></label>',
    )


class ReviewAdmin(PlainList, model=Review):
    column_list = [
        Review.created_at,
        Review.status,
        Review.content,
        Review.unit_number,
        Review.uid,
    ]
    column_labels = {
        Review.created_at: "posted",
        Review.status: "shown",
        Review.content: "words",
        Review.unit_number: "unit",
        Review.uid: "",
    }
    column_default_sort = (Review.created_at, True)
    column_searchable_list = [Review.content]
    column_formatters = {
        Review.status: lambda r, _: _switch(f"flip/{r.uid}", r.status == "published"),
        # The words are a text box: click, type, click away and they are saved.
        Review.content: lambda r, _: _form(
            f"save/{r.uid}",
            '<textarea class="form-control" name="content" rows="3" cols="60"'
            f' onchange="this.form.submit()">{escape(r.content or "")}</textarea>',
        ),
        Review.uid: lambda r, _: _form(
            f"remove/{r.uid}",
            '<button class="btn btn-outline-danger">Delete</button>',
            ask="Delete this review for good?",
        ),
    }

    @expose("/flip/{uid}", methods=["POST"])
    async def flip(self, request: Request) -> RedirectResponse:
        with self.session_maker() as db:
            review = db.get(Review, UUID(request.path_params["uid"]))
            if review is not None:
                shown = review.status == "published"
                review.status = "rejected" if shown else "published"
                db.commit()
        return self.back(request)

    @expose("/save/{uid}", methods=["POST"])
    async def save(self, request: Request) -> RedirectResponse:
        words = (await request.form()).get("content")
        with self.session_maker() as db:
            review = db.get(Review, UUID(request.path_params["uid"]))
            if review is not None and isinstance(words, str):
                review.content = words
                db.commit()
        return self.back(request)

    @expose("/remove/{uid}", methods=["POST"])
    async def remove(self, request: Request) -> RedirectResponse:
        with self.session_maker() as db:
            review = db.get(Review, UUID(request.path_params["uid"]))
            if review is not None:
                db.delete(review)
                db.commit()
        return self.back(request)


class UserAdmin(PlainList, model=User):
    column_list = [User.name, User.email, User.is_admin, User.created_at]
    column_labels = {User.is_admin: "admin", User.created_at: "joined"}
    column_searchable_list = [User.name, User.email]
    column_formatters = {
        User.is_admin: lambda u, _: _switch(f"flip/{u.uid}", u.is_admin),
    }

    @expose("/flip/{uid}", methods=["POST"])
    async def flip(self, request: Request) -> RedirectResponse:
        with self.session_maker() as db:
            user = db.get(User, UUID(request.path_params["uid"]))
            if user is not None:
                user.is_admin = not user.is_admin
                db.commit()
        return self.back(request)


class ApartmentAdmin(PlainList, model=Apartment):
    column_list = [Apartment.display_name, Apartment.created_at]
    column_labels = {Apartment.display_name: "address", Apartment.created_at: "added"}
    column_searchable_list = [Apartment.display_name]


class FeatureFlagAdmin(PlainList, model=FeatureFlag):
    column_list = [FeatureFlag.name, FeatureFlag.enabled]
    column_labels = {FeatureFlag.enabled: "on"}
    column_formatters = {
        FeatureFlag.enabled: lambda f, _: _switch(f"flip/{f.name}", f.enabled),
    }

    @expose("/flip/{name}", methods=["POST"])
    async def flip(self, request: Request) -> RedirectResponse:
        with self.session_maker() as db:
            flag = db.get(FeatureFlag, request.path_params["name"])
            if flag is not None:
                flag.enabled = not flag.enabled
                db.commit()
        return self.back(request)


def add_admin(app: FastAPI, session_maker: sessionmaker) -> Admin:
    admin = Admin(
        app,
        session_maker=session_maker,
        authentication_backend=AdminsOnly(session_maker),
        templates_dir=str(Path(__file__).parent / "templates"),
    )
    admin.add_view(ReviewAdmin)
    admin.add_view(UserAdmin)
    admin.add_view(ApartmentAdmin)
    admin.add_view(FeatureFlagAdmin)
    return admin
