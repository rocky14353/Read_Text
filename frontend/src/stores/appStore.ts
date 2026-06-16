/**
 * stores/appStore.ts — Global app state with Zustand.
 * Holds: authenticated user, selected child, current reading text, UI language.
 * Persists lightweight selections to localStorage so refresh keeps context.
 */
import { create } from 'zustand';
import type { User } from '@/types/auth';
import type { Child, Language } from '@/types/child';

interface ReadingContent {
  text: string;
  language: Language;
  sourceType: 'upload' | 'camera' | 'manual' | 'paste' | 'daily';
}

interface AppState {
  user: User | null;
  child: Child | null;
  uiLanguage: Language;
  reading: ReadingContent | null;

  setUser: (user: User | null) => void;
  setChild: (child: Child | null) => void;
  setUiLanguage: (lang: Language) => void;
  setReading: (content: ReadingContent | null) => void;
  reset: () => void;
}

// Restore persisted UI language (safe parse)
const savedLang = (localStorage.getItem('ui_language') || 'en') as Language;
const validLangs: Language[] = ['en', 'hi', 'gu', 'te'];

export const useAppStore = create<AppState>((set) => ({
  user: null,
  child: null,
  uiLanguage: validLangs.includes(savedLang) ? savedLang : 'en',
  reading: null,

  setUser: (user) => set({ user }),

  setChild: (child) => {
    if (child) localStorage.setItem('current_child_id', child.id);
    else localStorage.removeItem('current_child_id');
    set({ child });
  },

  setUiLanguage: (lang) => {
    localStorage.setItem('ui_language', lang);
    set({ uiLanguage: lang });
  },

  setReading: (reading) => set({ reading }),

  reset: () => set({ user: null, child: null, reading: null }),
}));
