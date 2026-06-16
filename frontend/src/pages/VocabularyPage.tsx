/**
 * pages/VocabularyPage.tsx — Saved words with meanings and audio replay.
 */
import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Volume2 } from 'lucide-react';
import toast from 'react-hot-toast';
import { vocabularyApi } from '@/api/learning';
import { useTTS } from '@/hooks/useTTS';
import { useAppStore } from '@/stores/appStore';
import { fontClass, t } from '@/i18n';
import { LANGUAGE_NAMES, type Language } from '@/types/child';

interface VocabItem {
  id: string;
  word: string;
  language: string;
  meaning: string;
  translation: string;
  times_practiced: number;
  created_at?: string;
}

export default function VocabularyPage() {
  const { child, uiLanguage } = useAppStore();
  const [items, setItems] = useState<VocabItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>('all');
  const { speak } = useTTS();

  useEffect(() => {
    if (!child) return;
    vocabularyApi
      .list(child.id)
      .then((data) => setItems(Array.isArray(data) ? data : data?.items ?? []))
      .catch(() => toast.error('Could not load your words'))
      .finally(() => setLoading(false));
  }, [child]);

  const filtered = filter === 'all' ? items : items.filter((i) => i.language === filter);
  const languages = Array.from(new Set(items.map((i) => i.language)));

  return (
    <div className="space-y-6">
      <h1 className="font-display text-3xl font-extrabold text-center text-purple-900">
        📚 {t('vocabulary', uiLanguage)}
      </h1>

      {/* Language filter */}
      {languages.length > 1 && (
        <div className="flex justify-center gap-2 flex-wrap">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-2xl font-bold text-sm ${filter === 'all' ? 'bg-purple-600 text-white' : 'glass-card'}`}
          >
            All ({items.length})
          </button>
          {languages.map((lang) => (
            <button
              key={lang}
              onClick={() => setFilter(lang)}
              className={`px-4 py-2 rounded-2xl font-bold text-sm ${filter === lang ? 'bg-purple-600 text-white' : 'glass-card'}`}
            >
              {LANGUAGE_NAMES[lang as Language] ?? lang}
            </button>
          ))}
        </div>
      )}

      {loading ? (
        <div className="flex justify-center py-16"><div className="spinner" /></div>
      ) : filtered.length === 0 ? (
        <div className="glass-card p-10 text-center">
          <span className="text-6xl block">🐣</span>
          <p className="font-bold text-lg mt-3 text-gray-600">No words saved yet!</p>
          <p className="text-gray-400 text-sm mt-1">Tap on words while reading to save them here.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filtered.map((item, i) => (
            <motion.div
              key={item.id}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: Math.min(i * 0.04, 0.5) }}
              className="glass-card p-5 hover-lift"
            >
              <div className="flex items-start justify-between">
                <h3 className={`font-display text-2xl font-extrabold text-purple-800 ${fontClass(item.language)}`}>
                  {item.word}
                </h3>
                <button
                  onClick={() => speak(item.word, item.language)}
                  aria-label={`Listen to ${item.word}`}
                  className="p-2 rounded-xl hover:bg-purple-100"
                >
                  <Volume2 size={20} className="text-purple-600" />
                </button>
              </div>
              {item.translation && <p className="text-lg font-bold text-green-700 mt-1">{item.translation}</p>}
              {item.meaning && <p className="text-sm text-gray-600 mt-1">{item.meaning}</p>}
              <p className="text-xs text-gray-400 mt-2">
                {LANGUAGE_NAMES[item.language as Language] ?? item.language}
                {item.times_practiced > 0 && <> · practiced {item.times_practiced}×</>}
              </p>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
