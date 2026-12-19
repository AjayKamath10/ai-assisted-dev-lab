from decimal import Decimal


def grade_for_percentage(percentage):
    if percentage is None:
        return None, None
    if percentage >= 90:
        return "O", 10
    if percentage >= 80:
        return "A+", 9
    if percentage >= 70:
        return "A", 8
    if percentage >= 60:
        return "B+", 7
    if percentage >= 50:
        return "B", 6
    if percentage >= 40:
        return "C", 5
    return "F", 0


def calculate_marks(marks):
    if not marks:
        return None, None, None
    obtained = sum((mark.obtained_marks for mark in marks), Decimal("0"))
    maximum = sum(mark.max_marks for mark in marks)
    if maximum == 0:
        return None, None, None
    percentage = round(float(obtained / maximum * 100), 1)
    grade, points = grade_for_percentage(percentage)
    return percentage, grade, points
