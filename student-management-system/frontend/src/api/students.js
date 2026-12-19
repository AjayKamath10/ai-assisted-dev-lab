import apiClient from "./client.js";

export async function getStudents(params, signal) {
  const response = await apiClient.get("/students", { params, signal });
  return response.data;
}

export async function createStudent(student) {
  const response = await apiClient.post("/students", student);
  return response.data.data;
}

export async function getStudent(studentId, signal) {
  const response = await apiClient.get(`/students/${studentId}`, { signal });
  return response.data.data;
}

export async function updateStudent(studentId, student) {
  const response = await apiClient.put(`/students/${studentId}`, student);
  return response.data.data;
}

export async function deactivateStudent(studentId) {
  const response = await apiClient.delete(`/students/${studentId}`);
  return response.data.data;
}

export async function reactivateStudent(studentId) {
  const response = await apiClient.post(`/students/${studentId}/reactivate`);
  return response.data.data;
}

export async function getStudentCourses(studentId, signal) {
  const response = await apiClient.get(`/students/${studentId}/courses`, { signal });
  return response.data.data;
}

export async function getStudentAttendance(studentId, signal) {
  const response = await apiClient.get(
    `/students/${studentId}/attendance-summary`,
    { signal },
  );
  return response.data.data;
}

export async function getStudentMarks(studentId, signal) {
  const response = await apiClient.get(`/students/${studentId}/marks`, { signal });
  return response.data.data;
}
