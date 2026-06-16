/**
 * pages/PracticePage.tsx — Reading practice:
 * 1. Child sees the text and taps "Start Reading"
 * 2. Microphone records their voice
 * 3. Audio goes to Whisper on the backend; results come back scored
 * 4. Mistakes highlighted word-by-word + stars, XP, badges, encouragement
 */
import { useEffect, useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Mic, RotateCcw, Square, Volume2 } from 'lucide-react';
import toast from 'react-hot-toast';
import { ConfettiBurst, StarRow } from '@/components/Celebration';
import { practiceApi } from '@/api/learning';
import { childrenApi } from '@/api/children';
import { useRecorder } from '@/hooks/useRecorder';
import { useTTS } from '@/hooks/useTTS';
import { useAppStore } from '@/stores/appStore';
import { fontClass, t } from '@/i18n';
import type { PracticeResult } from '@/types/lesson';

type Phase = 'ready' | 'recording' | 'checking' | 'results';

const STATUS_CLASS: Record<string, string> = {
  correct: 'word-correct',
  wrong: 'word-wrong',
  skipped: 'word-skipped',
  repeated: 'word-repeated',
};

const RECORDER_MESSAGES: Record<string, string> = {
  denied: '🎤 Microphone is blocked. Please allow microphone access in your browser settings.',
  unsupported: '😕 This browser cannot record audio. Try Chrome, Edge, or Firefox.',
  'no-mic': '🎤 No microphone found. Please plug one in!',
  unknown: 'Something went wrong with the microphone. Try again!',
};

