/**
 * hooks/useTTS.ts — Text-to-speech hook.
 * Tries the backend (Piper) first; falls back to the browser's
 * SpeechSynthesis API.
 *
 * Voice picking is the tricky part:
 * - getVoices() is ASYNC in practice: it returns [] until the
 *   'voiceschanged' event fires, so we await the list properly.
 * - For Hindi/Gujarati/Telugu we pick the best matching voice
 *   (exact locale > language prefix > Microsoft "Natural" voices in Edge).
 * - If the browser has NO voice for the language, we tell the user how
 *   to get one instead of silently reading in an English accent.
 */
import { useCallback, useRef, useState } from 'react';
import toast from 'react-hot-toast';
import { contentApi } from '@/api/content';
import { speechLocale } from '@/i18n';

const LANG_LABELS: Record<string, string> = {
  hi: 'Hindi', gu: 'Gujarati', te: 'Telugu', en: 'English',
};

// Only warn once per language per session
const warnedLanguages = new Set<string>();

/** Resolve the browser voice list, waiting for async population. */
function getVoicesAsync(): Promise<SpeechSynthesisVoice[]> {
  return new Promise((resolve) => {
    const synth = window.speechSynthesis;
    if (!synth) {
      resolve([]);
      return;
    }
    const voices = synth.getVoices();
    if (voices.length > 0) {
      resolve(voices);
      return;
    }
    let settled = false;
    const finish = () => {
      if (settled) return;
      settled = true;
      resolve(synth.getVoices());
    };
    synth.addEventListener('voiceschanged', finish, { once: true });
    // Safety net: some browsers never fire the event
    setTimeout(finish, 1500);
  });
}

/** Pick the best available voice for a BCP-47 locale like "te-IN". */
function pickVoice(voices: SpeechSynthesisVoice[], locale: string): SpeechSynthesisVoice | null {
  const lang = locale.split('-')[0].toLowerCase();
  const candidates = voices.filter(
    (v) => v.lang?.toLowerCase().replace('_', '-').startsWith(lang)
  );
  if (candidates.length === 0) return null;

  const score = (v: SpeechSynthesisVoice) => {
    let s = 0;
    const vLang = v.lang.toLowerCase().replace('_', '-');
    if (vLang === locale.toLowerCase()) s += 4;          // exact locale
    if (/natural|online/i.test(v.name)) s += 3;           // Edge neural voices
    if (!v.localService) s += 2;                          // cloud voices: reliable
    if (/microsoft|google/i.test(v.name)) s += 1;         // platform voices
    // Local Windows SAPI voices can exist but be broken (half-installed
    // language packs) — they list fine yet produce silence. Penalize them
    // when any alternative exists.
    if (v.localService && /hemant|kalpana/i.test(v.name) && candidates.length > 1) s -= 3;
    return s;
  };
  return [...candidates].sort((a, b) => score(b) - score(a))[0];
}

/**
 * Split text into short chunks (sentence-ish, max ~180 chars).
 * Long utterances die SILENTLY in Edge/Chrome — especially the
 * neural "Online (Natural)" voices — so we always speak in chunks.
 * Handles Latin (.!?) and Indic danda (।) punctuation.
 */
function chunkText(text: string, maxLen = 180): string[] {
  const sentences = text.split(/(?<=[.!?।॥])\s+/);
  const chunks: string[] = [];
  let current = '';
  for (const sentence of sentences) {
    if (!sentence.trim()) continue;
    if (current && (current + ' ' + sentence).length > maxLen) {
      chunks.push(current);
      current = sentence;
    } else {
      current = current ? current + ' ' + sentence : sentence;
    }
    // A single overlong sentence: hard-split on spaces
    while (current.length > maxLen) {
      const cut = current.lastIndexOf(' ', maxLen);
      const splitAt = cut > 40 ? cut : maxLen;
      chunks.push(current.slice(0, splitAt));
      current = current.slice(splitAt).trim();
    }
  }
  if (current) chunks.push(current);
  return chunks.length ? chunks : [text];
}

