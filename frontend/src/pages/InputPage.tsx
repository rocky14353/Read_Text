/**
 * pages/InputPage.tsx — Get reading content via:
 * upload image, camera capture, type text, or paste text.
 * All paths feed the OCR/text-processing API, then go to /reading.
 */
import { useCallback, useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDropzone, type FileRejection } from 'react-dropzone';
import { Camera, ClipboardPaste, ImagePlus, Keyboard, X } from 'lucide-react';
import toast from 'react-hot-toast';
import { contentApi } from '@/api/content';
import { useAppStore } from '@/stores/appStore';
import { t } from '@/i18n';
import type { Language } from '@/types/child';
import type { OCRResult } from '@/types/lesson';

type Mode = 'upload' | 'camera' | 'manual' | 'paste';
const ACCEPTED_TYPES = { 'image/jpeg': ['.jpg', '.jpeg'], 'image/png': ['.png'], 'image/webp': ['.webp'] };
const MAX_SIZE = 10 * 1024 * 1024; // matches backend limit

export default function InputPage() {
  const [mode, setMode] = useState<Mode>('upload');
  const [processing, setProcessing] = useState(false);
  const [typed, setTyped] = useState('');
  const [cameraOn, setCameraOn] = useState(false);
  const [cameraError, setCameraError] = useState('');
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const { child, uiLanguage, setReading } = useAppStore();
  const navigate = useNavigate();

  // ── Common result handler ─────────────────────────────────
  const handleResult = useCallback(
    (result: OCRResult, sourceType: Mode) => {
      if (!result.text?.trim()) {
        toast.error("I couldn't find any text 😕 Try again with clearer content!");
        return;
      }
      result.warnings?.forEach((w) => toast(w, { icon: '⚠️' }));
      setReading({
        text: result.text,
        language: (result.language || child?.preferred_language || 'en') as Language,
        sourceType,
      });
      navigate('/reading');
    },
    [child, navigate, setReading]
  );

  // ── Image upload (drag & drop) ───────────────────────────
  const onDrop = useCallback(
    async (accepted: File[], rejected: FileRejection[]) => {
      if (rejected.length > 0) {
        const code = rejected[0].errors[0]?.code;
        toast.error(code === 'file-too-large' ? 'Image is too big (max 10 MB)' : 'Only JPG, PNG, or WebP images please!');
        return;
      }
      if (!accepted[0]) return;
      setProcessing(true);
      try {
        const result = await contentApi.ocrUpload(accepted[0], child?.preferred_language);
        handleResult(result, 'upload');
      } catch (err: unknown) {
        const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
        toast.error(detail || 'Could not read the image. Is the backend running?');
      } finally {
        setProcessing(false);
      }
    },
    [child, handleResult]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxSize: MAX_SIZE,
    multiple: false,
  });

  // ── Camera ───────────────────────────────────────────────
  const startCamera = async () => {
    setCameraError('');
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment', width: { ideal: 1280 } },
      });
      streamRef.current = stream;
      if (videoRef.current) videoRef.current.srcObject = stream;
      setCameraOn(true);
    } catch {
      setCameraError('Camera not available. Please allow camera access or upload a picture instead.');
    }
  };

  const stopCamera = useCallback(() => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    setCameraOn(false);
  }, []);

  // Stop camera when leaving the page or switching modes
  useEffect(() => stopCamera, [stopCamera]);
  useEffect(() => {
    if (mode !== 'camera') stopCamera();
  }, [mode, stopCamera]);

  const captureFrame = async () => {
    const video = videoRef.current;
    if (!video || video.videoWidth === 0) {
      toast.error('Camera is not ready yet');
      return;
    }
    // Draw current frame to canvas, compress as JPEG
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d')!.drawImage(video, 0, 0);
    const dataUrl = canvas.toDataURL('image/jpeg', 0.85);
    stopCamera();
    setProcessing(true);
    try {
      const result = await contentApi.ocrCamera(dataUrl, child?.preferred_language);
      handleResult(result, 'camera');
    } catch {
      toast.error('Could not read the photo. Try again with better lighting!');
    } finally {
      setProcessing(false);
    }
  };

  // ── Typed / pasted text ──────────────────────────────────
  const submitText = async (sourceType: 'manual' | 'paste') => {
    const text = typed.trim();
    if (!text) {
      toast.error('Please enter some text first!');
      return;
    }
    if (text.length > 20000) {
      toast.error('That text is very long — try a shorter passage (under 20,000 characters)');
      return;
    }
    setProcessing(true);
    try {
      const result = await contentApi.processText(text);
      handleResult(result, sourceType);
    } catch {
      toast.error('Could not process the text. Is the backend running?');
    } finally {
      setProcessing(false);
    }
  };

  const handlePasteFromClipboard = async () => {
    try {
      const clip = await navigator.clipboard.readText();
      if (!clip.trim()) {
        toast('Clipboard is empty — copy some text first!', { icon: '📋' });
        return;
      }
      setTyped(clip);
    } catch {
      toast('Paste directly into the box below (Ctrl+V)', { icon: '📋' });
    }
  };

  const MODES: { id: Mode; icon: typeof Camera; key: string }[] = [
    { id: 'upload', icon: ImagePlus, key: 'uploadImage' },
    { id: 'camera', icon: Camera, key: 'useCamera' },
    { id: 'manual', icon: Keyboard, key: 'typeText' },
    { id: 'paste', icon: ClipboardPaste, key: 'pasteText' },
  ];

  return (
    <div className="space-y-6">
      <h1 className="font-display text-3xl font-extrabold text-center text-purple-900">
        📖 {t('read', uiLanguage)}
      </h1>

      {/* ── Mode tabs ──────────────────────────────────────── */}
      <div className="grid grid-cols-4 gap-2">
        {MODES.map(({ id, icon: Icon, key }) => (
          <button
            key={id}
            onClick={() => setMode(id)}
            className={`flex flex-col items-center gap-1.5 p-3 rounded-2xl font-bold text-xs md:text-sm transition-all focus-ring ${
              mode === id ? 'bg-purple-600 text-white shadow-glow' : 'glass-card text-purple-700 hover-lift'
            }`}
          >
            <Icon size={24} />
            {t(key, uiLanguage)}
          </button>
        ))}
      </div>

      {processing && (
        <div className="glass-card p-10 text-center">
          <div className="spinner mx-auto" />
          <p className="mt-4 font-bold text-purple-700 animate-pulse">Reading your text... 🔍</p>
        </div>
      )}

      {/* ── Upload ─────────────────────────────────────────── */}
      {!processing && mode === 'upload' && (
        <div
          {...getRootProps()}
          className={`glass-card p-10 text-center cursor-pointer border-4 border-dashed transition-colors ${
            isDragActive ? 'border-purple-500 bg-purple-50' : 'border-purple-200'
          }`}
        >
          <input {...getInputProps()} aria-label="Upload image" />
          <span className="text-6xl block animate-bounce-slow">🖼️</span>
          <p className="font-display font-extrabold text-xl mt-3">
            {isDragActive ? 'Drop it here!' : 'Drop a picture here, or tap to choose'}
          </p>
          <p className="text-gray-500 text-sm mt-1">JPG, PNG, or WebP · up to 10 MB</p>
        </div>
      )}

      {/* ── Camera ─────────────────────────────────────────── */}
      {!processing && mode === 'camera' && (
        <div className="glass-card p-6 text-center space-y-4">
          {cameraError && <p className="text-red-500 font-semibold">{cameraError}</p>}
          {!cameraOn ? (
            <>
              <span className="text-6xl block">📷</span>
              <button onClick={startCamera} className="btn-primary">Turn on camera</button>
            </>
          ) : (
            <>
              <video ref={videoRef} autoPlay playsInline muted className="w-full max-h-96 rounded-2xl object-contain bg-black" />
              <div className="flex justify-center gap-3">
                <button onClick={captureFrame} className="btn-success flex items-center gap-2">
                  <Camera size={20} /> Snap! 📸
                </button>
                <button onClick={stopCamera} className="px-5 py-3 rounded-2xl font-bold border-2 border-gray-200 hover:bg-gray-50 flex items-center gap-2">
                  <X size={18} /> Stop
                </button>
              </div>
            </>
          )}
        </div>
      )}

      {/* ── Type or Paste ──────────────────────────────────── */}
      {!processing && (mode === 'manual' || mode === 'paste') && (
        <div className="glass-card p-6 space-y-4">
          {mode === 'paste' && (
            <button onClick={handlePasteFromClipboard} className="btn-fun !py-2.5 flex items-center gap-2">
              <ClipboardPaste size={18} /> Paste from clipboard
            </button>
          )}
          <textarea
            value={typed}
            onChange={(e) => setTyped(e.target.value)}
            rows={8}
            maxLength={20000}
            placeholder={mode === 'manual' ? 'Type a story, sentence, or words here... ✍️ (English, हिन्दी, ગુજરાતી, తెలుగు)' : 'Paste your text here... 📋'}
            className="w-full rounded-2xl border-2 border-purple-200 px-4 py-3 text-lg focus:border-purple-500 focus:outline-none resize-y"
            aria-label="Reading text"
          />
          <div className="flex items-center justify-between">
            <span className="text-xs text-gray-400">{typed.length.toLocaleString()}/20,000</span>
            <button onClick={() => submitText(mode)} className="btn-primary">
              {t('startReading', uiLanguage)} →
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
