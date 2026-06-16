/**
 * api/children.ts — Child profile API calls.
 */
import apiClient from './client';
import type { Child, ChildCreate } from '@/types/child';

export const childrenApi = {
  list: async (): Promise<Child[]> => {
    const response = await apiClient.get<Child[]>('/children');
    return response.data;
  },

  create: async (data: ChildCreate): Promise<Child> => {
    const response = await apiClient.post<Child>('/children', data);
    return response.data;
  },

  get: async (id: string): Promise<Child> => {
    const response = await apiClient.get<Child>(`/children/${id}`);
    return response.data;
  },

  update: async (id: string, data: Partial<ChildCreate>): Promise<Child> => {
    const response = await apiClient.put<Child>(`/children/${id}`, data);
    return response.data;
  },

  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/children/${id}`);
  },
};
