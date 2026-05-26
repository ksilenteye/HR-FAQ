import { useEffect, useState } from 'react'
import { faqAPI } from '../services/api'
import { useAuth } from '../context/AuthContext'

const CATEGORIES = [
  { value: '', label: 'All', labelHi: 'सभी' },
  { value: 'leave', label: 'Leave', labelHi: 'अवकाश' },
  { value: 'payroll', label: 'Payroll', labelHi: 'वेतन' },
  { value: 'benefits', label: 'Benefits', labelHi: 'लाभ' },
  { value: 'attendance', label: 'Attendance', labelHi: 'उपस्थिति' },
  { value: 'reimbursement', label: 'Reimbursement', labelHi: 'प्रतिपूर्ति' },
  { value: 'workplace', label: 'Workplace', labelHi: 'कार्यस्थल' },
]

export default function FAQBrowse() {
  const { language } = useAuth()
  const [faqs, setFaqs] = useState([])
  const [category, setCategory] = useState('')
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  const t = (en, hi) => (language === 'hi' ? hi : en)

  useEffect(() => {
    load()
  }, [category, language])

  const load = async () => {
    setLoading(true)
    try {
      const res = await faqAPI.list({
        language,
        category: category || undefined,
        search: search || undefined,
      })
      setFaqs(res.data)
    } catch {
      /* ignore */
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">{t('HR Knowledge Base', 'HR ज्ञान आधार')}</h1>

      <div className="flex flex-wrap gap-2">
        {CATEGORIES.map((c) => (
          <button
            key={c.value}
            onClick={() => setCategory(c.value)}
            className={`px-3 py-1.5 rounded-full text-sm transition ${
              category === c.value
                ? 'bg-hr-600 text-white'
                : 'bg-slate-100 dark:bg-slate-800 hover:bg-slate-200'
            }`}
          >
            {t(c.label, c.labelHi)}
          </button>
        ))}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          load()
        }}
        className="flex gap-2"
      >
        <input
          className="input-field flex-1"
          placeholder={t('Search FAQs...', 'FAQ खोजें...')}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button type="submit" className="btn-primary">{t('Search', 'खोजें')}</button>
      </form>

      {loading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin w-8 h-8 border-4 border-hr-600 border-t-transparent rounded-full" />
        </div>
      ) : (
        <div className="space-y-3">
          {faqs.map((f) => (
            <div key={f.id} className="card p-5">
              <span className="text-xs px-2 py-0.5 rounded-full bg-hr-100 dark:bg-hr-900 text-hr-700 capitalize">
                {f.category}
              </span>
              <h3 className="font-semibold mt-2">{f.question}</h3>
              <p className="text-sm text-slate-600 dark:text-slate-400 mt-2">{f.answer}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
