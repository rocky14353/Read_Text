/**
 * components/WordTokens.tsx — Renders text as tap-able word tokens.
 * Tapping a word opens a popover with its meaning, translation,
 * transliteration, audio playback, and a "save to my words" button.
 */
import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Volume2, BookmarkPlus, X } from 'lucide-react';
import toast from 'react-hot-toast';
import { contentApi } from '@/api/content';
import { vocabularyApi } from '@/api/learning';
import { useTTS } from '@/hooks/useTTS';
import { useAppStore } from '@/stores/appStore';
import { fontClass, t } from '@/i18n';

interface WordMeaning {
  word: string;
  meaning_en: string;
  translation: string;
  transliteration: string;
  phonetic: string;
}

interface Props {
  text: string;
  language: string;
  /** Optional status map from practice results: position -> css class */
  statusByPosition?: Record<number, string>;
}

export default function WordTokens({ text, language, statusByPosition }: Props) {
  const [selected, setSelected] = useState<string | null>(null);
  const [meaning, setMeaning] = useState<WordMeaning | null>(null);
  const [loadingWord, setLoadingWord] = useState(false);
  const { child, uiLanguage } = useAppStore();
  const { speak } = useTTS();

  const words = text.split(/\s+/).filter(Boolean);

  const handleWordTap = async (word: string) => {
    const cleaned = word.replace(/[.,!?;:"'“”‘’()\[\]{}]/g, '');
    if (!cleaned) return;
    setSelected(cleaned);
    setMeaning(null);
    setLoadingWord(true);
    try {
      // Translate into the child's preferred language (or English)
      const target = child?.preferred_language === language ? 'en' : child?.preferred_language || 'en';
      const data = await contentApi.wordMeaning(cleaned, language, target);
      setMeaning(data);
    } catch {
      toast.error('Could not find that word 😕');
      setSelected(null);
    } finally {
      setLoadingWord(false);
    }
  };

  const handleSave = async () => {
    if (!meaning || !child) return;
    try {
      await vocabularyApi.save(child.id, meaning.word, language, meaning.meaning_en, meaning.translation);
      toast.success('Word saved! 📖✨');
      setSelected(null);
    } catch {
      toast.error('Could not save the word');
    }
  };

  return (
    <div className="relative">
      <p className={`text-2xl md:text-3xl leading-relaxed ${fontClass(language)}`}>
        {words.map((word, i) => (
          <span key={`${word}-${i}`}>
            <button
              onClick={() => handleWordTap(word)}
              className={`inline rounded-md px-0.5 transition-colors hover:bg-purple-100 focus-ring cursor-pointer ${
                statusByPosition?.[i] ?? ''
              }`}
            >
              {word}
            </button>{' '}
          </span>
        ))}
      </p>
      <p className="mt-3 text-sm text-purple-500 font-semibold">💡 {t('tapWordHint', uiLanguage)}</p>

      {/* ── Word meaning popover ──────────────────────────── */}
      <AnimatePresence>
        {selected && (
          <motion.div
            initial={{ opacity: 0, y: 16, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 16, scale: 0.95 }}
            className="fixed bottom-24 left-1/2 -translate-x-1/2 z-50 w-[min(92vw,420px)] glass-card p-5 shadow-child"
            role="dialog"
            aria-label={`Meaning of ${selected}`}
          >
            <div className="flex items-start justify-between">
              <h3 className={`text-2xl font-display font-extrabold text-purple-800 ${fontClass(language)}`}>
                {selected}
              </h3>
              <button
                onClick={() => setSelected(null)}
                aria-label="Close"
                className="p-1.5 rounded-lg hover:bg-gray-100"
              >
                <X size={18} />
              </button>
            </div>

            {loadingWord ? (
              <div className="py-6 flex justify-center"><div className="spinner" /></div>
            ) : meaning ? (
              <div className="mt-2 space-y-2">
                {meaning.translation && (
                  <p className="text-xl font-bold text-green-700">{meaning.translation}</p>
                )}
                {meaning.transliteration && (
                  <p className="text-sm text-gray-500 italic">🔤 {meaning.transliteration}</p>
                )}
                {meaning.meaning_en && (
                  <p className="text-base text-gray-700">{meaning.meaning_en}</p>
                )}
                <div className="flex gap-2 pt-2">
                  <button onClick={() => speak(selected, language)} className="btn-primary !py-2 !px-4 !text-sm flex items-center gap-1.5">
                    <Volume2 size={16} /> 🔊
                  </button>
                  <button onClick={handleSave} className="btn-success !py-2 !px-4 !text-sm flex items-center gap-1.5">
                    <BookmarkPlus size={16} /> {t('saveWord', uiLanguage)}
                  </button>
                </div>
              </div>
            ) : null}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