export function useTTS() {
  const [speaking, setSpeaking] = useState(false);
  const [loading, setLoading] = useState(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  // Keep utterance refs alive — browsers GC them mid-speech otherwise (!)
  const utteranceQueue = useRef<SpeechSynthesisUtterance[]>([]);
  const resumeTimer = useRef<number | null>(null);
  const cancelledRef = useRef(false);

  const clearResumeTimer = () => {
    if (resumeTimer.current) {
      window.clearInterval(resumeTimer.current);
      resumeTimer.current = null;
    }
  };

  const stop = useCallback(() => {
    cancelledRef.current = true;
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current = null;
    }
    clearResumeTimer();
    utteranceQueue.current = [];
    window.speechSynthesis?.cancel();
    setSpeaking(false);
  }, []);

  const speakWithBrowser = useCallback(async (text: string, language: string) => {
    if (!('speechSynthesis' in window)) {
      toast.error('This browser cannot speak. Try Microsoft Edge!');
      return;
    }
    const synth = window.speechSynthesis;
    const locale = speechLocale(language);
    const voices = await getVoicesAsync();
    const voice = pickVoice(voices, locale);
    console.info(`[TTS] lang=${locale} voice=${voice ? `${voice.name} (${voice.lang})` : 'NONE — browser default'}`);

    // No voice for this language installed — explain instead of
    // mispronouncing everything with an English voice.
    if (!voice && language !== 'en' && !warnedLanguages.has(language)) {
      warnedLanguages.add(language);
      toast(
        `No ${LANG_LABELS[language] ?? language} voice found in this browser. ` +
          `Microsoft Edge has free ${LANG_LABELS[language] ?? language} voices built in — ` +
          `or install one in Windows Settings → Time & Language → Speech.`,
        { icon: '🗣️', duration: 9000 }
      );
    }

    synth.cancel();
    cancelledRef.current = false;

    // Build one utterance per chunk and chain them with onend
    const chunks = chunkText(text);
    const utterances = chunks.map((chunk) => {
      const u = new SpeechSynthesisUtterance(chunk);
      u.lang = locale;
      u.rate = 0.85; // Slightly slow for children
      if (voice) u.voice = voice;
      return u;
    });
    utteranceQueue.current = utterances; // prevent garbage collection

    const speakAt = (index: number) => {
      if (cancelledRef.current || index >= utterances.length) {
        clearResumeTimer();
        setSpeaking(false);
        return;
      }
      const u = utterances[index];
      u.onend = () => speakAt(index + 1);
      u.onerror = (e) => {
        console.warn('[TTS] utterance error:', e.error);
        // 'interrupted'/'canceled' = we stopped on purpose; else move on
        if (e.error === 'interrupted' || e.error === 'canceled') {
          clearResumeTimer();
          setSpeaking(false);
        } else {
          speakAt(index + 1);
        }
      };
      synth.speak(u);
    };

    speakAt(0);
    setSpeaking(true);

    // Workaround: Chrome/Edge silently PAUSE speech after ~15 s.
    // Poking resume() keeps long passages going.
    clearResumeTimer();
    resumeTimer.current = window.setInterval(() => {
      if (!synth.speaking || cancelledRef.current) {
        clearResumeTimer();
        return;
      }
      synth.resume();
    }, 10000);
  }, []);

  const speak = useCallback(
    async (text: string, language: string) => {
      if (!text.trim()) return;
      stop();
      setLoading(true);
      try {
        const result = await contentApi.speak(text, language);
        if (result.audio_base64 && !result.use_browser_tts) {
          // Server returned Piper audio
          const audio = new Audio(`data:audio/${result.format || 'wav'};base64,${result.audio_base64}`);
          audioRef.current = audio;
          audio.onended = () => setSpeaking(false);
          audio.onerror = () => {
            // Corrupt audio? Fall back to browser voice.
            void speakWithBrowser(text, language);
          };
          await audio.play();
          setSpeaking(true);
        } else {
          // Backend asked us to use the browser voice
          await speakWithBrowser(result.browser_tts_text || text, language);
        }
      } catch {
        // Backend unreachable — offline fallback
        await speakWithBrowser(text, language);
      } finally {
        setLoading(false);
      }
    },
    [stop, speakWithBrowser]
  );

  return { speak, stop, speaking, loading };
}
