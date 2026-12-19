import apiClient from "./client";

export async function getAttendanceRoster(courseId, date) {
  const response = await apiClient.get("/attendance", {
    params: { course_id: courseId, date },
  });
  return response.data;
}

export async function saveAttendance(payload) {
  const response = await apiClient.put("/attendance", payload);
  return response.data;
}
