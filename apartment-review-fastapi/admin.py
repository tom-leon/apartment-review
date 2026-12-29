"""The admin page at /admin: lists of reviews, users and apartments, for admins only."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import UUID

from fastapi import FastAPI
from markupsafe import Markup, escape
from pydantic import ValidationError
from sqladmin import Admin, ModelView, expose
from sqladmin.authentication import AuthenticationBackend
from sqladmin.pagination import Pagination
from sqlalchemy import Boolean, DateTime, Integer, delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker
from sqlmodel import SQLModel
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response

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


def every_column(model: type, *first: str) -> list[str]:
    """Every column of the table: the named ones first, the ID last."""
    names = [column.name for column in model.__table__.columns]
    rest = [name for name in names if name not in first]
    return [*first, *sorted(rest, key=lambda name: name == "uid")]


def _form(action: str, inside: str, ask: str = "") -> Markup:
    confirm = f" onsubmit=\"return confirm('{escape(ask)}')\"" if ask else ""
    return Markup(
        f'<form method="post" action="{escape(action)}"{confirm}>{inside}</form>'
    )


def _switch(name: str, on: bool, yes: str = "true", no: str = "false") -> str:
    """An on/off switch. The hidden box is what gets sent when it is off."""
    checked = " checked" if on else ""
    return (
        f'<input type="hidden" name="{name}" value="{no}">'
        '<label class="form-check form-switch m-0">'
        f'<input class="form-check-input" type="checkbox" name="{name}" value="{yes}"'
        f'{checked} onchange="this.form.requestSubmit()"></label>'
    )


def _not_saved(why: str) -> HTMLResponse:
    """Says why nothing was saved, then goes back to the list."""
    message = json.dumps(f"Not saved: {why}").replace("<", "\\u003c")
    return HTMLResponse(
        f"<script>alert({message}); location.replace(document.referrer)</script>",
        status_code=400,
    )


class PlainList(ModelView):
    """A plain table: every change is made right in its row, with no edit pages."""

    list_template = "admin_list.html"
    page_size = 100
    can_create = False
    can_edit = False
    can_delete = False
    can_view_details = False
    can_export = False
    long_text: list[str] = []
    ask_before_delete = "Delete this for good?"

    def is_locked(self, name: str) -> bool:
        """IDs are shown but not edited: rows find each other by them."""
        column = self.model.__table__.columns[name]
        return column.primary_key or bool(column.foreign_keys) or name == "google_sub"

    def key(self, row: SQLModel) -> str:
        return str(row.name if isinstance(row, FeatureFlag) else row.uid)

    def find(self, db: Session, request: Request) -> SQLModel | None:
        key = request.path_params["key"]
        return db.get(self.model, key if self.model is FeatureFlag else UUID(key))

    def cell(self, row: SQLModel, name: str, request: Request) -> Markup | str:
        """What a row shows in one column: a box to type in, a switch, or an ID."""
        value = getattr(row, name)
        if self.is_locked(name):
            return "" if value is None else str(value)
        return _form(f"save/{self.key(row)}", self.box(name, value))

    def box(self, name: str, value: Any) -> str:
        kind = self.model.__table__.columns[name].type
        if isinstance(kind, Boolean):
            return _switch(name, value)
        shown = "" if value is None else value
        attributes = f'class="form-control" name="{name}"'
        attributes += ' onchange="this.form.requestSubmit()"'
        if name in self.long_text:
            return f'<textarea {attributes} rows="3">{escape(shown)}</textarea>'
        if isinstance(kind, DateTime):
            shown = value.isoformat(timespec="seconds")
            attributes += ' type="datetime-local" step="1"'
        elif isinstance(kind, Integer):
            attributes += ' type="number"'
        else:
            attributes += f' type="text" size="{max(8, len(shown))}"'
        return f'<input {attributes} value="{escape(shown)}">'

    def delete_button(self, row: SQLModel) -> Markup:
        return _form(
            f"remove/{self.key(row)}",
            '<button class="btn btn-outline-danger">Delete</button>',
            ask=self.ask_before_delete,
        )

    def before_delete(self, db: Session, row: SQLModel) -> None:
        """Deals with the rows that point at this one."""

    def back(self, request: Request) -> RedirectResponse:
        """Back to the list the click came from, keeping its search and sort."""
        page = request.headers.get("referer") or request.url_for(
            "admin:list", identity=self.identity
        )
        return RedirectResponse(page, status_code=303)

    @expose("/save/{key}", methods=["POST"])
    async def save(self, request: Request) -> Response:
        columns = self.model.__table__.columns
        # An emptied box is saved as "nothing here".
        changes = {
            name: value or None
            for name, value in (await request.form()).items()
            if name in columns and not self.is_locked(name)
        }
        with self.session_maker() as db:
            row = self.find(db, request)
            if row is None:
                return self.back(request)
            if "updated_at" in columns:
                changes = {"updated_at": datetime.utcnow(), **changes}
            try:
                checked = self.model.model_validate({**row.model_dump(), **changes})
                for name in changes:
                    setattr(row, name, getattr(checked, name))
                db.commit()
            except ValidationError as error:
                first = error.errors()[0]
                return _not_saved(f"{first['loc'][0]}: {first['msg']}")
            except IntegrityError:
                return _not_saved("another row already has this value")
        return self.back(request)

    @expose("/remove/{key}", methods=["POST"])
    async def remove(self, request: Request) -> Response:
        with self.session_maker() as db:
            row = self.find(db, request)
            if row is not None:
                self.before_delete(db, row)
                db.delete(row)
                db.commit()
        return self.back(request)


LABELS = {
    "uid": "ID",
    "created_at": "added (UTC)",
    "updated_at": "last updated (UTC)",
}


class ReviewAdmin(PlainList, model=Review):
    column_list = every_column(
        Review, "apartment_uid", "user_uid", "status", "content", "unit_number"
    )
    column_labels = {
        **LABELS,
        "apartment_uid": "apartment",
        "user_uid": "writer",
        "status": "shown",
        "content": "words",
        "unit_number": "unit",
        "landlord_rating": "landlord",
        "location_rating": "location",
        "condition_rating": "condition",
        "quietness_rating": "quietness",
        "show_post_date": "date shared",
        "created_at": "posted (UTC)",
    }
    column_default_sort = (Review.created_at, True)
    column_searchable_list = [Review.content]
    long_text = ["content"]
    ask_before_delete = "Delete this review for good?"

    async def list(self, request: Request) -> Pagination:
        """The rows, plus the addresses and people their IDs stand for."""
        page = await super().list(request)
        apartments = {review.apartment_uid for review in page.rows}
        writers = {review.user_uid for review in page.rows}
        with self.session_maker() as db:
            places = db.scalars(select(Apartment).where(Apartment.uid.in_(apartments)))
            people = db.scalars(select(User).where(User.uid.in_(writers)))
            request.state.names = {
                **{place.uid: place.display_name for place in places},
                **{person.uid: f"{person.name}, {person.email}" for person in people},
            }
        return page

    def cell(self, row: Review, name: str, request: Request) -> Markup | str:
        if name == "user_uid" and row.user_uid is None:
            return "Posted without signing in"
        if name in ("apartment_uid", "user_uid"):
            uid = getattr(row, name)
            return Markup(
                '<div class="address">{}</div><div class="text-muted small">{}</div>'
            ).format(request.state.names.get(uid, ""), uid)
        return super().cell(row, name, request)

    def box(self, name: str, value: Any) -> str:
        if name == "status":
            switch = _switch(name, value == "published", "published", "rejected")
            return switch + ("waiting for a check" if value == "pending" else "")
        return super().box(name, value)


class UserAdmin(PlainList, model=User):
    column_list = every_column(User, "name", "email", "is_admin")
    column_labels = {
        **LABELS,
        "is_admin": "admin",
        "created_at": "joined (UTC)",
        "google_sub": "Google account ID",
    }
    column_searchable_list = [User.name, User.email]
    ask_before_delete = "Delete this person for good? Their reviews stay on the site."

    def before_delete(self, db: Session, row: User) -> None:
        db.execute(
            update(Review).where(Review.user_uid == row.uid).values(user_uid=None)
        )


class ApartmentAdmin(PlainList, model=Apartment):
    column_list = every_column(Apartment, "display_name")
    column_labels = {
        **LABELS,
        "display_name": "address",
        "slug": "page address",
    }
    column_searchable_list = [Apartment.display_name]
    long_text = ["display_name"]
    ask_before_delete = "Delete this apartment and all its reviews for good?"

    def before_delete(self, db: Session, row: Apartment) -> None:
        db.execute(delete(Review).where(Review.apartment_uid == row.uid))


class FeatureFlagAdmin(PlainList, model=FeatureFlag):
    column_list = every_column(FeatureFlag)
    column_labels = {"enabled": "on"}
    ask_before_delete = (
        "Delete this switch for good? The feature goes off, "
        "and this page cannot bring the switch back."
    )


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
