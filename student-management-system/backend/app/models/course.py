from sqlalchemy import CheckConstraint

from app.extensions import db


class Course(db.Model):
    __tablename__ = "courses"
    __table_args__ = (
        CheckConstraint("credits BETWEEN 1 AND 6", name="ck_courses_credits"),
        CheckConstraint("semester BETWEEN 1 AND 8", name="ck_courses_semester"),
    )

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), nullable=False, unique=True)
    title = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(500))
    department_id = db.Column(
        db.Integer,
        db.ForeignKey("departments.id"),
        nullable=False,
        index=True,
    )

    department = db.relationship("Department", back_populates="courses")
    enrollments = db.relationship(
        "Enrollment",
        back_populates="course",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
