from sqlmodel import SQLModel, Field
from sqlalchemy import false


class FeatureFlag(SQLModel, table=True):
    __tablename__ = "feature_flag"

    name: str = Field(primary_key=True, description="What the code calls the feature")
    enabled: bool = Field(
        default=False,
        sa_column_kwargs={"server_default": false()},
        description="Whether the feature is switched on",
    )
