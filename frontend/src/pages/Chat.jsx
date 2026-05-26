import { useState, useEffect, useRef } from 'react'
import { Send, Plus, Trash2, MessageSquare } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { chatAPI } from '../services/api'
import ChatMessage from '../components/ChatMessage'
import TypingIndicator from '../components/TypingIndicator'

const SUGGESTIONS_EN = [
  'How many annual leave days do I have?',
  'When is salary credited?',
  'How do I download my payslip?',
  'What health insurance does the company provide?',
  'How do I apply for leave?',
]

const SUGGESTIONS_HI = [
  'मेरे पास कितने वार्षिक अवकाश बचे हैं?',
  'वेतन कब जमा होता है?',
  'मैं पेस्लिप कैसे डाउनलोड करूं?',
  'कंपनी कौन सा स्वास्थ्य बीमा प्रदान करती है?',
  'मैं अवकाश के लिए कैसे आवेदन करूं?',
]

export default function Chat() {
  const { language } = useAuth()
  const [sessions, setSessions] = useState([])
  const [activeSession, setActiveSession] = useState(null)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [typing, setTyping] = useState(false)
  const bottomRef = useRef(null)

  const t = (en, hi) => (language === 'hi' ? hi : en)
  const suggestions = language === 'hi' ? SUGGESTIONS_HI : SUGGESTIONS_EN

  useEffect(() => {
    loadSessions()
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, typing])

  const loadSessions = async () => {
    try {
      const res = await chatAPI.getSessions()
      setSessions(res.data)
    } catch {
      /* ignore */
    }
  }

  const loadSession = async (id) => {
    try {
      const res = await chatAPI.getSession(id)
      setActiveSession(res.data.id)
      setMessages(res.data.messages || [])
    } catch {
      /* ignore */
    }
  }

  const newChat = () => {
    setActiveSession(null)
    setMessages([])
  }

  const deleteSession = async (id, e) => {
    e.stopPropagation()
    try {
      await chatAPI.deleteSession(id)
      if (activeSession === id) newChat()
      loadSessions()
    } catch {
      /* ignore */
    }
  }

  const sendMessage = async (text) => {
    const msg = text || input.trim()
    if (!msg || loading) return
    setInput('')
    setLoading(true)
    setTyping(true)

    const tempUser = { role: 'user', content: msg, id: Date.now() }
    setMessages((prev) => [...prev, tempUser])

    try {
      const res = await chatAPI.sendMessage({
        message: msg,
        session_id: activeSession,
        language,
      })
      setActiveSession(res.data.session_id)
      setMessages((prev) => [
        ...prev.filter((m) => m.id !== tempUser.id),
        res.data.message,
        { ...res.data.reply, sources: res.data.sources },
      ])
      loadSessions()
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: t(
            'Sorry, something went wrong. Please try again.',
            'क्षमा करें, कुछ गलत हो गया। कृपया पुनः प्रयास करें।'
          ),
          id: Date.now() + 1,
        },
      ])
    } finally {
      setLoading(false)
      setTyping(false)
    }
  }

  return (
    <div className="h-[calc(100vh-8rem)] flex gap-4">
      {/* Session sidebar */}
      <div className="hidden md:flex flex-col w-56 card p-3">
        <button onClick={newChat} className="btn-primary flex items-center justify-center gap-2 text-sm mb-3">
          <Plus size={16} />
          {t('New Chat', 'नई चैट')}
        </button>
        <div className="flex-1 overflow-y-auto space-y-1">
          {sessions.map((s) => (
            <button
              key={s.id}
              onClick={() => loadSession(s.id)}
              className={`w-full text-left px-3 py-2 rounded-lg text-sm truncate flex items-center gap-2 group ${
                activeSession === s.id
                  ? 'bg-hr-100 dark:bg-hr-900 text-hr-800 dark:text-hr-200'
                  : 'hover:bg-slate-100 dark:hover:bg-slate-800'
              }`}
            >
              <MessageSquare size={14} className="flex-shrink-0" />
              <span className="flex-1 truncate">{s.title}</span>
              <Trash2
                size={14}
                className="opacity-0 group-hover:opacity-100 text-red-500 flex-shrink-0"
                onClick={(e) => deleteSession(s.id, e)}
              />
            </button>
          ))}
        </div>
      </div>

      {/* Chat area */}
      <div className="flex-1 flex flex-col card overflow-hidden">
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center animate-fade-in">
              <div className="w-16 h-16 rounded-2xl bg-hr-100 dark:bg-hr-900 flex items-center justify-center mb-4">
                <MessageSquare size={32} className="text-hr-600" />
              </div>
              <h2 className="text-xl font-semibold mb-2">
                {t('How can I help you today?', 'आज मैं आपकी कैसे मदद कर सकता हूँ?')}
              </h2>
              <p className="text-slate-500 text-sm mb-6 max-w-md">
                {t(
                  'Ask about leave, payroll, benefits, attendance, or workplace policies.',
                  'अवकाश, वेतन, लाभ, उपस्थिति या कार्यस्थल नीतियों के बारे में पूछें।'
                )}
              </p>
              <div className="flex flex-wrap gap-2 justify-center max-w-lg">
                {suggestions.map((s) => (
                  <button
                    key={s}
                    onClick={() => sendMessage(s)}
                    className="text-sm px-3 py-2 rounded-full border border-hr-200 dark:border-hr-800 text-hr-700 dark:text-hr-300 hover:bg-hr-50 dark:hover:bg-hr-950 transition"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((m) => (
            <ChatMessage
              key={m.id}
              message={m}
              sources={typeof m.sources === 'string' ? JSON.parse(m.sources || '[]') : m.sources}
            />
          ))}
          {typing && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-slate-200 dark:bg-slate-700" />
              <div className="card rounded-2xl rounded-bl-md">
                <TypingIndicator />
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="p-4 border-t border-slate-200 dark:border-slate-800">
          <form
            onSubmit={(e) => {
              e.preventDefault()
              sendMessage()
            }}
            className="flex gap-2"
          >
            <input
              className="input-field flex-1"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={t('Ask an HR question...', 'एक HR प्रश्न पूछें...')}
              disabled={loading}
            />
            <button type="submit" className="btn-primary px-4" disabled={loading || !input.trim()}>
              <Send size={18} />
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
