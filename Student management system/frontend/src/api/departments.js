import apiClient from "./client";

export async function getDepartments() {
  const response = await apiClient.get("/departments");
  return response.data;
}
