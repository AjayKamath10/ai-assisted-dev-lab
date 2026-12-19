import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { getDepartments } from "../../api/departments";
import { createStudent, getStudent, updateStudent } from "../../api/students";
import PageHeader from "../../components/layout/PageHeader";
import Button from "../../components/ui/Button";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import { useToast } from "../../context/ToastContext";
import useFetch from "../../hooks/useFetch";
import { GENDERS, SEMESTERS } from "../../utils/constants";
import { getErrorMessage, getFieldErrors } from "../../utils/errors";
import {
  validateAddress,
  validateAdmissionYear,
  validateDepartmentId,
  validateDob,
  validateEmail,
  validateGender,
  validateName,
  validatePhone,
  validateRollNumber,
  validateSemester,
} from "../../utils/validators";
import "./StudentFormPage.css";

const EMPTY_FORM = {
  roll_number: "",
  first_name: "",
  last_name: "",
  email: "",
  dob: "",
  gender: "",
  phone: "",
  address: "",
  department_id: "",
  semester: "1",
  admission_year: String(new Date().getFullYear()),
};

function validateStudentField(name, value, isEdit) {
  switch (name) {
    case "roll_number":
      return isEdit ? "" : validateRollNumber(value);
    case "first_name":
    case "last_name":
      return validateName(value);
    case "email":
      return validateEmail(value);
    case "dob":
      return validateDob(value);
    case "gender":
      return validateGender(value);
    case "phone":
      return validatePhone(value);
    case "address":
      return validateAddress(value);
    case "department_id":
      return validateDepartmentId(value);
    case "semester":
      return validateSemester(value);
    case "admission_year":
      return validateAdmissionYear(value);
    default:
      return "";
  }
}

