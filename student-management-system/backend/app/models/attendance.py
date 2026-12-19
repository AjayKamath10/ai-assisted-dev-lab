from sqlalchemy import CheckConstraint, UniqueConstraint

from app.extensions import db


class Attendance(db.Model):
    __tablename__ = "attendance"
    __table_args__ = (
        CheckConstraint(
            "status IN ('present', 'absent')",
            name="ck_attendance_status",
        ),
        UniqueConstraint("enrollment_id", "date", name="uq_attendance_enrollment_date"),
    )

    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(
        db.Integer,
        db.ForeignKey("enrollments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False)

    enrollment = db.relationship("Enrollment", back_populates="attendance")
