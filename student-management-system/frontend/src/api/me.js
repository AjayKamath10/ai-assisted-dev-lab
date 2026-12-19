import apiClient from "./client.js";

export async function getMyProfile(signal) {
  const response = await apiClient.get("/me/profile", { signal });
  return response.data.data;
}

export async function getMyCourses(signal) {
  const response = await apiClient.get("/me/courses", { signal });
  return response.data.data;
}

export async function getMyAttendance(signal) {
  const response = await apiClient.get("/me/attendance", { signal });
  return response.data.data;
}

export async function getMyMarks(signal) {
  const response = await apiClient.get("/me/marks", { signal });
  return response.data.data;
}
