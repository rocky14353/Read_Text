/**
 * hooks/useRecorder.ts — Microphone recording hook using MediaRecorder.
 * Handles: permission denial, unsupported browsers, and cleanup.
 */
import { useCallback, useRef, useState } from 'react';

type RecorderError = 'denied' | 'unsupported' | 'no-mic' | 'unknown' | null;

export function useRecorder() {
  const [recording, setRecording] = useState(false);
  const [error, setError] = useState<RecorderError>(null);
  const [elapsed, setElapsed] = useState(0);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const streamRef = useRef<MediaStream | null>(null);
  const timerRef = useRef<number | null>(null);

  const cleanup = useCallback(() => {
    if (timerRef.current) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
    setRecording(false);
  }, []);

  /** Start capturing microphone audio. */
  const start = useCallback(async (): Promise<boolean> => {
    setError(null);
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') {
      setError('unsupported');
      return false;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true },
      });
      streamRef.current = stream;
      chunksRef.current = [];

      // Pick a mime type the browser supports
      const mime = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', '']
        .find((m) => m === '' || MediaRecorder.isTypeSupported(m)) ?? '';
      const recorder = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };
      recorder.start(250); // Collect chunks every 250ms
      recorderRef.current = recorder;
      setRecording(true);
      setElapsed(0);
      timerRef.current = window.setInterval(() => setElapsed((s) => s + 1), 1000);
      return true;
    } catch (err) {
      const name = (err as DOMException)?.name;
      if (name === 'NotAllowedError') setError('denied');
      else if (name === 'NotFoundError') setError('no-mic');
      else setError('unknown');
      cleanup();
      return false;
    }
  }, [cleanup]);

  /** Stop recording and return the audio blob (or null if empty). */
  const stop = useCallback((): Promise<Blob | null> => {
    return new Promise((resolve) => {
      const recorder = recorderRef.current;
      if (!recorder || recorder.state === 'inactive') {
        cleanup();
        resolve(null);
        return;
      }
      recorder.onstop = () => {
        cleanup();
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType || 'audio/webm' });
        // Treat near-empty audio as silence
        resolve(blob.size > 1000 ? blob : null);
      };
      recorder.stop();
    });
  }, [cleanup]);

  const cancel = useCallback(() => {
    try {
      recorderRef.current?.stop();
    } catch {
      /* already stopped */
    }
    cleanup();
  }, [cleanup]);

  return { start, stop, cancel, recording, error, elapsed };
}
