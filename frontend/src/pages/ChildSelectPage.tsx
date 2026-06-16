/**
 * pages/ChildSelectPage.tsx — Pick or create a child profile.
 */
import { FormEvent, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Plus, Trash2 } from 'lucide-react';
import toast from 'react-hot-toast';
import { childrenApi } from '@/api/children';
import { useAppStore } from '@/stores/appStore';
import { LANGUAGE_NAMES, type Child, type Language } from '@/types/child';

const AVATARS = ['🧒', '👧', '👦', '🦁', '🐼', '🦄', '🐯', '🐸', '🦊', '🐵', '🚀', '🌈'];

export default function ChildSelectPage() {
  const [children, setChildren] = useState<Child[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState('');
  const [age, setAge] = useState(6);
  const [language, setLanguage] = useState<Language>('en');
  const [avatar, setAvatar] = useState('🧒');
  const [submitting, setSubmitting] = useState(false);
  const setChild = useAppStore((s) => s.setChild);
  const navigate = useNavigate();

  const load = () => {
    childrenApi
      .list()
      .then(setChildren)
      .catch(() => toast.error('Could not load profiles'))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const selectChild = (child: Child) => {
    setChild(child);
    navigate('/home');
  };

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault();
    if (name.trim().length < 1) {
      toast.error("Please enter the child's name");
      return;
    }
    setSubmitting(true);
    try {
      const child = await childrenApi.create({
        name: name.trim(),
        age,
        preferred_language: language,
        avatar_emoji: avatar,
      });
      toast.success(`Welcome, ${child.name}! 🎉`);
      selectChild(child);
    } catch {
      toast.error('Could not create profile');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (child: Child, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!window.confirm(`Delete ${child.name}'s profile? All progress will be lost.`)) return;
    try {
      await childrenApi.delete(child.id);
      setChildren((prev) => prev.filter((c) => c.id !== child.id));
      toast.success('Profile deleted');
    } catch {
      toast.error('Could not delete profile');
    }
  };

  return (
    <div className="min-h-screen bg-hero p-4 flex items-center justify-center">
      <div className="w-full max-w-2xl">
        <h1 className="font-display text-3xl md:text-4xl font-extrabold text-white text-center mb-8 drop-shadow">
          Who is reading today? 📖
        </h1>

        {loading ? (
          <div className="flex justify-center"><div className="spinner" /></div>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {children.map((child, i) => (
              <motion.button
                key={child.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.08 }}
                onClick={() => selectChild(child)}
                className="glass-card p-6 text-center hover-lift focus-ring relative group"
              >
                <button
                  onClick={(e) => handleDelete(child, e)}
                  aria-label={`Delete ${child.name}`}
                  className="absolute top-2 right-2 p-1.5 rounded-lg opacity-0 group-hover:opacity-100 hover:bg-red-100 transition-all"
                >
                  <Trash2 size={16} className="text-red-400" />
                </button>
                <span className="text-5xl block animate-bounce-slow">{child.avatar_emoji}</span>
                <p className="font-display font-extrabold text-xl mt-2">{child.name}</p>
                <p className="text-sm text-gray-500">
                  Level {child.level} · {LANGUAGE_NAMES[child.preferred_language]}
                </p>
                {child.current_streak > 0 && (
                  <span className="badge badge-streak mt-2">🔥 {child.current_streak}</span>
                )}
              </motion.button>
            ))}

            {/* Add child card */}
            <motion.button
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: children.length * 0.08 }}
              onClick={() => setShowForm(true)}
              className="glass-card p-6 text-center hover-lift focus-ring border-4 border-dashed border-purple-300"
            >
              <Plus size={48} className="mx-auto text-purple-400" />
              <p className="font-display font-bold text-lg mt-2 text-purple-600">Add child</p>
            </motion.button>
          </div>
        )}

        {/* ── Create child modal ─────────────────────────────── */}
        {showForm && (
          <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4" onClick={() => setShowForm(false)}>
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              className="glass-card w-full max-w-md p-6"
              onClick={(e) => e.stopPropagation()}
            >
              <h2 className="font-display text-2xl font-extrabold mb-4">New reader 🌟</h2>
              <form onSubmit={handleCreate} className="space-y-4">
                <div>
                  <label htmlFor="cname" className="block font-semibold text-sm mb-1">Name</label>
                  <input
                    id="cname" type="text" required maxLength={100}
                    className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
                    value={name} onChange={(e) => setName(e.target.value)} placeholder="Child's name"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label htmlFor="cage" className="block font-semibold text-sm mb-1">Age</label>
                    <input
                      id="cage" type="number" min={3} max={18} required
                      className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
                      value={age} onChange={(e) => setAge(Number(e.target.value))}
                    />
                  </div>
                  <div>
                    <label htmlFor="clang" className="block font-semibold text-sm mb-1">Main language</label>
                    <select
                      id="clang"
                      className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 focus:border-purple-500 focus:outline-none"
                      value={language} onChange={(e) => setLanguage(e.target.value as Language)}
                    >
                      {(Object.keys(LANGUAGE_NAMES) as Language[]).map((lang) => (
                        <option key={lang} value={lang}>{LANGUAGE_NAMES[lang]}</option>
                      ))}
                    </select>
                  </div>
                </div>
                <div>
                  <p className="font-semibold text-sm mb-1">Pick an avatar</p>
                  <div className="grid grid-cols-6 gap-2">
                    {AVATARS.map((a) => (
                      <button
                        key={a} type="button" onClick={() => setAvatar(a)}
                        aria-label={`Avatar ${a}`}
                        className={`text-3xl p-1.5 rounded-xl transition-all hover-scale ${
                          avatar === a ? 'bg-purple-200 ring-4 ring-purple-400' : 'hover:bg-purple-50'
                        }`}
                      >
                        {a}
                      </button>
                    ))}
                  </div>
                </div>
                <div className="flex gap-3 pt-2">
                  <button type="button" onClick={() => setShowForm(false)} className="flex-1 py-3 rounded-2xl font-bold border-2 border-gray-200 hover:bg-gray-50">
                    Cancel
                  </button>
                  <button type="submit" disabled={submitting} className="btn-primary flex-1 disabled:opacity-60">
                    {submitting ? 'Creating...' : 'Create! 🎉'}
                  </button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </div>
    </div>
  );
}
