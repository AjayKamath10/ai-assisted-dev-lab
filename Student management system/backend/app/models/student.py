from datetime import datetime, timezone

from app.extensions import db


class Student(db.Model):
    __tablename__ = "students"
    __table_args__ = (
        db.CheckConstraint(
            "gender IN ('male', 'female', 'other')",
            name="ck_students_gender",
        ),
        db.CheckConstraint(
            "semester >= 1 AND semester <= 8",
            name="ck_students_semester",
        ),
        db.CheckConstraint(
            "status IN ('active', 'inactive')",
            name="ck_students_status",
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True
    )
    roll_number = db.Column(db.String(15), nullable=False, unique=True, index=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    phone = db.Column(db.String(10), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=False, index=True
    )
    semester = db.Column(db.Integer, nullable=False)
    admission_year = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(10), nullable=False, default="active", index=True)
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
        "Enrollment", back_populates="student", cascade="all, delete-orphan"
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def __repr__(self) -> str:
        return f"<Student {self.roll_number} {self.full_name}>"
