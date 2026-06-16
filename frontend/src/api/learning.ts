/**
 * api/learning.ts — Practice sessions, lessons, vocabulary, rewards, dashboard.
 */
import apiClient from './client';
import type { DailyLesson, PracticeResult, Reward, Analytics } from '@/types/lesson';

export const practiceApi = {
  /** Create a reading session for the given text. */
  start: async (childId: string, text: string, language: string, sourceType: string) => {
    const response = await apiClient.post('/practice/start', {
      child_id: childId,
      text,
      language,
      source_type: sourceType,
    });
    return response.data as { session_id: string; text: string; language: string; word_count: number };
  },

  /** Upload recorded audio; returns scored results. */
  submit: async (sessionId: string, audioBlob: Blob): Promise<PracticeResult> => {
    const form = new FormData();
    form.append('session_id', sessionId);
    // Name matters for backend extension validation
    form.append('audio', audioBlob, 'recording.webm');
    const response = await apiClient.post<PracticeResult>('/practice/submit', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 180000, // Whisper transcription on CPU takes time
    });
    return response.data;
  },
};

export const lessonsApi = {
  getDaily: async (childId: string): Promise<DailyLesson> => {
    const response = await apiClient.get(`/lessons/daily/${childId}`);
    return response.data;
  },
  complete: async (lessonId: string) => {
    const response = await apiClient.post(`/lessons/complete/${lessonId}`);
    return response.data;
  },
  history: async (childId: string): Promise<DailyLesson[]> => {
    const response = await apiClient.get(`/lessons/history/${childId}`);
    return response.data;
  },
};

export const vocabularyApi = {
  list: async (childId: string) => {
    const response = await apiClient.get(`/vocabulary/${childId}`);
    return response.data;
  },
  save: async (childId: string, word: string, language: string, meaning: string, translation: string) => {
    const response = await apiClient.post(`/vocabulary/${childId}/save`, {
      word,
      language,
      meaning,
      translation,
    });
    return response.data;
  },
};

export const rewardsApi = {
  list: async (childId: string): Promise<Reward[]> => {
    const response = await apiClient.get(`/rewards/${childId}`);
    return response.data;
  },
  claim: async (rewardId: string) => {
    const response = await apiClient.post(`/rewards/claim/${rewardId}`);
    return response.data;
  },
};

export const dashboardApi = {
  overview: async (childId: string): Promise<Analytics> => {
    const response = await apiClient.get(`/dashboard/${childId}`);
    return response.data;
  },
  weekly: async (childId: string): Promise<Analytics> => {
    const response = await apiClient.get(`/dashboard/${childId}/weekly`);
    return response.data;
  },
  monthly: async (childId: string): Promise<Analytics> => {
    const response = await apiClient.get(`/dashboard/${childId}/monthly`);
    return response.data;
  },
};
