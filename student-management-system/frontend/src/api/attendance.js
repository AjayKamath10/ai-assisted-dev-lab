import apiClient from "./client.js";

export async function getAttendance(courseId, date, signal) {
  const response = await apiClient.get("/attendance", {
    params: { course_id: courseId, date },
    signal,
  });
  return response.data.data;
}

export async function saveAttendance(courseId, date, records) {
  const response = await apiClient.put("/attendance", {
    course_id: Number(courseId),
    date,
    records,
  });
  return response.data.data;
}
