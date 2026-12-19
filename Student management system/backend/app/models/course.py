from app.extensions import db


class Course(db.Model):
    __tablename__ = "courses"
    __table_args__ = (
        db.CheckConstraint(
            "credits >= 1 AND credits <= 6",
            name="ck_courses_credits",
        ),
        db.CheckConstraint(
            "semester >= 1 AND semester <= 8",
            name="ck_courses_semester",
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    code = db.Column(db.String(10), nullable=False, unique=True)
    title = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(500), nullable=True)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=False
    )

    department = db.relationship("Department", back_populates="courses")
    enrollments = db.relationship(
        "Enrollment", back_populates="course", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Course {self.code} {self.title}>"
