// Supported languages
export type Language = 'en' | 'hi' | 'gu' | 'te';

export const LANGUAGE_NAMES: Record<Language, string> = {
  en: 'English',
  hi: 'हिन्दी',
  gu: 'ગુજરાતી',
  te: 'తెలుగు',
};

export const LANGUAGE_FLAGS: Record<Language, string> = {
  en: '🇬🇧',
  hi: '🇮🇳',
  gu: '🇮🇳',
  te: '🇮🇳',
};

// Child profile
export interface Child {
  id: string;
  name: string;
  age: number;
  preferred_language: Language;
  avatar_emoji: string;
  level: number;
  total_xp: number;
  current_streak: number;
  longest_streak: number;
}

export interface ChildCreate {
  name: string;
  age: number;
  preferred_language: Language;
  avatar_emoji: string;
}
