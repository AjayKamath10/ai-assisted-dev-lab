from app.extensions import db


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    code = db.Column(db.String(10), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False)

    students = db.relationship("Student", back_populates="department")
    courses = db.relationship("Course", back_populates="department")

    def __repr__(self) -> str:
        return f"<Department {self.code}>"
