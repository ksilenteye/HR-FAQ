import { useEffect, useState } from 'react'
import { Search, Wallet } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { payrollAPI } from '../services/api'

export default function Payroll() {
  const { language } = useAuth()
  const [faqs, setFaqs] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  const t = (en, hi) => (language === 'hi' ? hi : en)

  useEffect(() => {
    loadFaqs()
  }, [language])

  const loadFaqs = async (q) => {
    setLoading(true)
    try {
      const res = await payrollAPI.faqs({ language, search: q || undefined })
      setFaqs(res.data)
    } catch {
      /* ignore */
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e) => {
    e.preventDefault()
    loadFaqs(search)
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <Wallet className="text-hr-600" size={28} />
        <h1 className="text-2xl font-bold">{t('Payroll FAQs', 'वेतन FAQ')}</h1>
      </div>

      <form onSubmit={handleSearch} className="flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
          <input
            className="input-field pl-10"
            placeholder={t('Search payroll questions...', 'वेतन प्रश्न खोजें...')}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <button type="submit" className="btn-primary">{t('Search', 'खोजें')}</button>
      </form>

      {loading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin w-8 h-8 border-4 border-hr-600 border-t-transparent rounded-full" />
        </div>
      ) : (
        <div className="space-y-3">
          {faqs.map((f) => (
            <div key={f.id} className="card p-5 animate-fade-in">
              <h3 className="font-semibold text-hr-700 dark:text-hr-300">{f.question}</h3>
              <p className="text-sm text-slate-600 dark:text-slate-400 mt-2 leading-relaxed">{f.answer}</p>
            </div>
          ))}
          {faqs.length === 0 && (
            <p className="text-center text-slate-500 py-8">{t('No FAQs found.', 'कोई FAQ नहीं मिला।')}</p>
          )}
        </div>
      )}
    </div>
  )
}
