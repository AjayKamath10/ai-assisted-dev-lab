import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { getDepartments } from "../../api/departments.js";
import { createStudent, getStudent, updateStudent } from "../../api/students.js";
import { getErrorMessage } from "../../utils/errors.js";
import { validateStudent } from "../../utils/validators.js";
import "./StudentFormPage.css";

const EMPTY_VALUES = {
  roll_number: "",
  first_name: "",
  last_name: "",
  email: "",
  dob: "",
  gender: "",
  phone: "",
  address: "",
  department_id: "",
  semester: "",
  admission_year: String(new Date().getFullYear()),
};

function getAgeDate(yearsAgo) {
  const date = new Date();
  date.setFullYear(date.getFullYear() - yearsAgo);
  return date.toISOString().slice(0, 10);
}

export default function StudentFormPage() {
  const { studentId } = useParams();
  const navigate = useNavigate();
  const isEditing = Boolean(studentId);
  const [values, setValues] = useState(EMPTY_VALUES);
  const [departments, setDepartments] = useState([]);
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState("");
  const [departmentError, setDepartmentError] = useState("");
  const [temporaryPassword, setTemporaryPassword] = useState("");
  const [copyMessage, setCopyMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    const requests = [getDepartments()];
    if (isEditing) {
      requests.push(getStudent(studentId, controller.signal));
    }

    Promise.all(requests)
      .then(([departmentData, student]) => {
        setDepartments(departmentData);
        if (student) {
          setValues({
            roll_number: student.roll_number,
            first_name: student.first_name,
            last_name: student.last_name,
            email: student.email,
            dob: student.dob,
            gender: student.gender,
            phone: student.phone || "",
            address: student.address || "",
            department_id: String(student.department.id),
            semester: String(student.semester),
            admission_year: String(student.admission_year),
          });
        }
      })
      .catch((error) => {
        if (!controller.signal.aborted) {
          const message = getErrorMessage(error);
          if (isEditing) {
            setFormError(message);
          } else {
            setDepartmentError(message);
          }
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setIsLoading(false);
        }
      });

    return () => controller.abort();
  }, [isEditing, studentId]);

  function handleChange(event) {
    const { name, value } = event.target;
    const nextValues = { ...values, [name]: value };
    setValues(nextValues);
    if (errors[name]) {
      const nextErrors = validateStudent(nextValues, isEditing);
      setErrors((current) => ({ ...current, [name]: nextErrors[name] || "" }));
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError("");
    const validationErrors = validateStudent(values, isEditing);
    setErrors(validationErrors);
    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    const payload = {
      ...values,
      department_id: Number(values.department_id),
      semester: Number(values.semester),
      admission_year: Number(values.admission_year),
      phone: values.phone || null,
      address: values.address || null,
    };
    if (isEditing) {
      delete payload.roll_number;
    }

    setIsSubmitting(true);
    try {
      if (isEditing) {
        await updateStudent(studentId, payload);
        navigate(`/students/${studentId}`, {
          replace: true,
          state: { notice: "Student updated successfully" },
        });
      } else {
        const student = await createStudent(payload);
        setTemporaryPassword(student.temp_password);
      }
    } catch (error) {
      const details = error.response?.data?.error?.details;
      if (details && !details._schema) {
        setErrors((current) => ({ ...current, ...details }));
      } else {
        setFormError(getErrorMessage(error));
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleCopyPassword() {
    try {
      await navigator.clipboard.writeText(temporaryPassword);
      setCopyMessage("Temporary password copied.");
    } catch (error) {
      setCopyMessage(`Could not copy password: ${getErrorMessage(error)}`);
    }
  }

  function renderField(name, label, type = "text", options = {}) {
    const errorId = `${name}-error`;
    const isReadOnly = isEditing && name === "roll_number";
    return (
      <div className="student-form__field" key={name}>
        <label htmlFor={name}>{label}</label>
        <input
          id={name}
          name={name}
          type={type}
          value={values[name]}
          onChange={handleChange}
          readOnly={isReadOnly}
          required={!options.optional}
          maxLength={options.maxLength}
          min={options.min}
          max={options.max}
          aria-invalid={Boolean(errors[name])}
          aria-describedby={errors[name] ? errorId : undefined}
        />
        {errors[name] && (
          <p className="student-form__field-error" id={errorId}>
            {errors[name]}
          </p>
        )}
      </div>
    );
  }

  if (isLoading) {
    return <p className="page-status" role="status">Loading student form…</p>;
  }

  if (temporaryPassword) {
    return (
      <main className="page-shell">
        <section className="student-form__password" aria-labelledby="password-title">
          <h1 id="password-title">Student created</h1>
          <p>Shown only once. Copy and share this temporary password securely.</p>
          <label htmlFor="temporary-password">Temporary password</label>
          <input id="temporary-password" type="text" readOnly value={temporaryPassword} />
          <button type="button" onClick={handleCopyPassword}>Copy password</button>
          {copyMessage && <p role="status">{copyMessage}</p>}
          <div className="student-form__actions">
            <Link to="/students">Back to students</Link>
          </div>
        </section>
      </main>
    );
  }

  return (
    <main className="page-shell">
      <p><Link to={isEditing ? `/students/${studentId}` : "/students"}>← Back</Link></p>
      <h1>{isEditing ? "Edit student" : "Add student"}</h1>
      {formError && <p className="student-form__error" role="alert">{formError}</p>}
      {departmentError && (
        <p className="student-form__error" role="alert">
          Departments could not be loaded: {departmentError}
        </p>
      )}
      <form className="student-form" onSubmit={handleSubmit} noValidate>
        <div className="student-form__grid">
          {!isEditing && renderField("roll_number", "Roll number")}
          {isEditing && renderField("roll_number", "Roll number")}
          {renderField("first_name", "First name")}
          {renderField("last_name", "Last name")}
          {renderField("email", "Email", "email")}
          {renderField("dob", "Date of birth", "date", {
            min: getAgeDate(60),
            max: getAgeDate(16),
          })}
          <div className="student-form__field">
            <label htmlFor="gender">Gender</label>
            <select
              id="gender"
              name="gender"
              value={values.gender}
              onChange={handleChange}
              aria-invalid={Boolean(errors.gender)}
              aria-describedby={errors.gender ? "gender-error" : undefined}
              required
            >
              <option value="">Select gender</option>
              <option value="female">Female</option>
              <option value="male">Male</option>
              <option value="other">Other</option>
            </select>
            {errors.gender && <p className="student-form__field-error" id="gender-error">{errors.gender}</p>}
          </div>
          {renderField("phone", "Phone (optional)", "tel", { optional: true, maxLength: 10 })}
          <div className="student-form__field student-form__field--wide">
            <label htmlFor="address">Address (optional)</label>
            <textarea
              id="address"
              name="address"
              value={values.address}
              onChange={handleChange}
              maxLength={255}
              aria-invalid={Boolean(errors.address)}
              aria-describedby={errors.address ? "address-error" : undefined}
            />
            {errors.address && <p className="student-form__field-error" id="address-error">{errors.address}</p>}
          </div>
          <div className="student-form__field">
            <label htmlFor="department_id">Department</label>
            <select
              id="department_id"
              name="department_id"
              value={values.department_id}
              onChange={handleChange}
              aria-invalid={Boolean(errors.department_id)}
              aria-describedby={errors.department_id ? "department_id-error" : undefined}
              required
            >
              <option value="">Select department</option>
              {departments.map((department) => (
                <option key={department.id} value={department.id}>
                  {department.code} — {department.name}
                </option>
              ))}
            </select>
            {errors.department_id && (
              <p className="student-form__field-error" id="department_id-error">
                {errors.department_id}
              </p>
            )}
          </div>
          {renderField("semester", "Semester", "number", { min: 1, max: 8 })}
          {renderField("admission_year", "Admission year", "number", {
            min: 2000,
            max: new Date().getFullYear(),
          })}
        </div>
        <div className="student-form__actions">
          <button type="submit" disabled={isSubmitting || Boolean(departmentError)}>
            {isSubmitting ? "Saving…" : isEditing ? "Save changes" : "Create student"}
          </button>
          <Link to="/students">Cancel</Link>
        </div>
      </form>
    </main>
  );
}
