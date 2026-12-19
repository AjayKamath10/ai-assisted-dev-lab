import apiClient from "./client";

export async function getCourses(params = {}) {
  const cleaned = Object.fromEntries(
    Object.entries(params).filter(([, value]) => value !== "" && value !== null && value !== undefined)
  );
  const response = await apiClient.get("/courses", { params: cleaned });
  return response.data;
}

export async function getCourse(id) {
  const response = await apiClient.get(`/courses/${id}`);
  return response.data;
}

export async function createCourse(payload) {
  const response = await apiClient.post("/courses", payload);
  return response.data;
}

export async function updateCourse(id, payload) {
  const response = await apiClient.put(`/courses/${id}`, payload);
  return response.data;
}

export async function deleteCourse(id) {
  const response = await apiClient.delete(`/courses/${id}`);
  return response.data;
}

export async function getCourseStudents(id) {
  const response = await apiClient.get(`/courses/${id}/students`);
  return response.data;
}
