from datetime import datetime, timezone

from sqlalchemy import CheckConstraint

from app.extensions import db


class Student(db.Model):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint(
            "gender IN ('male', 'female', 'other')",
            name="ck_students_gender",
        ),
        CheckConstraint("semester BETWEEN 1 AND 8", name="ck_students_semester"),
        CheckConstraint(
            "status IN ('active', 'inactive')",
            name="ck_students_status",
        ),
        db.Index("ix_students_status", "status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    roll_number = db.Column(db.String(15), nullable=False, unique=True, index=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    phone = db.Column(db.String(10))
    address = db.Column(db.String(255))
    department_id = db.Column(
        db.Integer,
        db.ForeignKey("departments.id"),
        nullable=False,
        index=True,
    )
    semester = db.Column(db.Integer, nullable=False)
    admission_year = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(10), nullable=False, default="active")
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = db.relationship("User", back_populates="student")
    department = db.relationship("Department", back_populates="students")
    enrollments = db.relationship(
        "Enrollment",
        back_populates="student",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
