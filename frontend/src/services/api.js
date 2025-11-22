import { authService } from "./authService";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:3000";

export const api = {
// in api.js
    pullActivities: async () => {
    await authService.ensureValidToken();
    const token = authService.getAccessToken();
    const response = await fetch(`${API_BASE_URL}/update`, {
        headers: { 'Authorization': `Bearer ${token}` }
    });
    if (!response.ok) throw new Error('Failed to pull activities');
    return response.json();
    },

  getLeaderboard: async (cityId = "miami") => {
    const token = authService.isAuthenticated() ? localStorage.getItem("strava_token") : null;
    if (!token) throw new Error("No authentication token found");

    const res = await fetch(`${API_BASE_URL}/leaderboard/${cityId}`, {
      headers: {
        "Authorization": `Bearer ${token}`,
        "Content-Type": "application/json",
      },
    });

    if (!res.ok) throw new Error("Failed to fetch leaderboard");
    const data = await res.json();
    return data.leaderboard || [];
  },
};
