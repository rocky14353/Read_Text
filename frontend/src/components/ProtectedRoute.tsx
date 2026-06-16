/**
 * components/ProtectedRoute.tsx — Route guards.
 * RequireAuth: redirects to /login when no token.
 * RequireChild: redirects to /children when no child profile selected.
 */
import { useEffect, useState } from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { useAppStore } from '@/stores/appStore';
import { authApi } from '@/api/auth';
import { childrenApi } from '@/api/children';

export function RequireAuth() {
  const { user, setUser } = useAppStore();
  const [checking, setChecking] = useState(!user);
  const hasToken = !!localStorage.getItem('access_token');

  useEffect(() => {
    // Restore user session on page refresh
    if (!user && hasToken) {
      authApi
        .getMe()
        .then(setUser)
        .catch(() => localStorage.removeItem('access_token'))
        .finally(() => setChecking(false));
    } else {
      setChecking(false);
    }
  }, [user, hasToken, setUser]);

  if (!hasToken) return <Navigate to="/login" replace />;
  if (checking) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="spinner" aria-label="Loading" />
      </div>
    );
  }
  return <Outlet />;
}

export function RequireChild() {
  const { child, setChild } = useAppStore();
  const [checking, setChecking] = useState(!child);
  const savedChildId = localStorage.getItem('current_child_id');

  useEffect(() => {
    // Restore selected child on refresh
    if (!child && savedChildId) {
      childrenApi
        .get(savedChildId)
        .then(setChild)
        .catch(() => localStorage.removeItem('current_child_id'))
        .finally(() => setChecking(false));
    } else {
      setChecking(false);
    }
  }, [child, savedChildId, setChild]);

  if (!savedChildId && !child) return <Navigate to="/children" replace />;
  if (checking) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="spinner" aria-label="Loading" />
      </div>
    );
  }
  if (!child) return <Navigate to="/children" replace />;
  return <Outlet />;
}
