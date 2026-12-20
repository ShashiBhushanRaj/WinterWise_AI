import { api } from "./api";

export const tripService = {
  async create(data: unknown) {
    const response = await api.post("/trips", data);
    return response.data;
  },

  async getAll() {
    const response = await api.get("/trips");
    return response.data;
  },

  async getById(tripId: number) {
    const response = await api.get(`/trips/${tripId}`);
    return response.data;
  },

  async update(tripId: number, data: unknown) {
    const response = await api.patch(`/trips/${tripId}`, data);

    return response.data;
  },

  async delete(tripId: number) {
    const response = await api.delete(`/trips/${tripId}`);
    return response.data;
  },

  async getDigitalTwin(tripId: number) {
    const response = await api.get(`/graph/trips/${tripId}`);

    return response.data;
  },

  async simulateDisruption(tripId: number, data: unknown) {
    const response = await api.post(
      `/graph/trips/${tripId}/simulate-disruption`,
      data,
    );

    return response.data;
  },

  async generateReplanning(tripId: number, data: unknown) {
    const response = await api.post(`/itinerary/trips/${tripId}/replan`, data);

    return response.data;
  },

  async analyzeTrip(tripId: number, data: unknown) {
    const response = await api.post(`/agents/trips/${tripId}/analyze`, data);

    return response.data;
  },

  async getSafetyGuide(tripId: number, data: unknown) {
    const response = await api.post(
      `/emergency/trips/${tripId}/safety-guide`,
      data,
    );

    return response.data;
  },
};
