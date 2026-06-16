/**
 * pages/LoginPage.tsx — Parent login.
 */
import { FormEvent, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { authApi } from '@/api/auth';
import { useAppStore } from '@/stores/appStore';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const setUser = useAppStore((s) => s.setUser);
  const navigate = useNavigate();

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!email.trim() || !password) {
      toast.error('Please fill in email and password');
      return;
    }
    setSubmitting(true);
    try {
      const tokens = await authApi.login({ email: email.trim(), password });
      if (tokens.user) setUser(tokens.user);
      else setUser(await authApi.getMe());
      toast.success('Welcome back! 👋');
      navigate('/children');
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      toast.error(detail || 'Login failed. Check your email and password.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-hero flex items-center justify-center p-4">
      <div className="glass-card w-full max-w-md p-8 animate-slide-up">
        <div className="text-center mb-6">
          <span className="text-6xl animate-float inline-block">📚</span>
          <h1 className="font-display text-3xl font-extrabold mt-2 text-purple-900">AI Reading Tutor</h1>
          <p className="text-gray-500 mt-1">Helping kids love reading, in 4 languages 🇮🇳</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4" noValidate>
          <div>
            <label htmlFor="email" className="block font-semibold text-sm mb-1">Email</label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              required
              className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="parent@example.com"
            />
          </div>
          <div>
            <label htmlFor="password" className="block font-semibold text-sm mb-1">Password</label>
            <input
              id="password"
              type="password"
              autoComplete="current-password"
              required
              className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
            />
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full disabled:opacity-60">
            {submitting ? 'Logging in...' : 'Log in 🚀'}
          </button>
        </form>

        <p className="text-center text-sm mt-6 text-gray-600">
          New here?{' '}
          <Link to="/register" className="font-bold text-purple-700 hover:underline">
            Create a parent account
          </Link>
        </p>
      </div>
    </div>
  );
}
