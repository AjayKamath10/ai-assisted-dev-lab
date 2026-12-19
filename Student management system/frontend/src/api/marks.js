import apiClient from "./client";

export async function getCourseMarks(courseId) {
  const response = await apiClient.get("/marks", {
    params: { course_id: courseId },
  });
  return response.data;
}

export async function saveMarks(payload) {
  const response = await apiClient.put("/marks", payload);
  return response.data;
}
