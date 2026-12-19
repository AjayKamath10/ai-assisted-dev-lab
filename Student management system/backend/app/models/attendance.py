from app.extensions import db


class Attendance(db.Model):
    __tablename__ = "attendance"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('present', 'absent')",
            name="ck_attendance_status",
        ),
        db.UniqueConstraint(
            "enrollment_id", "date", name="uq_attendance_enrollment_date"
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    enrollment_id = db.Column(
        db.Integer,
        db.ForeignKey("enrollments.id", ondelete="CASCADE"),
        nullable=False,
    )
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False)

    enrollment = db.relationship("Enrollment", back_populates="attendance_records")

    def __repr__(self) -> str:
        return f"<Attendance enrollment={self.enrollment_id} date={self.date} {self.status}>"
