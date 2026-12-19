import apiClient from "./client.js";

export async function getDashboardStats(signal) {
  const response = await apiClient.get("/dashboard/stats", { signal });
  return response.data.data;
}
