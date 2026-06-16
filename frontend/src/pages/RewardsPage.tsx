/**
 * pages/RewardsPage.tsx — Badges and rewards gallery with claim action.
 */
import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { rewardsApi } from '@/api/learning';
import { childrenApi } from '@/api/children';
import { useAppStore } from '@/stores/appStore';
import { t } from '@/i18n';
import type { Reward } from '@/types/lesson';

export default function RewardsPage() {
  const { child, uiLanguage, setChild } = useAppStore();
  const [rewards, setRewards] = useState<Reward[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!child) return;
    rewardsApi
      .list(child.id)
      .then((data) => setRewards(Array.isArray(data) ? data : []))
      .catch(() => toast.error('Could not load rewards'))
      .finally(() => setLoading(false));
  }, [child]);

  if (!child) return null;

  const claim = async (reward: Reward) => {
    try {
      await rewardsApi.claim(reward.id);
      setRewards((prev) => prev.map((r) => (r.id === reward.id ? { ...r, is_claimed: true } : r)));
      toast.success(`${reward.badge_emoji} Claimed +${reward.xp_value} XP!`);
      childrenApi.get(child.id).then(setChild).catch(() => {});
    } catch {
      toast.error('Could not claim the reward');
    }
  };

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h1 className="font-display text-3xl font-extrabold text-purple-900">🏆 {t('rewards', uiLanguage)}</h1>
        <p className="text-gray-500 mt-1">
          ⭐ {t('level', uiLanguage)} {child.level} · ⚡ {child.total_xp} {t('xp', uiLanguage)} · 🔥 best streak {child.longest_streak}
        </p>
      </div>

      {loading ? (
        <div className="flex justify-center py-16"><div className="spinner" /></div>
      ) : rewards.length === 0 ? (
        <div className="glass-card p-10 text-center">
          <span className="text-6xl block animate-bounce-slow">🎁</span>
          <p className="font-bold text-lg mt-3 text-gray-600">No badges yet — keep reading!</p>
          <p className="text-gray-400 text-sm mt-1">Finish reading practice and daily lessons to earn badges.</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {rewards.map((reward, i) => (
            <motion.div
              key={reward.id}
              initial={{ opacity: 0, scale: 0.85 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: Math.min(i * 0.06, 0.6) }}
              className="glass-card p-5 text-center hover-lift"
            >
              <span className="text-5xl block animate-star-pop">{reward.badge_emoji}</span>
              <p className="font-display font-extrabold mt-2">{reward.badge_name}</p>
              <p className="text-xs text-gray-500 mt-1">{reward.description}</p>
              {reward.is_claimed ? (
                <span className="badge bg-green-100 text-green-700 mt-3">✅ Claimed</span>
              ) : (
                <button onClick={() => claim(reward)} className="btn-fun !py-1.5 !px-4 !text-sm mt-3">
                  Claim +{reward.xp_value} XP
                </button>
              )}
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
