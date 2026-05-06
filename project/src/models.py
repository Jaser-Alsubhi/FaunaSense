from __future__ import annotations

from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    # Store hashed password only, never plain text
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    # Store TOTP secret used for authenticator app setup
    mfa_secret: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Track whether MFA setup has been completed
    mfa_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    encounters: Mapped[list["Encounter"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class Rescue(Base):
    __tablename__ = "rescues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    coverage_radius: Mapped[float] = mapped_column(Float, nullable=False)

    encounter_links: Mapped[list["EncounterRescue"]] = relationship(
        back_populates="rescue",
        cascade="all, delete-orphan",
    )


class Encounter(Base):
    __tablename__ = "encounters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    image_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User | None"] = relationship(back_populates="encounters")

    predictions: Mapped[list["Prediction"]] = relationship(
        back_populates="encounter",
        cascade="all, delete-orphan",
    )

    analysis: Mapped["AnalysisResult | None"] = relationship(
        back_populates="encounter",
        uselist=False,
        cascade="all, delete-orphan",
    )

    rescue_links: Mapped[list["EncounterRescue"]] = relationship(
        back_populates="encounter",
        cascade="all, delete-orphan",
    )


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.id"), nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    species_name: Mapped[str] = mapped_column(String(255), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)

    encounter: Mapped["Encounter"] = relationship(back_populates="predictions")


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    encounter_id: Mapped[int] = mapped_column(
        ForeignKey("encounters.id"),
        primary_key=True,
    )

    anomaly_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    anomaly_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    spatial_status: Mapped[str | None] = mapped_column(String(64), nullable=True)
    gbif_density: Mapped[float | None] = mapped_column(Float, nullable=True)
    unusualness_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    decision_label: Mapped[str | None] = mapped_column(String(64), nullable=True)
    decision_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    encounter: Mapped["Encounter"] = relationship(back_populates="analysis")


class EncounterRescue(Base):
    __tablename__ = "encounter_rescues"

    encounter_id: Mapped[int] = mapped_column(
        ForeignKey("encounters.id"),
        primary_key=True,
    )
    rescue_id: Mapped[int] = mapped_column(
        ForeignKey("rescues.id"),
        primary_key=True,
    )
    distance_km: Mapped[float] = mapped_column(Float, nullable=False)

    encounter: Mapped["Encounter"] = relationship(back_populates="rescue_links")
    rescue: Mapped["Rescue"] = relationship(back_populates="encounter_links")