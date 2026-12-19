export const TOKEN_KEY = "sms_token";
export const SESSION_EXPIRED_KEY = "sms_session_expired";

export const ROLES = {
  ADMIN: "admin",
  STUDENT: "student",
};

export const LOW_ATTENDANCE_THRESHOLD = 75;

export const EXAM_TYPES = [
  { value: "internal_1", label: "Internal 1" },
  { value: "internal_2", label: "Internal 2" },
  { value: "assignment", label: "Assignment" },
  { value: "final", label: "Final Exam" },
];

export const SEMESTERS = [1, 2, 3, 4, 5, 6, 7, 8];

export const GENDERS = [
  { value: "female", label: "Female" },
  { value: "male", label: "Male" },
  { value: "other", label: "Other" },
];

export const STUDENT_STATUSES = [
  { value: "active", label: "Active" },
  { value: "inactive", label: "Inactive" },
];

export const GRADE_VARIANTS = {
  O: "success",
  "A+": "success",
  A: "primary",
  "B+": "primary",
  B: "warning",
  C: "warning",
  F: "danger",
};