export default function PracticePage() {
  const { reading, child, uiLanguage, setChild } = useAppStore();
  const [phase, setPhase] = useState<Phase>('ready');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [result, setResult] = useState<PracticeResult | null>(null);
  const recorder = useRecorder();
  const { speak } = useTTS();
  const navigate = useNavigate();

  // Surface recorder errors as friendly toasts
  useEffect(() => {
    if (recorder.error) toast.error(RECORDER_MESSAGES[recorder.error]);
  }, [recorder.error]);

  if (!reading || !child) return <Navigate to="/read" replace />;

  const startPractice = async () => {
    try {
      // Create session first so the backend knows the expected text
      const session = await practiceApi.start(child.id, reading.text, reading.language, reading.sourceType);
      setSessionId(session.session_id);
      const ok = await recorder.start();
      if (ok) setPhase('recording');
    } catch {
      toast.error('Could not start the practice session. Is the backend running?');
    }
  };

  const finishPractice = async () => {
    setPhase('checking');
    const audio = await recorder.stop();
    if (!audio) {
      toast("I didn't hear anything 🤫 Try reading a little louder!", { icon: '🎤' });
      setPhase('ready');
      return;
    }
    if (!sessionId) {
      setPhase('ready');
      return;
    }
    try {
      const res = await practiceApi.submit(sessionId, audio);
      setResult(res);
      setPhase('results');
      // Refresh child stats (XP / level / streak) in the header
      childrenApi.get(child.id).then(setChild).catch(() => {});
      if (res.leveled_up) toast.success(`🎉 Level up! You are now level ${res.new_level}!`, { duration: 5000 });
      res.badges_earned?.forEach((b) => toast.success(`${b.emoji} New badge: ${b.name}!`, { duration: 5000 }));
    } catch {
      toast.error('Could not check your reading. Please try again!');
      setPhase('ready');
    }
  };

  const retry = () => {
    setResult(null);
    setSessionId(null);
    setPhase('ready');
  };

  // Map word positions to highlight classes for results view
  const statusByPosition: Record<number, string> = {};
  result?.word_results?.forEach((w) => {
    statusByPosition[w.position] = STATUS_CLASS[w.status] ?? '';
  });

  const words = reading.text.split(/\s+/).filter(Boolean);

  return (
    <div className="space-y-6">
      {phase === 'results' && (result?.stars ?? 0) >= 2 && <ConfettiBurst />}

      <h1 className="font-display text-3xl font-extrabold text-center text-purple-900">
        🎤 {t('practice', uiLanguage)}
      </h1>

      {/* ── The text to read ───────────────────────────────── */}
      <div className="glass-card p-6">
        <p className={`text-2xl md:text-3xl leading-relaxed ${fontClass(reading.language)}`}>
          {words.map((word, i) => (
            <span key={i}>
              <span className={statusByPosition[i] ?? ''} title={result?.word_results?.[i]?.spoken ?? undefined}>
                {word}
              </span>{' '}
            </span>
          ))}
        </p>
        {phase === 'results' && (
          <div className="flex flex-wrap gap-3 mt-4 text-xs font-semibold">
            <span className="word-correct">correct</span>
            <span className="word-wrong">wrong</span>
            <span className="word-skipped">skipped</span>
            <span className="word-repeated">repeated</span>
          </div>
        )}
      </div>

      {/* ── Ready ──────────────────────────────────────────── */}
      {phase === 'ready' && (
        <div className="text-center space-y-4">
          <button
            onClick={() => speak(reading.text, reading.language)}
            className="btn-primary !py-3 flex items-center gap-2 mx-auto"
          >
            <Volume2 size={20} /> {t('readAloud', uiLanguage)} first 👂
          </button>
          <motion.button
            whileTap={{ scale: 0.95 }}
            onClick={startPractice}
            className="btn-success !py-6 !px-10 !text-2xl font-display flex items-center gap-3 mx-auto"
          >
            <Mic size={30} /> {t('startRecording', uiLanguage)}
          </motion.button>
        </div>
      )}

      {/* ── Recording ──────────────────────────────────────── */}
      {phase === 'recording' && (
        <div className="glass-card p-8 text-center space-y-4">
          <div className="recording-pulse w-20 h-20 rounded-full bg-red-500 flex items-center justify-center mx-auto">
            <Mic size={36} className="text-white" />
          </div>
          <p className="font-bold text-lg text-purple-800 animate-pulse">{t('recording', uiLanguage)}</p>
          <p className="text-3xl font-display font-extrabold text-gray-700">
            {Math.floor(recorder.elapsed / 60)}:{String(recorder.elapsed % 60).padStart(2, '0')}
          </p>
          <button onClick={finishPractice} className="btn-fun !py-4 !px-8 !text-xl flex items-center gap-2 mx-auto">
            <Square size={22} /> {t('stopRecording', uiLanguage)}
          </button>
        </div>
      )}

      {/* ── Checking ───────────────────────────────────────── */}
      {phase === 'checking' && (
        <div className="glass-card p-10 text-center">
          <div className="spinner mx-auto" />
          <p className="mt-4 font-bold text-purple-700 animate-pulse">{t('checking', uiLanguage)} 🤖</p>
          <p className="text-sm text-gray-400 mt-2">This can take up to a minute on your computer</p>
        </div>
      )}

      {/* ── Results ────────────────────────────────────────── */}
      {phase === 'results' && result && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
          <div className="glass-card p-6 text-center space-y-3">
            <StarRow count={result.stars} />
            <p className="font-display text-4xl font-extrabold text-purple-900">
              {Math.round(result.accuracy_score)}%
            </p>
            <p className="text-gray-500 font-semibold">
              ✅ {result.words_correct}/{result.words_total} words · ⚡ +{result.xp_earned} {t('xp', uiLanguage)}
              {result.streak > 0 && <> · 🔥 {result.streak}</>}
            </p>
            {result.feedback?.map((f, i) => (
              <p key={i} className="text-lg font-bold text-green-600">{f}</p>
            ))}
          </div>

          <div className="flex gap-3">
            <button onClick={retry} className="btn-primary flex-1 flex items-center justify-center gap-2">
              <RotateCcw size={20} /> {t('tryAgain', uiLanguage)}
            </button>
            <button onClick={() => navigate('/home')} className="btn-success flex-1">
              {t('home', uiLanguage)} 🏠
            </button>
          </div>
        </motion.div>
      )}
    </div>
  );
}
