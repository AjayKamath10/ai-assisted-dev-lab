import apiClient from "./client.js";

export async function getCourses(params, signal) {
  const response = await apiClient.get("/courses", { params, signal });
  return response.data;
}

export async function createCourse(course) {
  const response = await apiClient.post("/courses", course);
  return response.data.data;
}

export async function getCourse(courseId, signal) {
  const response = await apiClient.get(`/courses/${courseId}`, { signal });
  return response.data.data;
}

export async function updateCourse(courseId, course) {
  const response = await apiClient.put(`/courses/${courseId}`, course);
  return response.data.data;
}

export async function deleteCourse(courseId) {
  const response = await apiClient.delete(`/courses/${courseId}`);
  return response.data.data;
}

export async function getCourseStudents(courseId, signal) {
  const response = await apiClient.get(`/courses/${courseId}/students`, { signal });
  return response.data.data;
}
