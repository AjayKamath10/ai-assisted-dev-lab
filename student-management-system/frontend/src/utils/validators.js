function isValidName(value) {
  return /^[A-Za-z][A-Za-z .'-]{0,49}$/.test(value.trim());
}

function isValidDateOfBirth(value) {
  if (!value) {
    return false;
  }
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) {
    return false;
  }
  const today = new Date();
  let age = today.getFullYear() - date.getFullYear();
  const beforeBirthday =
    today.getMonth() < date.getMonth() ||
    (today.getMonth() === date.getMonth() && today.getDate() < date.getDate());
  if (beforeBirthday) {
    age -= 1;
  }
  return age >= 16 && age <= 60;
}

export function validateStudent(values, isEditing = false) {
  const errors = {};
  const nameFields = ["first_name", "last_name"];

  if (!isEditing && !/^[A-Z0-9]{6,15}$/.test(values.roll_number)) {
    errors.roll_number = "Roll number must be 6-15 characters (A-Z, 0-9)";
  }
  nameFields.forEach((field) => {
    if (!isValidName(values[field] || "")) {
      errors[field] = "Enter a valid name";
    }
  });
  if (
    !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(values.email || "") ||
    values.email.length > 120
  ) {
    errors.email = "Enter a valid email address";
  }
  if (!isValidDateOfBirth(values.dob)) {
    errors.dob = "Date of birth must give an age between 16 and 60";
  }
  if (!["male", "female", "other"].includes(values.gender)) {
    errors.gender = "Select a gender";
  }
  if (values.phone && !/^[6-9][0-9]{9}$/.test(values.phone)) {
    errors.phone = "Enter a 10-digit mobile number";
  }
  if ((values.address || "").length > 255) {
    errors.address = "Address is too long";
  }
  if (!values.department_id) {
    errors.department_id = "Select a department";
  }
  if (!/^[1-8]$/.test(String(values.semester))) {
    errors.semester = "Semester must be between 1 and 8";
  }
  const currentYear = new Date().getFullYear();
  if (
    !/^\d{4}$/.test(String(values.admission_year)) ||
    Number(values.admission_year) < 2000 ||
    Number(values.admission_year) > currentYear
  ) {
    errors.admission_year = "Enter a valid admission year";
  }
  return errors;
}
