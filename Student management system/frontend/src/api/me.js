import apiClient from "./client";

export async function getMyProfile() {
  const response = await apiClient.get("/me/profile");
  return response.data;
}

export async function getMyCourses() {
  const response = await apiClient.get("/me/courses");
  return response.data;
}

export async function getMyAttendance() {
  const response = await apiClient.get("/me/attendance");
  return response.data;
}

export async function getMyMarks() {
  const response = await apiClient.get("/me/marks");
  return response.data;
}
