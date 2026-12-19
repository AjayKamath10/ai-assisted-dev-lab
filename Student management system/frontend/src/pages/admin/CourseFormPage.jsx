import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { createCourse, getCourse, updateCourse } from "../../api/courses";
import { getDepartments } from "../../api/departments";
import PageHeader from "../../components/layout/PageHeader";
import Button from "../../components/ui/Button";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import { useToast } from "../../context/ToastContext";
import useFetch from "../../hooks/useFetch";
import { SEMESTERS } from "../../utils/constants";
import { getErrorMessage, getFieldErrors } from "../../utils/errors";
import {
  validateCourseCode,
  validateCourseTitle,
  validateCredits,
  validateDepartmentId,
  validateSemester,
} from "../../utils/validators";

const EMPTY_FORM = {
  code: "",
  title: "",
  credits: "3",
  department_id: "",
  semester: "1",
  description: "",
};

function validateCourseField(name, value, isEdit) {
  switch (name) {
    case "code":
      return isEdit ? "" : validateCourseCode(value);
    case "title":
      return validateCourseTitle(value);
    case "credits":
      return validateCredits(value);
    case "department_id":
      return validateDepartmentId(value);
    case "semester":
      return validateSemester(value);
    default:
      return "";
  }
}

export default function CourseFormPage() {
  const { id } = useParams();
  const isEdit = Boolean(id);
  const navigate = useNavigate();
  const { showSuccess, showError } = useToast();

  const [values, setValues] = useState(EMPTY_FORM);
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const { data: deptRes, loading: deptLoading } = useFetch(() => getDepartments(), []);
  const {
    data: courseRes,
    loading: courseLoading,
    error: courseError,
    refetch: refetchCourse,
  } = useFetch(() => getCourse(id), [id], { enabled: isEdit });

  useEffect(() => {
    if (isEdit && courseRes?.data) {
      const c = courseRes.data;
      setValues({
        code: c.code || "",
        title: c.title || "",
        credits: c.credits ? String(c.credits) : "3",
        department_id: c.department?.id ? String(c.department.id) : "",
        semester: c.semester ? String(c.semester) : "1",
        description: c.description || "",
      });
    }
  }, [isEdit, courseRes]);

  const departments = deptRes?.data || [];

  const handleChange = (event) => {
    const { name, value } = event.target;
    const normalized = name === "code" ? value.toUpperCase() : value;
    setValues((prev) => ({ ...prev, [name]: normalized }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: validateCourseField(name, normalized, isEdit) }));
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const nextErrors = {};
    ["code", "title", "credits", "department_id", "semester"].forEach((key) => {
      const msg = validateCourseField(key, values[key], isEdit);
      if (msg) nextErrors[key] = msg;
    });

    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    const payload = {
      title: values.title.trim(),
      credits: Number(values.credits),
      department_id: Number(values.department_id),
      semester: Number(values.semester),
      description: values.description.trim() || null,
    };
    if (!isEdit) {
      payload.code = values.code.trim().toUpperCase();
    }

    setIsSubmitting(true);
    try {
      if (isEdit) {
        await updateCourse(id, payload);
        showSuccess("Course updated successfully");
        navigate(`/courses/${id}`);
      } else {
        const res = await createCourse(payload);
        showSuccess("Course created successfully");
        navigate(`/courses/${res.data.id}`);
      }
    } catch (err) {
      const fieldErrors = getFieldErrors(err);
      if (Object.keys(fieldErrors).length > 0) {
        setErrors(fieldErrors);
      } else {
        showError(getErrorMessage(err));
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  if (deptLoading || (isEdit && courseLoading)) {
    return <Spinner label="Loading form..." />;
  }
  if (isEdit && courseError) {
    return <ErrorMessage message={courseError} onRetry={refetchCourse} />;
  }

  return (
    <div className="stack">
      <PageHeader
        title={isEdit ? "Edit Course" : "Add Course"}
        subtitle={isEdit ? "Course code cannot be changed after creation." : "Create a new course."}
        actions={
          <Link to={isEdit ? `/courses/${id}` : "/courses"} className="btn btn--secondary">
            Back
          </Link>
        }
      />

      <section className="card">
        <form className="stack" onSubmit={handleSubmit} noValidate>
          <div className="form-grid">
            <Input
              id="code"
              name="code"
              label="Course Code"
              required={!isEdit}
              readOnly={isEdit}
              value={values.code}
              onChange={handleChange}
              error={errors.code}
              placeholder="CS301"
              hint={isEdit ? "Course code cannot be changed" : "2-4 letters + 3 digits (e.g. CS301)"}
            />
            <Input
              id="title"
              name="title"
              label="Course Title"
              required
              value={values.title}
              onChange={handleChange}
              error={errors.title}
              placeholder="Data Structures"
            />
            <Select
              id="department_id"
              name="department_id"
              label="Department"
              required
              placeholder="Select department"
              value={values.department_id}
              onChange={handleChange}
              error={errors.department_id}
              options={departments.map((d) => ({ value: String(d.id), label: `${d.code} - ${d.name}` }))}
            />
            <Select
              id="semester"
              name="semester"
              label="Semester"
              required
              value={values.semester}
              onChange={handleChange}
              error={errors.semester}
              options={SEMESTERS.map((s) => ({ value: String(s), label: `Semester ${s}` }))}
            />
            <Input
              id="credits"
              name="credits"
              type="number"
              label="Credits"
              required
              min={1}
              max={6}
              value={values.credits}
              onChange={handleChange}
              error={errors.credits}
            />
            <div className="form-grid__full">
              <Input
                id="description"
                name="description"
                label="Description (optional)"
                multiline
                value={values.description}
                onChange={handleChange}
                error={errors.description}
              />
            </div>
          </div>

          <div className="row row--end">
            <Link to={isEdit ? `/courses/${id}` : "/courses"} className="btn btn--secondary">
              Cancel
            </Link>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Saving..." : isEdit ? "Save Changes" : "Create Course"}
            </Button>
          </div>
        </form>
      </section>
    </div>
  );
}
