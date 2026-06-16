/**
 * pages/RegisterPage.tsx — Parent account creation with client-side validation.
 */
import { FormEvent, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { authApi } from '@/api/auth';
import { useAppStore } from '@/stores/appStore';

export default function RegisterPage() {
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const setUser = useAppStore((s) => s.setUser);
  const navigate = useNavigate();

  const validate = (): string | null => {
    if (fullName.trim().length < 2) return 'Please enter your name';
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) return 'Please enter a valid email';
    if (password.length < 8) return 'Password must be at least 8 characters';
    if (password !== confirm) return 'Passwords do not match';
    return null;
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const error = validate();
    if (error) {
      toast.error(error);
      return;
    }
    setSubmitting(true);
    try {
      await authApi.register({ email: email.trim(), password, full_name: fullName.trim() });
      // Auto-login after registration
      const tokens = await authApi.login({ email: email.trim(), password });
      if (tokens.user) setUser(tokens.user);
      else setUser(await authApi.getMe());
      toast.success('Account created! 🎉');
      navigate('/children');
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      toast.error(typeof detail === 'string' ? detail : 'Registration failed. Try a different email.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-hero flex items-center justify-center p-4">
      <div className="glass-card w-full max-w-md p-8 animate-slide-up">
        <div className="text-center mb-6">
          <span className="text-6xl animate-float inline-block">🌟</span>
          <h1 className="font-display text-3xl font-extrabold mt-2 text-purple-900">Create Account</h1>
          <p className="text-gray-500 mt-1">One parent account, profiles for every child</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4" noValidate>
          <div>
            <label htmlFor="name" className="block font-semibold text-sm mb-1">Your name</label>
            <input
              id="name" type="text" autoComplete="name" required
              className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
              value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Rakesh Varma"
            />
          </div>
          <div>
            <label htmlFor="email" className="block font-semibold text-sm mb-1">Email</label>
            <input
              id="email" type="email" autoComplete="email" required
              className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
              value={email} onChange={(e) => setEmail(e.target.value)} placeholder="parent@example.com"
            />
          </div>
          <div>
            <label htmlFor="password" className="block font-semibold text-sm mb-1">Password (min. 8 characters)</label>
            <input
              id="password" type="password" autoComplete="new-password" required minLength={8}
              className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
              value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••"
            />
          </div>
          <div>
            <label htmlFor="confirm" className="block font-semibold text-sm mb-1">Confirm password</label>
            <input
              id="confirm" type="password" autoComplete="new-password" required
              className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
              value={confirm} onChange={(e) => setConfirm(e.target.value)} placeholder="••••••••"
            />
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full disabled:opacity-60">
            {submitting ? 'Creating account...' : 'Sign up ✨'}
          </button>
        </form>

        <p className="text-center text-sm mt-6 text-gray-600">
          Already have an account?{' '}
          <Link to="/login" className="font-bold text-purple-700 hover:underline">Log in</Link>
        </p>
      </div>
    </div>
  );
}
