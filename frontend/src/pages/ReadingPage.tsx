/**
 * pages/ReadingPage.tsx — Display extracted/typed text.
 * Features: read-aloud (TTS), tap-word meanings, full translation panel,
 * and a big "Start Reading Practice" button.
 */
import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Languages, Mic, Volume2, VolumeX } from 'lucide-react';
import toast from 'react-hot-toast';
import WordTokens from '@/components/WordTokens';
import { contentApi } from '@/api/content';
import { useTTS } from '@/hooks/useTTS';
import { useAppStore } from '@/stores/appStore';
import { fontClass, t } from '@/i18n';
import { LANGUAGE_NAMES, type Language } from '@/types/child';
import type { TranslationResult } from '@/types/lesson';

export default function ReadingPage() {
  const { reading, child, uiLanguage } = useAppStore();
  const { speak, stop, speaking, loading: ttsLoading } = useTTS();
  const [targetLang, setTargetLang] = useState<Language>(
    child?.preferred_language === reading?.language ? 'en' : child?.preferred_language || 'en'
  );
  const [translation, setTranslation] = useState<TranslationResult | null>(null);
  const [translating, setTranslating] = useState(false);
  const navigate = useNavigate();

  // No content? Go pick some.
  if (!reading) return <Navigate to="/read" replace />;

  const handleTranslate = async () => {
    if (reading.language === targetLang) {
      toast('Pick a different language to translate into 😄', { icon: '🌐' });
      return;
    }
    setTranslating(true);
    setTranslation(null);
    try {
      const result = await contentApi.translate(reading.text, reading.language, targetLang);
      result.warnings?.forEach((w) => toast(w, { icon: '⚠️' }));
      setTranslation(result);
    } catch {
      toast.error('Translation failed. The language model may still be downloading.');
    } finally {
      setTranslating(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="font-display text-2xl font-extrabold text-purple-900">
          📜 {LANGUAGE_NAMES[reading.language] ?? reading.language}
        </h1>
        <div className="flex gap-2">
          {/* Read aloud / stop */}
          <button
            onClick={() => (speaking ? stop() : speak(reading.text, reading.language))}
            disabled={ttsLoading}
            className="btn-primary !py-2.5 flex items-center gap-2 disabled:opacity-60"
          >
            {speaking ? <VolumeX size={18} /> : <Volume2 size={18} />}
            {ttsLoading ? '...' : speaking ? t('stopReading', uiLanguage) : t('readAloud', uiLanguage)}
          </button>
        </div>
      </div>

      {/* ── The text, word by word ─────────────────────────── */}
      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-6">
        <WordTokens text={reading.text} language={reading.language} />
      </motion.div>

      {/* ── Translation panel ──────────────────────────────── */}
      <div className="glass-card p-6 space-y-4">
        <div className="flex items-center gap-3 flex-wrap">
          <Languages className="text-purple-600" size={22} />
          <span className="font-bold">{t('translateTo', uiLanguage)}:</span>
          <select
            value={targetLang}
            onChange={(e) => setTargetLang(e.target.value as Language)}
            className="rounded-xl border-2 border-purple-200 px-3 py-2 font-semibold focus:border-purple-500 focus:outline-none"
            aria-label="Translation target language"
          >
            {(Object.keys(LANGUAGE_NAMES) as Language[])
              .filter((lang) => lang !== reading.language)
              .map((lang) => (
                <option key={lang} value={lang}>{LANGUAGE_NAMES[lang]}</option>
              ))}
          </select>
          <button onClick={handleTranslate} disabled={translating} className="btn-fun !py-2 disabled:opacity-60">
            {translating ? 'Translating...' : 'Go! 🌐'}
          </button>
        </div>

        {translating && <div className="flex justify-center py-4"><div className="spinner" /></div>}

        {translation && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-2 border-t-2 border-purple-100 pt-4">
            <p className={`text-xl leading-relaxed ${fontClass(targetLang)}`}>{translation.translated}</p>
            {translation.transliteration && (
              <p className="text-sm text-gray-500 italic">🔤 {translation.transliteration}</p>
            )}
            <button
              onClick={() => speak(translation.translated, targetLang)}
              className="btn-primary !py-2 !px-4 !text-sm flex items-center gap-1.5"
            >
              <Volume2 size={16} /> 🔊
            </button>
          </motion.div>
        )}
      </div>

      {/* ── Start practice CTA ─────────────────────────────── */}
      <motion.button
        whileTap={{ scale: 0.97 }}
        onClick={() => {
          stop();
          navigate('/practice');
        }}
        className="btn-success w-full !py-5 !text-2xl font-display flex items-center justify-center gap-3"
      >
        <Mic size={28} /> {t('startReading', uiLanguage)} 🎤
      </motion.button>
    </div>
  );
}
