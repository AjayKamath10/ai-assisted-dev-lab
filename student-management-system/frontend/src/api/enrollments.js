import apiClient from "./client.js";

export async function enrollStudent(studentId, courseId) {
  const response = await apiClient.post("/enrollments", {
    student_id: Number(studentId),
    course_id: Number(courseId),
  });
  return response.data.data;
}

export async function unenrollStudent(enrollmentId) {
  const response = await apiClient.delete(`/enrollments/${enrollmentId}`);
  return response.data.data;
}
