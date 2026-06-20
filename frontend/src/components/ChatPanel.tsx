import { Mic, Send, Square } from 'lucide-react';
import type { ChatResponse } from '../api/client';

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  text: string;
  route?: string;
  receipts?: ChatResponse['receipts'];
}

interface Props {
  messages: Message[];
  input: string;
  locked: boolean;
  listening: boolean;
  onInput: (value: string) => void;
  onSend: () => void;
  onVoice: () => void;
  onStop: () => void;
}

export function ChatPanel({ messages, input, locked, listening, onInput, onSend, onVoice, onStop }: Props) {
  return (
    <main className="chat-shell">
      <div className="chat-log" aria-label="Conversation panel">
        {messages.map((message) => (
          <article key={message.id} className={`message ${message.role}`}>
            <div className="message-role">{message.role === 'user' ? 'Otis' : 'XV9'}</div>
            <p>{message.text}</p>
            {message.route && <span className="route">{message.route}</span>}
            {message.receipts?.map((receipt, index) => (
              <pre key={index} className="receipt">{JSON.stringify(receipt, null, 2)}</pre>
            ))}
          </article>
        ))}
      </div>
      <div className="composer" aria-label="Locked composer">
        <textarea value={input} onChange={(event) => onInput(event.target.value)} onKeyDown={(event) => {
          if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            onSend();
          }
        }} placeholder="Ask XV9..." disabled={locked} />
        <button type="button" onClick={onVoice} title="Push to talk" aria-label="Push to talk" className={listening ? 'active' : ''}>
          <Mic size={18} />
        </button>
        <button type="button" onClick={onStop} title="Stop audio" aria-label="Stop audio">
          <Square size={18} />
        </button>
        <button type="button" onClick={onSend} title="Send" aria-label="Send" disabled={locked || !input.trim()}>
          <Send size={18} />
        </button>
      </div>
    </main>
  );
}
