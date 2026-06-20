import { useCallback, useEffect, useState } from 'react';
import { applySelfBuild, getStatus, sendChat, type ApprovalCard, type AvatarState } from './api/client';
import { ApprovalModal } from './components/ApprovalModal';
import { AvatarPanel } from './components/AvatarPanel';
import { ChatPanel, type Message } from './components/ChatPanel';
import { SidePanels } from './components/SidePanels';
import { useVoice } from './hooks/useVoice';
import './styles.css';

function speakText(text: string, onDone: () => void) {
  if (!window.speechSynthesis || !text) {
    onDone();
    return;
  }
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = 'en-US';
  const voices = window.speechSynthesis.getVoices();
  utterance.voice = voices.find((voice) => voice.lang === 'en-US' && /google/i.test(voice.name)) || voices.find((voice) => voice.lang === 'en-US') || null;
  utterance.onend = onDone;
  utterance.onerror = onDone;
  window.speechSynthesis.speak(utterance);
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>([
    { id: 'welcome', role: 'assistant', text: 'XV9 online. Local services report honestly as they become available.', route: 'boot' }
  ]);
  const [input, setInput] = useState('');
  const [locked, setLocked] = useState(false);
  const [avatarState, setAvatarState] = useState<AvatarState>('idle');
  const [approval, setApproval] = useState<ApprovalCard | null>(null);
  const [snapshots, setSnapshots] = useState<Array<Record<string, unknown>>>([]);

  const refresh = useCallback(() => {
    getStatus().then(setSnapshots).catch(() => setSnapshots([{ status: 'offline' }]));
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const append = (message: Message) => setMessages((current) => [...current, message]);

  const submit = useCallback(async (text: string, voice = false) => {
    const trimmed = text.trim();
    if (!trimmed || locked) return;
    append({ id: crypto.randomUUID(), role: 'user', text: trimmed });
    setInput('');
    setLocked(true);
    setAvatarState('thinking');
    try {
      const response = await sendChat(trimmed, voice);
      setAvatarState(response.avatar_state || 'idle');
      append({ id: crypto.randomUUID(), role: 'assistant', text: response.response, route: response.route, receipts: response.receipts });
      if (response.approval) setApproval(response.approval);
      if (voice) speakText(response.response, () => setAvatarState('idle'));
      else setAvatarState('idle');
      refresh();
    } catch (error) {
      setAvatarState('error');
      append({ id: crypto.randomUUID(), role: 'assistant', text: `Request failed: ${(error as Error).message}`, route: 'error' });
    } finally {
      setLocked(false);
    }
  }, [locked, refresh]);

  const voiceApi = useVoice((text) => {
    setInput(text);
    void submit(text, true);
  });

  const approve = async () => {
    if (!approval) return;
    const result = await applySelfBuild(approval.id);
    append({ id: crypto.randomUUID(), role: 'assistant', text: `Approval result: ${JSON.stringify(result)}`, route: 'approval_apply' });
    setApproval(null);
    refresh();
  };

  const reject = () => {
    append({ id: crypto.randomUUID(), role: 'assistant', text: 'Rejected. No mutation was executed.', route: 'approval_reject' });
    setApproval(null);
  };

  return (
    <div className="app">
      <header>
        <h1>XV9</h1>
        <span>Local operating assistant</span>
      </header>
      <div className="workspace">
        <section className="left-rail">
          <AvatarPanel state={avatarState} diagnostic={voiceApi.diagnostic} />
          <button type="button" onClick={refresh}>Refresh status</button>
          <button type="button" onClick={() => window.speechSynthesis?.getVoices()}>Unlock/test voice</button>
          <button type="button" onClick={voiceApi.stop}>Reset stage</button>
        </section>
        <ChatPanel
          messages={messages}
          input={input}
          locked={locked}
          listening={voiceApi.listening}
          onInput={setInput}
          onSend={() => void submit(input)}
          onVoice={() => {
            setAvatarState('listening');
            voiceApi.start();
          }}
          onStop={() => {
            voiceApi.stop();
            setAvatarState('idle');
          }}
        />
        <SidePanels snapshots={snapshots} />
      </div>
      <ApprovalModal approval={approval} onApprove={approve} onReject={reject} />
    </div>
  );
}
