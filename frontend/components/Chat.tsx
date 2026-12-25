'use client';

import { MessageCircle, Send, X } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { postJson } from '@/lib/api';
import type { ChatReply } from '@/lib/types';
import { EventPanel } from './EventPanel';
import { inputStyle, linkStyle } from './ui';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  reply?: ChatReply;
  failed?: boolean;
}

export function Chat() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [waiting, setWaiting] = useState(false);
  const [eventId, setEventId] = useState<number | null>(null);
  const end = useRef<HTMLDivElement>(null);
  useEffect(() => {
    end.current?.scrollIntoView({ block: 'nearest' });
  }, [messages, waiting]);

  async function send() {
    const question = input.trim();
    if (!question || waiting) return;
    // Only answers that a model wrote help it to follow the conversation.
    const history = messages
      .filter((message) => !message.failed && message.reply?.written_by !== 'search')
      .slice(-6)
      .map(({ role, content }) => ({ role, content }));
    setMessages((all) => [...all, { role: 'user', content: question }]);
    setInput('');
    setWaiting(true);
    try {
      const reply = await postJson<ChatReply>('/llm/chat', { message: question, conversation_history: history });
      setMessages((all) => [...all, { role: 'assistant', content: reply.answer, reply }]);
    } catch (error) {
      setMessages((all) => [...all, { role: 'assistant', content: (error as Error).message, failed: true }]);
    } finally {
      setWaiting(false);
    }
  }

  if (!open) {
    return (
      <button
        onClick={() => setOpen(true)}
        className="fixed right-4 bottom-4 z-20 flex items-center gap-2 rounded-full bg-slate-900 px-4 py-3 text-sm text-white shadow-lg hover:bg-slate-700"
      >
        <MessageCircle className="h-5 w-5" aria-hidden /> Ask the sources
      </button>
    );
  }
  return (
    <>
      <aside className="fixed right-0 bottom-0 z-20 flex h-[80dvh] w-full flex-col border border-slate-300 bg-white shadow-xl sm:right-4 sm:bottom-4 sm:h-[36rem] sm:w-[26rem] sm:rounded-lg">
        <div className="flex items-center justify-between border-b border-slate-200 px-4 py-2">
          <h2 className="font-semibold">Ask the sources</h2>
          <button onClick={() => setOpen(false)} className="p-2 text-slate-500" aria-label="Close">
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="flex-1 space-y-4 overflow-y-auto p-4 text-sm" aria-live="polite">
          {messages.length === 0 && (
            <p className="text-slate-600">
              Ask about an event, a king or a passage, such as &ldquo;When did Jerusalem fall to Babylon?&rdquo; Answers
              come from the timeline, the Bible and Ussher&rsquo;s Annals, and show their sources.
            </p>
          )}
          {messages.map((message, index) =>
            message.role === 'user' ? (
              <p key={index} className="ml-8 rounded-lg bg-slate-100 p-3">{message.content}</p>
            ) : (
              <div key={index}>
                {message.reply && message.reply.passages.length > 0 && (
                  <p className="mb-1 text-xs text-slate-500">
                    {message.reply.written_by === 'model'
                      ? 'Written by a small language model, which can mix up dates and names. Trust the sources below over it.'
                      : 'Best matches in the sources'}
                  </p>
                )}
                <p className="whitespace-pre-line">{message.content}</p>
                {message.reply && message.reply.passages.length > 0 && (
                  <details className="mt-2 text-xs text-slate-600" open={message.reply.written_by === 'model'}>
                    <summary className="cursor-pointer">Sources ({message.reply.passages.length})</summary>
                    <ol className="mt-1 space-y-2">
                      {message.reply.passages.map((passage) => (
                        <li key={passage.number}>
                          [{passage.number}]{' '}
                          {passage.kind === 'event' && passage.id !== null ? (
                            <button className={linkStyle} onClick={() => setEventId(passage.id)}>{passage.title}</button>
                          ) : (
                            <span className="font-medium">{passage.title}</span>
                          )}
                          : {passage.text}
                        </li>
                      ))}
                    </ol>
                  </details>
                )}
              </div>
            )
          )}
          {waiting && <p className="text-slate-500">Looking…</p>}
          <div ref={end} />
        </div>
        <form
          className="flex gap-2 border-t border-slate-200 p-3"
          onSubmit={(event) => {
            event.preventDefault();
            send();
          }}
        >
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            maxLength={2000}
            placeholder="Your question"
            aria-label="Your question"
            className={`${inputStyle} min-w-0 flex-1`}
          />
          <button type="submit" disabled={waiting || !input.trim()} className="rounded-md bg-slate-900 px-3 text-white disabled:opacity-40" aria-label="Send">
            <Send className="h-4 w-4" />
          </button>
        </form>
      </aside>
      {eventId !== null && <EventPanel key={eventId} id={eventId} onClose={() => setEventId(null)} />}
    </>
  );
}
