/**
 * pages/DashboardPage.tsx — Parent analytics dashboard.
 * Weekly/monthly toggle, stat cards, reading-time and session charts,
 * badge history. Built with Recharts.
 */
import { useEffect, useState } from 'react';
import {
  Bar, BarChart, CartesianGrid, Line, LineChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts';
import toast from 'react-hot-toast';
import { dashboardApi } from '@/api/learning';
import { useAppStore } from '@/stores/appStore';
import { t } from '@/i18n';
import type { Analytics } from '@/types/lesson';

type Period = 'weekly' | 'monthly';

function StatCard({ emoji, label, value }: { emoji: string; label: string; value: string | number }) {
  return (
    <div className="glass-card p-4 text-center">
      <span className="text-3xl block">{emoji}</span>
      <p className="font-display text-2xl font-extrabold text-purple-900 mt-1">{value}</p>
      <p className="text-xs text-gray-500 font-semibold">{label}</p>
    </div>
  );
}

export default function DashboardPage() {
  const { child, uiLanguage } = useAppStore();
  const [period, setPeriod] = useState<Period>('weekly');
  const [data, setData] = useState<Analytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!child) return;
    setLoading(true);
    const fetcher = period === 'weekly' ? dashboardApi.weekly : dashboardApi.monthly;
    fetcher(child.id)
      .then(setData)
      .catch(() => toast.error('Could not load analytics'))
      .finally(() => setLoading(false));
  }, [child, period]);

  if (!child) return null;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <h1 className="font-display text-2xl md:text-3xl font-extrabold text-purple-900">
          📊 {t('dashboard', uiLanguage)}
        </h1>
        <div className="flex rounded-2xl overflow-hidden border-2 border-purple-200">
          {(['weekly', 'monthly'] as Period[]).map((p) => (
            <button
              key={p}
              onClick={() => setPeriod(p)}
              className={`px-4 py-2 font-bold text-sm capitalize transition-colors ${
                period === p ? 'bg-purple-600 text-white' : 'bg-white text-purple-700 hover:bg-purple-50'
              }`}
            >
              {p}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center py-16"><div className="spinner" /></div>
      ) : !data ? (
        <p className="text-center text-gray-500 py-16">No data yet — start reading! 📖</p>
      ) : (
        <>
          {/* ── Stat cards ───────────────────────────────────── */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <StatCard emoji="⏱️" label="Reading minutes" value={Math.round(data.total_reading_minutes)} />
            <StatCard emoji="🎯" label="Avg accuracy" value={`${Math.round(data.average_accuracy)}%`} />
            <StatCard emoji="📖" label="Sessions" value={data.total_sessions} />
            <StatCard emoji="🔥" label="Current streak" value={data.current_streak} />
            <StatCard emoji="⭐" label="Level" value={data.level} />
            <StatCard emoji="⚡" label="Total XP" value={data.total_xp} />
            <StatCard emoji="📚" label="Words learned" value={data.vocabulary_total} />
            <StatCard emoji="🏆" label="Longest streak" value={data.longest_streak} />
          </div>

          {/* ── Reading time chart ───────────────────────────── */}
          <div className="glass-card p-5">
            <h2 className="font-display font-extrabold text-lg mb-3">⏱️ Daily reading time (minutes)</h2>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={data.daily_data}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e9d5ff" />
                <XAxis dataKey="day" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} allowDecimals={false} />
                <Tooltip
                  contentStyle={{ borderRadius: 16, border: '2px solid #e9d5ff', fontWeight: 600 }}
                  formatter={(v) => [`${Math.round(Number(v))} min`, 'Reading time']}
                />
                <Bar dataKey="duration_minutes" fill="#a855f7" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* ── Sessions chart ───────────────────────────────── */}
          <div className="glass-card p-5">
            <h2 className="font-display font-extrabold text-lg mb-3">📖 Practice sessions per day</h2>
            <ResponsiveContainer width="100%" height={240}>
              <LineChart data={data.daily_data}>
                <CartesianGrid strokeDasharray="3 3" stroke="#bbf7d0" />
                <XAxis dataKey="day" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} allowDecimals={false} />
                <Tooltip
                  contentStyle={{ borderRadius: 16, border: '2px solid #bbf7d0', fontWeight: 600 }}
                  formatter={(v) => [Number(v), 'Sessions']}
                />
                <Line type="monotone" dataKey="sessions" stroke="#22c55e" strokeWidth={3} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* ── Badges earned ────────────────────────────────── */}
          {(data.badges?.length ?? 0) > 0 && (
            <div className="glass-card p-5">
              <h2 className="font-display font-extrabold text-lg mb-3">🏅 Recent badges</h2>
              <div className="flex flex-wrap gap-3">
                {data.badges.map((b, i) => (
                  <div key={i} className="flex items-center gap-2 bg-white/70 rounded-2xl px-3 py-2">
                    <span className="text-2xl">{b.emoji}</span>
                    <div>
                      <p className="font-bold text-sm">{b.name}</p>
                      <p className="text-xs text-gray-400">{new Date(b.earned_at).toLocaleDateString()}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
