import enum
from database import Base
from decimal import Decimal
from typing import Optional
from datetime import date, datetime
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func
from sqlalchemy import Boolean, Integer, String, text, Date, Numeric, CheckConstraint, Index, Enum as SAEnum, Text, TIMESTAMP


class WorkModeEnum(enum.Enum):
    remote = "remote"
    hybrid = "hybrid"
    onsite = "onsite"


class SeniorityEnum(enum.Enum):
    intern = "intern"
    junior = "junior"
    mid = "mid"
    senior = "senior"
    lead = "lead"


class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(CITEXT, unique=True, nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(32))  # E.164 cabe
    location_city: Mapped[Optional[str]] = mapped_column(String(80))
    location_state: Mapped[Optional[str]] = mapped_column(String(80))
    location_country: Mapped[Optional[str]] = mapped_column(String(80))
    open_to_relocate: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false"), nullable=False)
    work_mode_pref: Mapped[WorkModeEnum] = mapped_column(
        SAEnum(WorkModeEnum, name="work_mode_enum"),
        nullable=False,
    )
    seniority_pref: Mapped[SeniorityEnum] = mapped_column(
        SAEnum(SeniorityEnum, name="seniority_enum"),
        nullable=False,
    )
    salary_expect_min: Mapped[Optional[Decimal]
                              ] = mapped_column(Numeric(12, 2))
    salary_expect_max: Mapped[Optional[Decimal]
                              ] = mapped_column(Numeric(12, 2))
    currency: Mapped[Optional[str]] = mapped_column(String(3))
    availability_dt: Mapped[Optional[date]] = mapped_column(Date)
    years_experience: Mapped[Optional[Decimal]] = mapped_column(Numeric(4, 1))
    profile_text: Mapped[Optional[str]] = mapped_column(Text)
    profile_embedding: Mapped[Optional[list[float]]] = mapped_column(
        Vector(1024))
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "(salary_expect_min IS NULL OR salary_expect_max IS NULL) OR (salary_expect_min <= salary_expect_max)",
            name="chk_salary_range"
        ),
        CheckConstraint(
            "currency IS NULL OR char_length(currency) = 3",
            name="chk_currency_len"
        ),
        CheckConstraint(
            "currency IS NULL OR currency = upper(currency)",
            name="chk_currency_upper"
        ),
        Index("idx_users_workmode", "work_mode_pref"),
        Index("idx_users_seniority", "seniority_pref"),
        Index(
            "idx_users_profile_hnsw",
            profile_embedding,
            postgresql_using="hnsw",
            postgresql_with={"m": "16", "ef_construction": "64"},
            postgresql_ops={"profile_embedding": "vector_cosine_ops"},
        ),
    )


class Opportunity(Base):
    __tablename__ = "opportunity"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(
        String(160), nullable=False, index=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(120))
    work_mode: Mapped[WorkModeEnum] = mapped_column(
        SAEnum(WorkModeEnum, name="work_mode_enum"), nullable=False
    )
    seniority: Mapped[SeniorityEnum] = mapped_column(
        SAEnum(SeniorityEnum, name="seniority_enum"), nullable=False
    )
    location_city: Mapped[Optional[str]] = mapped_column(String(80))
    location_state: Mapped[Optional[str]] = mapped_column(String(80))
    location_country: Mapped[Optional[str]] = mapped_column(String(80))
    rate_min: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2))
    rate_max: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2))
    currency: Mapped[Optional[str]] = mapped_column(String(3))
    description_text: Mapped[Optional[str]] = mapped_column(Text)
    description_embedding: Mapped[Optional[list[float]]] = mapped_column(
        Vector(1024))
    is_active: Mapped[bool] = mapped_column(
        Boolean, server_default=func.true(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=func.now(), server_onupdate=func.now(), nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "(rate_min IS NULL OR rate_max IS NULL) OR (rate_min <= rate_max)",
            name="chk_opportunity_rate_range",
        ),
        CheckConstraint(
            "currency IS NULL OR char_length(currency) = 3",
            name="chk_opportunity_currency_len",
        ),
        CheckConstraint(
            "currency IS NULL OR currency = upper(currency)",
            name="chk_opportunity_currency_upper",
        ),
        Index("idx_opps_workmode", "work_mode"),
        Index("idx_opps_seniority", "seniority"),
        Index(
            "idx_opps_desc_hnsw",
            description_embedding,
            postgresql_using="hnsw",
            postgresql_with={"m": "16", "ef_construction": "64"},
            postgresql_ops={"description_embedding": "vector_cosine_ops"},
        ),
    )
