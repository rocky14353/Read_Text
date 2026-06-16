/**
 * pages/LessonsPage.tsx — Daily adaptive lesson:
 * words by difficulty, sentences, a short story, and practice buttons.
 */
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { CheckCircle2, Mic, Volume2 } from 'lucide-react';
import toast from 'react-hot-toast';
import { lessonsApi } from '@/api/learning';
import { useTTS } from '@/hooks/useTTS';
import { useAppStore } from '@/stores/appStore';
import { fontClass, t } from '@/i18n';
import type { DailyLesson } from '@/types/lesson';
import type { Language } from '@/types/child';

export default function LessonsPage() {
  const { child, uiLanguage, setReading } = useAppStore();
  const [lesson, setLesson] = useState<DailyLesson | null>(null);
  const [loading, setLoading] = useState(true);
  const [completing, setCompleting] = useState(false);
  const { speak } = useTTS();
  const navigate = useNavigate();

  useEffect(() => {
    if (!child) return;
    lessonsApi
      .getDaily(child.id)
      .then(setLesson)
      .catch(() => toast.error("Could not load today's lesson"))
      .finally(() => setLoading(false));
  }, [child]);

  if (!child) return null;

  /** Send any lesson text into the reading-practice flow. */
  const practiceText = (text: string) => {
    setReading({ text, language: (lesson?.language || child.preferred_language) as Language, sourceType: 'daily' });
    navigate('/practice');
  };

  const markComplete = async () => {
    if (!lesson) return;
    setCompleting(true);
    try {
      const res = await lessonsApi.complete(lesson.id);
      setLesson({ ...lesson, is_completed: true, xp_earned: res?.xp_earned ?? lesson.xp_earned });
      toast.success(`Lesson complete! 🎉 +${res?.xp_earned ?? 20} XP`);
    } catch {
      toast.error('Could not complete the lesson');
    } finally {
      setCompleting(false);
    }
  };

  if (loading) return <div className="flex justify-center py-20"><div className="spinner" /></div>;
  if (!lesson) return <p className="text-center text-gray-500 py-20">No lesson available today 😴</p>;

  const lang = lesson.language;
  const difficultyEmoji = { beginner: '🌱', medium: '🌿', hard: '🌳' }[lesson.difficulty] ?? '🌱';

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h1 className="font-display text-3xl font-extrabold text-purple-900">🎯 {t('dailyLesson', uiLanguage)}</h1>
        <p className="text-gray-500 mt-1 capitalize">
          {difficultyEmoji} {lesson.difficulty} · {new Date(lesson.date).toLocaleDateString()}
          {lesson.is_completed && <span className="ml-2 text-green-600 font-bold">✅ Done!</span>}
        </p>
      </div>

      {/* ── Words ──────────────────────────────────────────── */}
      {(lesson.content?.words?.length ?? 0) > 0 && (
        <motion.section initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-6">
          <h2 className="font-display text-xl font-extrabold mb-4">🔤 Words to learn</h2>
          <div className="flex flex-wrap gap-3">
            {lesson.content.words.map((word, i) => (
              <button
                key={`${word}-${i}`}
                onClick={() => speak(word, lang)}
                className={`px-4 py-2.5 rounded-2xl bg-purple-100 text-purple-800 font-bold text-lg hover-scale focus-ring flex items-center gap-2 ${fontClass(lang)}`}
              >
                {word} <Volume2 size={16} className="opacity-60" />
              </button>
            ))}
          </div>
          <button onClick={() => practiceText(lesson.content.words.join(' '))} className="btn-primary !py-2.5 mt-4 flex items-center gap-2">
            <Mic size={18} /> Practice these words
          </button>
        </motion.section>
      )}

      {/* ── Sentences ──────────────────────────────────────── */}
      {(lesson.content?.sentences?.length ?? 0) > 0 && (
        <motion.section initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="glass-card p-6">
          <h2 className="font-display text-xl font-extrabold mb-4">📝 Sentences</h2>
          <ul className="space-y-3">
            {lesson.content.sentences.map((sentence, i) => (
              <li key={i} className="flex items-center justify-between gap-3 bg-white/60 rounded-2xl p-3">
                <span className={`text-lg ${fontClass(lang)}`}>{sentence}</span>
                <span className="flex gap-1.5 shrink-0">
                  <button onClick={() => speak(sentence, lang)} aria-label="Listen" className="p-2 rounded-xl hover:bg-purple-100">
                    <Volume2 size={18} className="text-purple-600" />
                  </button>
                  <button onClick={() => practiceText(sentence)} aria-label="Practice" className="p-2 rounded-xl hover:bg-green-100">
                    <Mic size={18} className="text-green-600" />
                  </button>
                </span>
              </li>
            ))}
          </ul>
        </motion.section>
      )}

      {/* ── Story ──────────────────────────────────────────── */}
      {lesson.content?.story && (
        <motion.section initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="glass-card p-6">
          <h2 className={`font-display text-xl font-extrabold mb-2 ${fontClass(lang)}`}>
            📖 {lesson.content.story.title}
          </h2>
          <p className={`text-lg leading-relaxed ${fontClass(lang)}`}>{lesson.content.story.text}</p>
          <div className="flex gap-3 mt-4">
            <button onClick={() => speak(lesson.content.story!.text, lang)} className="btn-primary !py-2.5 flex items-center gap-2">
              <Volume2 size={18} /> {t('readAloud', uiLanguage)}
            </button>
            <button onClick={() => practiceText(lesson.content.story!.text)} className="btn-success !py-2.5 flex items-center gap-2">
              <Mic size={18} /> {t('practice', uiLanguage)}
            </button>
          </div>
        </motion.section>
      )}

      {/* ── Complete button ────────────────────────────────── */}
      {!lesson.is_completed && (
        <button onClick={markComplete} disabled={completing} className="btn-success w-full !py-4 !text-xl flex items-center justify-center gap-2 disabled:opacity-60">
          <CheckCircle2 size={24} /> {completing ? '...' : 'I finished my lesson! 🎉'}
        </button>
      )}
    