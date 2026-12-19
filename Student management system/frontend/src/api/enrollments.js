import apiClient from "./client";

export async function enrollStudent(payload) {
  const response = await apiClient.post("/enrollments", payload);
  return response.data;
}

export async function unenrollStudent(enrollmentId) {
  const response = await apiClient.delete(`/enrollments/${enrollmentId}`);
  return response.data;
}
