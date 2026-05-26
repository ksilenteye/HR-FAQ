import { Bot, User } from 'lucide-react'

export default function ChatMessage({ message, sources }) {
  const isUser = message.role === 'user'

  return (
    <div
      className={`flex gap-3 animate-slide-up ${isUser ? 'flex-row-reverse' : ''}`}
    >
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          isUser
            ? 'bg-hr-600 text-white'
            : 'bg-slate-200 dark:bg-slate-700 text-hr-700 dark:text-hr-300'
        }`}
      >
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>

      <div className={`max-w-[80%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div
          className={`px-4 py-3 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap ${
            isUser
              ? 'bg-hr-600 text-white rounded-br-md'
              : 'bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-bl-md shadow-sm'
          }`}
        >
          {message.content}
        </div>
        {!isUser && sources?.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1">
            {sources.map((s) => (
              <span
                key={s.id}
                className="text-xs px-2 py-0.5 rounded-full bg-hr-50 dark:bg-hr-950 text-hr-700 dark:text-hr-300 border border-hr-200 dark:border-hr-800"
              >
                {s.category}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
