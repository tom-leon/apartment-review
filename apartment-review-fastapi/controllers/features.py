from returns.result import safe
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from models import FeatureFlag


@safe(exceptions=(SQLAlchemyError,))
def switched_on_features(db: Session) -> list[str]:
    """Names of the features an admin has switched on."""
    return list(
        db.scalars(select(FeatureFlag.name).where(FeatureFlag.enabled.is_(True)))
    )
