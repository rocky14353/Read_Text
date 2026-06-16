/**
 * api/content.ts — OCR, text processing, TTS, and translation API calls.
 */
import apiClient from './client';
import type { OCRResult, TranslationResult, TTSResult } from '@/types/lesson';

export const contentApi = {
  /** Upload an image file for OCR. */
  ocrUpload: async (file: File, languageHint?: string): Promise<OCRResult> => {
    const form = new FormData();
    form.append('file', file);
    if (languageHint) form.append('language_hint', languageHint);
    const response = await apiClient.post<OCRResult>('/ocr/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000, // OCR can be slow on CPU
    });
    return response.data;
  },

  /** Send a base64 camera frame for OCR. */
  ocrCamera: async (imageBase64: string, languageHint?: string): Promise<OCRResult> => {
    const response = await apiClient.post<OCRResult>(
      '/ocr/camera',
      { image_base64: imageBase64, language_hint: languageHint },
      { timeout: 120000 }
    );
    return response.data;
  },

  /** Clean + language-detect typed or pasted text. */
  processText: async (text: string, languageHint?: string): Promise<OCRResult> => {
    const response = await apiClient.post('/ocr/text', {
      text,
      language_hint: languageHint || null,
    });
    return { engine: 'text', ...response.data };
  },

  /** Translate text between supported languages. */
  translate: async (text: string, fromLang: string, toLang: string): Promise<TranslationResult> => {
    const response = await apiClient.post<TranslationResult>(
      '/translate',
      { text, from_lang: fromLang, to_lang: toLang },
      { timeout: 60000 }
    );
    return response.data;
  },

  /** Get child-friendly meaning of a single word. */
  wordMeaning: async (word: string, fromLang: string, toLang: string) => {
    const response = await apiClient.get(`/translate/word/${encodeURIComponent(word)}`, {
      params: { from_lang: fromLang, to_lang: toLang },
      timeout: 30000,
    });
    return response.data;
  },

  /** Generate speech audio for text (server Piper TTS or browser fallback). */
  speak: async (text: string, language: string): Promise<TTSResult> => {
    const response = await apiClient.post<TTSResult>(
      '/tts/speak',
      { text, language },
      { timeout: 60000 }
    );
    return response.data;
  },
};
