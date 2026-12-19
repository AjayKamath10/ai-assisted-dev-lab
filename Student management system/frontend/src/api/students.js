import apiClient from "./client";

export async function getStudents(params = {}) {
  const cleaned = Object.fromEntries(
    Object.entries(params).filter(([, value]) => value !== "" && value !== null && value !== undefined)
  );
  const response = await apiClient.get("/students", { params: cleaned });
  return response.data;
}

export async function getStudent(id) {
  const response = await apiClient.get(`/students/${id}`);
  return response.data;
}

export async function createStudent(payload) {
  const response = await apiClient.post("/students", payload);
  return response.data;
}

export async function updateStudent(id, payload) {
  const response = await apiClient.put(`/students/${id}`, payload);
  return response.data;
}

export async function deactivateStudent(id) {
  const response = await apiClient.delete(`/students/${id}`);
  return response.data;
}

export async function reactivateStudent(id) {
  const response = await apiClient.post(`/students/${id}/reactivate`);
  return response.data;
}

export async function getStudentCourses(id) {
  const response = await apiClient.get(`/students/${id}/courses`);
  return response.data;
}

export async function getStudentAttendanceSummary(id) {
  const response = await apiClient.get(`/students/${id}/attendance-summary`);
  return response.data;
}

export async function getStudentMarks(id) {
  const response = await apiClient.get(`/students/${id}/marks`);
  return response.data;
}
