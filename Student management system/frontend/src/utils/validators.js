const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const ROLL_REGEX = /^[A-Z0-9]{6,15}$/;
const NAME_REGEX = /^[A-Za-z\s\-'.]{1,50}$/;
const PHONE_REGEX = /^[6-9]\d{9}$/;
const COURSE_CODE_REGEX = /^[A-Za-z]{2,4}\d{3}$/;
const PASSWORD_LETTER = /[A-Za-z]/;
const PASSWORD_NUMBER = /\d/;

export function validateEmail(value) {
  const trimmed = String(value ?? "").trim();
  if (!trimmed || trimmed.length > 120 || !EMAIL_REGEX.test(trimmed)) {
    return "Enter a valid email address";
  }
  return "";
}

export function validateNewPassword(value) {
  const str = String(value ?? "");
  if (str.length < 8 || !PASSWORD_LETTER.test(str) || !PASSWORD_NUMBER.test(str)) {
    return "Password must be 8+ characters with a letter and a number";
  }
  return "";
}

export function validateRollNumber(value) {
  const trimmed = String(value ?? "").trim();
  if (!ROLL_REGEX.test(trimmed)) {
    return "Roll number must be 6-15 characters (A-Z, 0-9)";
  }
  return "";
}

export function validateName(value) {
  const trimmed = String(value ?? "").trim();
  if (!trimmed || trimmed.length > 50 || !NAME_REGEX.test(trimmed)) {
    return "Enter a valid name";
  }
  return "";
}

export function validateDob(value) {
  if (!value) {
    return "Date of birth must give an age between 16 and 60";
  }
  const parts = String(value).split("-");
  if (parts.length !== 3) {
    return "Date of birth must give an age between 16 and 60";
  }
  const year = Number(parts[0]);
  const month = Number(parts[1]) - 1;
  const day = Number(parts[2]);
  const dob = new Date(year, month, day);
  if (
    Number.isNaN(dob.getTime()) ||
    dob.getFullYear() !== year ||
    dob.getMonth() !== month ||
    dob.getDate() !== day
  ) {
    return "Date of birth must give an age between 16 and 60";
  }
  const today = new Date();
  let age = today.getFullYear() - dob.getFullYear();
  const monthDiff = today.getMonth() - dob.getMonth();
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
    age -= 1;
  }
  if (age < 16 || age > 60) {
    return "Date of birth must give an age between 16 and 60";
  }
  return "";
}

export function validateGender(value) {
  if (!["male", "female", "other"].includes(value)) {
    return "Select a gender";
  }
  return "";
}

export function validatePhone(value) {
  const trimmed = String(value ?? "").trim();
  if (!trimmed) return "";
  if (!PHONE_REGEX.test(trimmed)) {
    return "Enter a 10-digit mobile number";
  }
  return "";
}

export function validateAddress(value) {
  const str = String(value ?? "");
  if (str.length > 255) {
    return "Address is too long";
  }
  return "";
}

export function validateDepartmentId(value) {
  if (!value || Number.isNaN(Number(value)) || Number(value) <= 0) {
    return "Select a department";
  }
  return "";
}

export function validateSemester(value) {
  const num = Number(value);
  if (!Number.isInteger(num) || num < 1 || num > 8) {
    return "Semester must be between 1 and 8";
  }
  return "";
}

export function validateAdmissionYear(value) {
  const num = Number(value);
  const currentYear = new Date().getFullYear();
  if (!Number.isInteger(num) || num < 2000 || num > currentYear) {
    return "Enter a valid admission year";
  }
  return "";
}

export function validateCourseCode(value) {
  const trimmed = String(value ?? "").trim();
  if (!COURSE_CODE_REGEX.test(trimmed)) {
    return "Code looks like CS301";
  }
  return "";
}

export function validateCourseTitle(value) {
  const trimmed = String(value ?? "").trim();
  if (trimmed.length < 3 || trimmed.length > 100) {
    return "Title must be 3-100 characters";
  }
  return "";
}

export function validateCredits(value) {
  const num = Number(value);
  if (!Number.isInteger(num) || num < 1 || num > 6) {
    return "Credits must be between 1 and 6";
  }
  return "";
}

export function validateMaxMarks(value) {
  const num = Number(value);
  if (!Number.isInteger(num) || num < 1 || num > 100) {
    return "Max marks must be 1-100";
  }
  return "";
}

export function validateObtainedMarks(value, maxMarks) {
  if (value === "" || value === null || value === undefined) {
    return `Marks must be between 0 and ${maxMarks}`;
  }
  const num = Number(value);
  if (Number.isNaN(num) || num < 0 || num > Number(maxMarks)) {
    return `Marks must be between 0 and ${maxMarks}`;
  }
  return "";
}
