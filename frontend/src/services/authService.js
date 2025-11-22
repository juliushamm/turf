const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:3000";

export const authService = {
  startLogin: () => {
    // Redirect browser to backend /auth (which issues 302 to Strava)
    window.location.href = `${API_BASE_URL}/auth`;
  },

  handleFrontendCallback: async (params) => {
    const access_token = params.get ? params.get("access_token") : params.access_token;
    const refresh_token = params.get ? params.get("refresh_token") : params.refresh_token;
    const expires_at = params.get ? params.get("expires_at") : params.expires_at;
    const user_id = params.get ? params.get("user_id") : params.user_id;
    const name = params.get ? params.get("name") : params.name;

    if (!access_token || !refresh_token || !user_id) {
      throw new Error("Missing tokens in callback");
    }

    localStorage.setItem("access_token", access_token);
    localStorage.setItem("refresh_token", refresh_token);
    localStorage.setItem("expires_at", String(expires_at));
    localStorage.setItem("user_id", String(user_id));
    localStorage.setItem("user_name", decodeURIComponent(name || ""));

    return { user_id, name };
  },

  isAuthenticated: () => !!localStorage.getItem("access_token"),
  logout: () => {
    localStorage.clear();
  },
  getUserName: () => localStorage.getItem("user_name") || "User",
};
