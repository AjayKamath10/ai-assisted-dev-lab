import apiClient from "./client.js";

export async function getMarks(courseId, signal) {
  const response = await apiClient.get("/marks", {
    params: { course_id: courseId },
    signal,
  });
  return response.data.data;
}

export async function saveMarks(courseId, examType, maxMarks, records) {
  const response = await apiClient.put("/marks", {
    course_id: Number(courseId),
    exam_type: examType,
    max_marks: Number(maxMarks),
    records: records.map((record) => ({
      student_id: record.student_id,
      obtained_marks: Number(record.obtained_marks),
    })),
  });
  return response.data.data;
}
