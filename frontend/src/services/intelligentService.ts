import { api } from "./api";

export const intelligenceService = {
  async getWeather(latitude: number, longitude: number, forecastDays = 3) {
    const response = await api.get("/weather/forecast", {
      params: {
        latitude,
        longitude,
        forecast_days: forecastDays,
      },
    });

    return response.data;
  },

  async getWeatherUsage() {
    const response = await api.get("/weather/usage");
    return response.data;
  },

  async assessRisk(latitude: number, longitude: number, forecastDays = 3) {
    const response = await api.get("/risk/assess", {
      params: {
        latitude,
        longitude,
        forecast_days: forecastDays,
      },
    });

    return response.data;
  },

  async calculateRoute(
    start: { latitude: number; longitude: number },
    end: { latitude: number; longitude: number },
  ) {
    const response = await api.get("/routes/calculate", {
      params: {
        start_latitude: start.latitude,
        start_longitude: start.longitude,
        end_latitude: end.latitude,
        end_longitude: end.longitude,
      },
    });

    return response.data;
  },

  async getCommunityReports() {
    const response = await api.get("/reports");
    return response.data;
  },

  async getMyReports() {
    const response = await api.get("/reports/mine");
    return response.data;
  },

  async submitCommunityReport(data: unknown) {
    const response = await api.post("/reports", data);
    return response.data;
  },
};
