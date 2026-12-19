import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { createCourse, getCourse, updateCourse } from "../../api/courses.js";
import { getDepartments } from "../../api/departments.js";
import { getErrorMessage } from "../../utils/errors.js";
import "./CourseFormPage.css";

const EMPTY_VALUES = {
  code: "",
  title: "",
  credits: "3",
  department_id: "",
  semester: "1",
  description: "",
};

function validate(values, isEditing) {
  const errors = {};
  if (!isEditing && !/^[A-Za-z]{2,4}[0-9]{3}$/.test(values.code)) {
    errors.code = "Code looks like CS301";
  }
  if (values.title.trim().length < 3 || values.title.trim().length > 100) {
    errors.title = "Title must be 3-100 characters";
  }
  if (!/^[1-6]$/.test(String(values.credits))) {
    errors.credits = "Credits must be between 1 and 6";
  }
  if (!values.department_id) {
    errors.department_id = "Select a department";
  }
  if (!/^[1-8]$/.test(String(values.semester))) {
    errors.semester = "Semester must be between 1 and 8";
  }
  return errors;
}

export default function CourseFormPage() {
  const { courseId } = useParams();
  const navigate = useNavigate();
  const isEditing = Boolean(courseId);
  const [values, setValues] = useState(EMPTY_VALUES);
  const [departments, setDepartments] = useState([]);
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    const requests = [getDepartments()];
    if (isEditing) {
      requests.push(getCourse(courseId, controller.signal));
    }
    Promise.all(requests)
      .then(([departmentData, course]) => {
        setDepartments(departmentData);
        if (course) {
          setValues({
            code: course.code,
            title: course.title,
            credits: String(course.credits),
            department_id: String(course.department.id),
            semester: String(course.semester),
            description: course.description || "",
          });
        }
      })
      .catch((error) => {
        if (!controller.signal.aborted) {
          setFormError(getErrorMessage(error));
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setIsLoading(false);
        }
      });
    return () => controller.abort();
  }, [courseId, isEditing]);

  function handleChange(event) {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError("");
    const validationErrors = validate(values, isEditing);
    setErrors(validationErrors);
    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    const payload = {
      ...values,
      credits: Number(values.credits),
      semester: Number(values.semester),
      department_id: Number(values.department_id),
      description: values.description || null,
    };
    if (isEditing) {
      delete payload.code;
    }

    setIsSubmitting(true);
    try {
      const course = isEditing
        ? await updateCourse(courseId, payload)
        : await createCourse(payload);
      navigate(`/courses/${course.id}`, {
        replace: true,
        state: { notice: isEditing ? "Course updated successfully" : "Course created" },
      });
    } catch (error) {
      const details = error.response?.data?.error?.details;
      if (details) {
        setErrors((current) => ({ ...current, ...details }));
        if (Object.keys(details).some((key) => !Object.hasOwn(values, key))) {
          setFormError(getErrorMessage(error));
        }
      } else {
        setFormError(getErrorMessage(error));
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return <p className="page-status" role="status">Loading course form…</p>;
  }

  return (
    <main className="page-shell">
      <p><Link to={isEditing ? `/courses/${courseId}` : "/courses"}>← Back</Link></p>
      <h1>{isEditing ? "Edit course" : "Add course"}</h1>
      {formError && <p className="course-form__error" role="alert">{formError}</p>}
      <form className="course-form" onSubmit={handleSubmit} noValidate>
        <div className="course-form__grid">
          {!isEditing && (
            <div className="course-form__field">
              <label htmlFor="code">Course code</label>
              <input
                id="code"
                name="code"
                value={values.code}
                onChange={handleChange}
                aria-invalid={Boolean(errors.code)}
                aria-describedby={errors.code ? "code-error" : undefined}
                required
              />
              {errors.code && <p id="code-error">{errors.code}</p>}
            </div>
          )}
          {isEditing && (
            <div className="course-form__field">
              <label htmlFor="code">Course code</label>
              <input id="code" value={values.code} readOnly />
            </div>
          )}
          <div className="course-form__field">
            <label htmlFor="title">Course title</label>
            <input
              id="title"
              name="title"
              value={values.title}
              onChange={handleChange}
              aria-invalid={Boolean(errors.title)}
              aria-describedby={errors.title ? "title-error" : undefined}
              required
            />
            {errors.title && <p id="title-error">{errors.title}</p>}
          </div>
          <div className="course-form__field">
            <label htmlFor="credits">Credits</label>
            <input
              id="credits"
              name="credits"
              type="number"
              min="1"
              max="6"
              value={values.credits}
              onChange={handleChange}
              aria-invalid={Boolean(errors.credits)}
              aria-describedby={errors.credits ? "credits-error" : undefined}
              required
            />
            {errors.credits && <p id="credits-error">{errors.credits}</p>}
          </div>
          <div className="course-form__field">
            <label htmlFor="department_id">Department</label>
            <select
              id="department_id"
              name="department_id"
              value={values.department_id}
              onChange={handleChange}
              aria-invalid={Boolean(errors.department_id)}
              aria-describedby={errors.department_id ? "department-error" : undefined}
              required
            >
              <option value="">Select department</option>
              {departments.map((department) => (
                <option key={department.id} value={department.id}>
                  {department.code} — {department.name}
                </option>
              ))}
            </select>
            {errors.department_id && <p id="department-error">{errors.department_id}</p>}
          </div>
          <div className="course-form__field">
            <label htmlFor="semester">Semester</label>
            <input
              id="semester"
              name="semester"
              type="number"
              min="1"
              max="8"
              value={values.semester}
              onChange={handleChange}
              aria-invalid={Boolean(errors.semester)}
              aria-describedby={errors.semester ? "semester-error" : undefined}
              required
            />
            {errors.semester && <p id="semester-error">{errors.semester}</p>}
          </div>
          <div className="course-form__field course-form__field--wide">
            <label htmlFor="description">Description (optional)</label>
            <textarea
              id="description"
              name="description"
              value={values.description}
              onChange={handleChange}
              maxLength={500}
            />
          </div>
        </div>
        <div className="course-form__actions">
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Saving…" : isEditing ? "Save changes" : "Create course"}
          </button>
          <Link to="/courses">Cancel</Link>
        </div>
      </form>
    </main>
  );
}
