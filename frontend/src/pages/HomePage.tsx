/**
 * pages/HomePage.tsx — Child home: greeting, streak, quick actions, daily lesson teaser.
 */
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAppStore } from '@/stores/appStore';
import { lessonsApi } from '@/api/learning';
import { t } from '@/i18n';
import type { DailyLesson } from '@/types/lesson';

const QUICK_ACTIONS = [
  { to: '/read', emoji: '📖', key: 'startReading', gradient: 'var(--gradient-main)' },
  { to: '/lessons', emoji: '🎯', key: 'dailyLesson', gradient: 'var(--gradient-sunset)' },
  { to: '/vocabulary', emoji: '📚', key: 'vocabulary', gradient: 'var(--gradient-forest)' },
  { to: '/rewards', emoji: '🏆', key: 'rewards', gradient: 'var(--gradient-sky)' },
];

export default function HomePage() {
  const { child, uiLanguage } = useAppStore();
  const [lesson, setLesson] = useState<DailyLesson | null>(null);

  useEffect(() => {
    if (child) {
      lessonsApi.getDaily(child.id).then(setLesson).catch(() => {});
    }
  }, [child]);

  if (!child) return null;

  const xpInLevel = child.total_xp % 100;

  return (
    <div className="space-y-6">
      {/* ── Greeting ────────────────────────────────────────── */}
      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-6 text-center">
        <span className="text-6xl inline-block animate-float">{child.avatar_emoji}</span>
        <h1 className="font-display text-3xl font-extrabold mt-2 text-purple-900">
          Hi {child.name}! 👋
        </h1>
        <p className="text-gray-500 mt-1">Ready for a reading adventure?</p>

        {/* Level progress */}
        <div className="mt-4 max-w-sm mx-auto">
          <div className="flex justify-between text-sm font-bold text-purple-700 mb-1">
            <span>⭐ {t('level', uiLanguage)} {child.level}</span>
            <span>{xpInLevel}/100 {t('xp', uiLanguage)}</span>
          </div>
          <div className="progress-bar-track">
            <div className="progress-bar-fill" style={{ width: `${xpInLevel}%` }} />
          </div>
        </div>

        {child.current_streak > 0 && (
          <p className="mt-3 text-lg font-bold text-orange-500">
            🔥 {child.current_streak} {t('streak', uiLanguage)}!
          </p>
        )}
      </motion.div>

      {/* ── Quick actions ──────────────────────────────────── */}
      <div className="grid grid-cols-2 gap-4">
        {QUICK_ACTIONS.map(({ to, emoji, key, gradient }, i) => (
          <motion.div key={to} initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.1 + i * 0.07 }}>
            <Link
              to={to}
              className="block rounded-4xl p-6 text-center text-white font-display font-extrabold text-lg shadow-child hover-lift focus-ring"
              style={{ background: gradient }}
            >
              <span className="text-5xl block mb-2">{emoji}</span>
              {t(key, uiLanguage)}
            </Link>
          </motion.div>
        ))}
      </div>

      {/* ── Daily lesson teaser ────────────────────────────── */}
      {lesson && !lesson.is_completed && (
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }} className="glass-card p-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-extrabold">🎯 {t('dailyLesson', uiLanguage)}</h2>
              <p className="text-gray-500 text-sm mt-1 capitalize">
                {lesson.difficulty} · {lesson.content?.words?.length ?? 0} words
                {lesson.content?.story ? ' · 1 story' : ''}
              </p>
            </div>
            <Link to="/lessons" className="btn-fun !py-2.5">Go! →</Link>
          </div>
        </motion.div>
      )}
    </div>
  );
}
