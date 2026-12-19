from app.extensions import db


class Mark(db.Model):
    __tablename__ = "marks"
    __table_args__ = (
        db.CheckConstraint(
            "exam_type IN ('internal_1', 'internal_2', 'assignment', 'final')",
            name="ck_marks_exam_type",
        ),
        db.CheckConstraint(
            "max_marks >= 1 AND max_marks <= 100",
            name="ck_marks_max_marks",
        ),
        db.CheckConstraint(
            "obtained_marks >= 0 AND obtained_marks <= max_marks",
            name="ck_marks_obtained_marks",
        ),
        db.UniqueConstraint(
            "enrollment_id", "exam_type", name="uq_marks_enrollment_exam_type"
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    enrollment_id = db.Column(
        db.Integer,
        db.ForeignKey("enrollments.id", ondelete="CASCADE"),
        nullable=False,
    )
    exam_type = db.Column(db.String(15), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    obtained_marks = db.Column(db.Numeric(5, 2), nullable=False)

    enrollment = db.relationship("Enrollment", back_populates="marks")

    def __repr__(self) -> str:
        return (
            f"<Mark enrollment={self.enrollment_id} {self.exam_type} "
            f"{self.obtained_marks}/{self.max_marks}>"
        )
