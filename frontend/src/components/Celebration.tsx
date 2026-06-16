/**
 * components/Celebration.tsx — Star burst + confetti for rewards.
 * Pure CSS/Framer Motion (no heavy confetti library) to stay light.
 */
import { motion } from 'framer-motion';

const EMOJIS = ['⭐', '🎉', '✨', '🌟', '🎊', '💫'];

export function StarRow({ count, total = 3 }: { count: number; total?: number }) {
  return (
    <div className="star-container" role="img" aria-label={`${count} of ${total} stars`}>
      {Array.from({ length: total }).map((_, i) => (
        <motion.span
          key={i}
          className={`star ${i < count ? 'star-earned' : 'opacity-25 grayscale'}`}
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ delay: 0.3 + i * 0.25, type: 'spring', stiffness: 300 }}
        >
          ⭐
        </motion.span>
      ))}
    </div>
  );
}

export function ConfettiBurst() {
  // 24 emoji particles flying outward
  const particles = Array.from({ length: 24 }).map((_, i) => ({
    emoji: EMOJIS[i % EMOJIS.length],
    x: (Math.random() - 0.5) * 600,
    y: -(Math.random() * 400 + 100),
    rotate: (Math.random() - 0.5) * 360,
    delay: Math.random() * 0.3,
  }));

  return (
    <div className="celebration-overlay flex items-center justify-center" aria-hidden>
      {particles.map((p, i) => (
        <motion.span
          key={i}
          className="absolute text-3xl"
          initial={{ x: 0, y: 0, opacity: 1 }}
          animate={{ x: p.x, y: p.y, opacity: 0, rotate: p.rotate }}
          transition={{ duration: 1.6, delay: p.delay, ease: 'easeOut' }}
        >
          {p.emoji}
        </motion.span>
      ))}
    </div>
  );
}
