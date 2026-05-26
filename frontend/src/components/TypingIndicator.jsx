/** Animated typing dots shown while AI is generating a response */
export default function TypingIndicator() {
  return (
    <div className="flex items-center gap-1 px-4 py-3">
      <span className="w-2 h-2 rounded-full bg-hr-400 typing-dot" />
      <span className="w-2 h-2 rounded-full bg-hr-400 typing-dot" />
      <span className="w-2 h-2 rounded-full bg-hr-400 typing-dot" />
    </div>
  )
}
