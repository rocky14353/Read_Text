// Lesson and practice types

export interface WordResult {
  word: string;
  status: 'correct' | 'wrong' | 'skipped' | 'repeated';
  position: number;
  spoken?: string | null;
}

export interface PracticeResult {
  session_id: string;
  accuracy_score: number;
  words_correct: number;
  words_skipped: number;
  words_wrong: number;
  words_repeated: number;
  words_total: number;
  word_results: WordResult[];
  feedback: string[];
  stars: number;
  xp_earned: number;
  badges_earned: Badge[];
  streak: number;
  leveled_up: boolean;
  new_level: number;
}

export interface Badge {
  type: string;
  name: string;
  emoji: string;
  description: string;
  xp?: number;
}

export interface Reward {
  id: string;
  badge_type: string;
  badge_name: string;
  badge_emoji: string;
  description: string;
  xp_value: number;
  is_claimed: boolean;
  earned_at: string;
}

export interface DailyLesson {
  id: string;
  date: string;
  language: string;
  content: {
    words: string[];
    sentences: string[];
    story?: { title: string; text: string; word_count: number };
    exercises: Array<{
      type: string;
      items?: string[];
      text?: string;
      word?: string;
      from_lang?: string;
      to_lang?: string;
    }>;
  };
  difficulty: 'beginner' | 'medium' | 'hard';
  is_completed: boolean;
  xp_earned: number;
}

export interface OCRResult {
  text: string;
  language: string;
  language_name: string;
  confidence: number;
  engine: string;
  warnings: string[];
  truncated: boolean;
}

export interface TranslationResult {
  translated: string;
  transliteration: string;
  from_lang: string;
  to_lang: string;
  cached: boolean;
  warnings: string[];
}

export interface TTSResult {
  audio_base64?: string;
  format?: string;
  language: string;
  use_browser_tts: boolean;
  browser_tts_text?: string;
  note?: string;
  warnings: string[];
}

// Dashboard analytics
export interface DailyData {
  date: string;
  day: string;
  sessions: number;
  duration_minutes: number;
}

export interface Analytics {
  child_id: string;
  child_name: string;
  level: number;
  total_xp: number;
  xp_in_current_level: number;
  xp_to_next_level: number;
  current_streak: number;
  longest_streak: number;
  total_sessions: number;
  average_accuracy: number;
  total_reading_minutes: number;
  vocabulary_words_this_period: number;
  vocabulary_total: number;
  daily_data: DailyData[];
  badges: Array<{ type: string; name: string; emoji: string; earned_at: string }>;
  streak_dates: string[];
  period_days: number;
}