export default function StudentFormPage() {
  const { id } = useParams();
  const isEdit = Boolean(id);
  const navigate = useNavigate();
  const { showSuccess, showError } = useToast();

  const [values, setValues] = useState(EMPTY_FORM);
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [createdResult, setCreatedResult] = useState(null);
  const [copied, setCopied] = useState(false);

  const { data: deptRes, loading: deptLoading } = useFetch(() => getDepartments(), []);
  const {
    data: studentRes,
    loading: studentLoading,
    error: studentError,
    refetch: refetchStudent,
  } = useFetch(() => getStudent(id), [id], { enabled: isEdit });

  useEffect(() => {
    if (isEdit && studentRes?.data) {
      const s = studentRes.data;
      setValues({
        roll_number: s.roll_number || "",
        first_name: s.first_name || "",
        last_name: s.last_name || "",
        email: s.email || "",
        dob: s.dob || "",
        gender: s.gender || "",
        phone: s.phone || "",
        address: s.address || "",
        department_id: s.department?.id ? String(s.department.id) : "",
        semester: s.semester ? String(s.semester) : "1",
        admission_year: s.admission_year ? String(s.admission_year) : "",
      });
    }
  }, [isEdit, studentRes]);

  const departments = deptRes?.data || [];

  const handleChange = (event) => {
    const { name, value } = event.target;
    const normalized = name === "roll_number" ? value.toUpperCase() : value;
    setValues((prev) => ({ ...prev, [name]: normalized }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: validateStudentField(name, normalized, isEdit) }));
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const nextErrors = {};
    Object.keys(values).forEach((key) => {
      const msg = validateStudentField(key, values[key], isEdit);
      if (msg) nextErrors[key] = msg;
    });

    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    const payload = {
      first_name: values.first_name.trim(),
      last_name: values.last_name.trim(),
      email: values.email.trim(),
      dob: values.dob,
      gender: values.gender,
      phone: values.phone.trim() || null,
      address: values.address.trim() || null,
      department_id: Number(values.department_id),
      semester: Number(values.semester),
      admission_year: Number(values.admission_year),
    };
    if (!isEdit) {
      payload.roll_number = values.roll_number.trim().toUpperCase();
    }

    setIsSubmitting(true);
    try {
      if (isEdit) {
        await updateStudent(id, payload);
        showSuccess("Student updated successfully");
        navigate(`/students/${id}`);
      } else {
        const res = await createStudent(payload);
        showSuccess("Student created successfully");
        setCreatedResult(res.data);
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

  const handleCopyPassword = async () => {
    if (!createdResult?.temp_password) return;
    try {
      await navigator.clipboard.writeText(createdResult.temp_password);
      setCopied(true);
      showSuccess("Temporary password copied");
    } catch {
      showError("Could not copy automatically. Please copy manually.");
    }
  };

  const handleCloseCreatedModal = () => {
    const newId = createdResult?.id;
    setCreatedResult(null);
    navigate(newId ? `/students/${newId}` : "/students");
  };

  if (deptLoading || (isEdit && studentLoading)) {
    return <Spinner label="Loading form..." />;
  }
  if (isEdit && studentError) {
    return <ErrorMessage message={studentError} onRetry={refetchStudent} />;
  }

  return (
    <div className="stack">
      <PageHeader
        title={isEdit ? "Edit Student" : "Add Student"}
        subtitle={
          isEdit
            ? "Roll number cannot be changed after creation."
            : "Creates the student profile and their login account."
        }
        actions={
          <Link to={isEdit ? `/students/${id}` : "/students"} className="btn btn--secondary">
            Back
          </Link>
        }
      />

      <section className="card">
        <form className="stack" onSubmit={handleSubmit} noValidate>
          <div className="form-grid">
            <Input
              id="roll_number"
              name="roll_number"
              label="Roll Number"
              required={!isEdit}
              readOnly={isEdit}
              value={values.roll_number}
              onChange={handleChange}
              error={errors.roll_number}
              placeholder="CS2401"
              hint={isEdit ? "Roll number cannot be changed" : "6-15 uppercase letters and digits"}
            />
            <Input
              id="email"
              name="email"
              type="email"
              label="Email"
              required
              value={values.email}
              onChange={handleChange}
              error={errors.email}
              placeholder="asha.rao@sms.test"
            />
            <Input
              id="first_name"
              name="first_name"
              label="First Name"
              required
              value={values.first_name}
              onChange={handleChange}
              error={errors.first_name}
            />
            <Input
              id="last_name"
              name="last_name"
              label="Last Name"
              required
              value={values.last_name}
              onChange={handleChange}
              error={errors.last_name}
            />
            <Input
              id="dob"
              name="dob"
              type="date"
              label="Date of Birth"
              required
              value={values.dob}
              onChange={handleChange}
              error={errors.dob}
            />
            <Select
              id="gender"
              name="gender"
              label="Gender"
              required
              placeholder="Select gender"
              value={values.gender}
              onChange={handleChange}
              error={errors.gender}
              options={GENDERS}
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
              id="admission_year"
              name="admission_year"
              type="number"
              label="Admission Year"
              required
              min={2000}
              max={new Date().getFullYear()}
              value={values.admission_year}
              onChange={handleChange}
              error={errors.admission_year}
            />
            <Input
              id="phone"
              name="phone"
              type="tel"
              label="Phone (optional)"
              value={values.phone}
              onChange={handleChange}
              error={errors.phone}
              placeholder="9876543210"
            />
            <div className="form-grid__full">
              <Input
                id="address"
                name="address"
                label="Address (optional)"
                multiline
                value={values.address}
                onChange={handleChange}
                error={errors.address}
              />
            </div>
          </div>

          <div className="row row--end">
            <Link to={isEdit ? `/students/${id}` : "/students"} className="btn btn--secondary">
              Cancel
            </Link>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Saving..." : isEdit ? "Save Changes" : "Create Student"}
            </Button>
          </div>
        </form>
      </section>

      <Modal
        isOpen={Boolean(createdResult)}
        title="Student Account Created"
        onClose={handleCloseCreatedModal}
        footer={
          <Button variant="primary" onClick={handleCloseCreatedModal}>
            Done
          </Button>
        }
      >
        <div className="stack stack--sm">
          <div className="alert-banner alert-banner--warning">
            Shown only once. Copy this temporary password and share it securely with the student.
          </div>
          <p>
            <strong>Login email:</strong> {createdResult?.email}
          </p>
          <div className="temp-password-box">
            <code className="temp-password-box__code">{createdResult?.temp_password}</code>
            <Button variant="secondary" size="sm" onClick={handleCopyPassword}>
              {copied ? "Copied" : "Copy"}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
