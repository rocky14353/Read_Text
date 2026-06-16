/**
 * App.tsx — Route definitions.
 * Lazy-loaded pages keep the initial bundle small (performance on older PCs).
 */
import { Suspense, lazy } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import { RequireAuth, RequireChild } from '@/components/ProtectedRoute';
import Layout from '@/components/Layout';

// Lazy page imports — each becomes its own chunk
const LoginPage = lazy(() => import('@/pages/LoginPage'));
const RegisterPage = lazy(() => import('@/pages/RegisterPage'));
const ChildSelectPage = lazy(() => import('@/pages/ChildSelectPage'));
const HomePage = lazy(() => import('@/pages/HomePage'));
const InputPage = lazy(() => import('@/pages/InputPage'));
const ReadingPage = lazy(() => import('@/pages/ReadingPage'));
const PracticePage = lazy(() => import('@/pages/PracticePage'));
const LessonsPage = lazy(() => import('@/pages/LessonsPage'));
const VocabularyPage = lazy(() => import('@/pages/VocabularyPage'));
const RewardsPage = lazy(() => import('@/pages/RewardsPage'));
const DashboardPage = lazy(() => import('@/pages/DashboardPage'));

function PageLoader() {
  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="spinner" aria-label="Loading page" />
    </div>
  );
}

export default function App() {
  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        {/* Public */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        {/* Authenticated */}
        <Route element={<RequireAuth />}>
          <Route path="/children" element={<ChildSelectPage />} />

          {/* Requires a selected child profile */}
          <Route element={<RequireChild />}>
            <Route element={<Layout />}>
              <Route path="/home" element={<HomePage />} />
              <Route path="/read" element={<InputPage />} />
              <Route path="/reading" element={<ReadingPage />} />
              <Route path="/practice" element={<PracticePage />} />
              <Route path="/lessons" element={<LessonsPage />} />
              <Route path="/vocabulary" element={<VocabularyPage />} />
              <Route path="/rewards" element={<RewardsPage />} />
              <Route path="/dashboard" element={<DashboardPage />} />
            </Route>
          </Route>
        </Route>

        {/* Fallbacks */}
        <Route path="/" element={<Navigate to="/home" replace />} />
        <Route path="*" element={<Navigate to="/home" replace />} />
      </Routes>
    </Suspense>
  );
}
