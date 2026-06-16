/**
 * components/Layout.tsx — App shell: top bar with child info + bottom nav.
 * Large touch targets and emoji icons keep it child-friendly.
 */
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { BarChart3, BookMarked, BookOpen, Gift, Home, LogOut, Star, Users } from 'lucide-react';
import { useAppStore } from '@/stores/appStore';
import { authApi } from '@/api/auth';
import { t } from '@/i18n';
import { LANGUAGE_NAMES, type Language } from '@/types/child';

const NAV_ITEMS = [
  { to: '/home', icon: Home, key: 'home' },
  { to: '/read', icon: BookOpen, key: 'read' },
  { to: '/lessons', icon: Star, key: 'lessons' },
  { to: '/vocabulary', icon: BookMarked, key: 'vocabulary' },
  { to: '/rewards', icon: Gift, key: 'rewards' },
  { to: '/dashboard', icon: BarChart3, key: 'dashboard' },
];

export default function Layout() {
  const { child, uiLanguage, setUiLanguage, reset } = useAppStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    authApi.logout();
    reset();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-dots pb-24">
      {/* ── Top bar ─────────────────────────────────────────── */}
      <header className="sticky top-0 z-40 glass-card rounded-none border-x-0 border-t-0 px-4 py-2.5 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-3xl" aria-hidden>{child?.avatar_emoji || '📚'}</span>
          <div>
            <p className="font-display font-extrabold text-lg leading-tight">{child?.name}</p>
            <div className="flex gap-2 items-center text-xs">
              <span className="badge badge-level">⭐ {t('level', uiLanguage)} {child?.level ?? 1}</span>
              {(child?.current_streak ?? 0) > 0 && (
                <span className="badge badge-streak">🔥 {child?.current_streak} {t('streak', uiLanguage)}</span>
              )}
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {/* UI language switcher */}
          <select
            aria-label="Interface language"
            className="rounded-xl border-2 border-purple-200 bg-white px-2 py-1.5 text-sm font-semibold focus-ring"
            value={uiLanguage}
            onChange={(e) => setUiLanguage(e.target.value as Language)}
          >
            {(Object.keys(LANGUAGE_NAMES) as Language[]).map((lang) => (
              <option key={lang} value={lang}>{LANGUAGE_NAMES[lang]}</option>
            ))}
          </select>
          <button
            onClick={() => navigate('/children')}
            title={t('switchChild', uiLanguage)}
            aria-label={t('switchChild', uiLanguage)}
            className="p-2 rounded-xl hover:bg-purple-100 transition-colors"
          >
            <Users size={20} className="text-purple-700" />
          </button>
          <button
            onClick={handleLogout}
            title={t('logout', uiLanguage)}
            aria-label={t('logout', uiLanguage)}
            className="p-2 rounded-xl hover:bg-red-100 transition-colors"
          >
            <LogOut size={20} className="text-red-500" />
          </button>
        </div>
      </header>

      {/* ── Page content ────────────────────────────────────── */}
      <main className="max-w-5xl mx-auto px-4 py-6">
        <Outlet />
      </main>

      {/* ── Bottom navigation (big buttons for small hands) ── */}
      <nav className="fixed bottom-0 inset-x-0 z-40 glass-card rounded-none border-x-0 border-b-0">
        <div className="max-w-5xl mx-auto grid grid-cols-6">
          {NAV_ITEMS.map(({ to, icon: Icon, key }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex flex-col items-center gap-0.5 py-2.5 text-xs font-bold transition-colors focus-ring ${
                  isActive ? 'text-purple-700' : 'text-gray-400 hover:text-purple-500'
                }`
              }
            >
              <Icon size={22} />
              <span className="truncate max-w-full px-1">{t(key, uiLanguage)}</span>
            </NavLink>
          ))}
        </div>
      </nav>
    </div>
  );
}
