from datetime import date

from app.extensions import db


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    __table_args__ = (
        db.UniqueConstraint(
            "student_id", "course_id", name="uq_enrollment_student_course"
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    enrolled_on = db.Column(db.Date, nullable=False, default=date.today)

    student = db.relationship("Student", back_populates="enrollments")
    course = db.relationship("Course", back_populates="enrollments")
    attendance_records = db.relationship(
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

    def __repr__(self) -> str:
        return f"<Enrollment {self.id} student={self.student_id} course={self.course_id}>"
