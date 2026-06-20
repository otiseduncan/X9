import { useCallback, useMemo, useRef, useState } from 'react';

type SpeechRecognitionLike = {
  lang: string;
  interimResults: boolean;
  continuous: boolean;
  start: () => void;
  stop: () => void;
  abort: () => void;
  onresult: ((event: { results: ArrayLike<{ 0: { transcript: string } }> }) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
};

export function useVoice(onTranscript: (text: string) => void) {
  const [supported] = useState(() => Boolean((window as any).SpeechRecognition || (window as any).webkitSpeechRecognition));
  const [listening, setListening] = useState(false);
  const [diagnostic, setDiagnostic] = useState(supported ? 'Browser speech ready.' : 'Browser speech recognition unavailable.');
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);
  const timeoutRef = useRef<number | null>(null);

  const stop = useCallback(() => {
    if (timeoutRef.current) window.clearTimeout(timeoutRef.current);
    recognitionRef.current?.stop();
    setListening(false);
    window.speechSynthesis?.cancel();
    setDiagnostic('Voice stopped.');
  }, []);

  const start = useCallback(() => {
    const Recognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!Recognition) {
      setDiagnostic('Browser speech recognition unavailable.');
      return;
    }
    const recognition = new Recognition() as SpeechRecognitionLike;
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.continuous = false;
    recognition.onresult = (event) => {
      const text = event.results[0]?.[0]?.transcript || '';
      if (text) onTranscript(text);
    };
    recognition.onerror = () => {
      setListening(false);
      setDiagnostic('Voice input errored.');
    };
    recognition.onend = () => setListening(false);
    recognitionRef.current = recognition;
    recognition.start();
    setListening(true);
    setDiagnostic('Listening.');
    timeoutRef.current = window.setTimeout(() => {
      recognition.abort();
      setListening(false);
      setDiagnostic('Voice timed out.');
    }, 12000);
  }, [onTranscript]);

  return useMemo(() => ({ supported, listening, diagnostic, start, stop }), [supported, listening, diagnostic, start, stop]);
}
