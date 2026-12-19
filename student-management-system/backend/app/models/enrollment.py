from datetime import date

from sqlalchemy import UniqueConstraint

from app.extensions import db


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    __table_args__ = (
        UniqueConstraint("student_id", "course_id", name="uq_enrollments_student_course"),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    enrolled_on = db.Column(db.Date, nullable=False, default=date.today)

    student = db.relationship("Student", back_populates="enrollments")
    course = db.relationship("Course", back_populates="enrollments")
    attendance = db.relationship(
        "Attendance",
        back_populates="enrollment",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    marks = db.relationship(
        "Mark",
        back_populates="enrollment",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
