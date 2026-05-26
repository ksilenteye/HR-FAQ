import { useEffect, useState } from 'react'
import { Calendar, Heart, Coffee } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { leaveAPI } from '../services/api'

const icons = { annual: Calendar, sick: Heart, casual: Coffee }

export default function Leave() {
  const { language } = useAuth()
  const [balances, setBalances] = useState([])
  const [policies, setPolicies] = useState([])
  const [benefits, setBenefits] = useState([])
  const [loading, setLoading] = useState(true)

  const t = (en, hi) => (language === 'hi' ? hi : en)

  useEffect(() => {
    const load = async () => {
      try {
        const [bal, pol, ben] = await Promise.all([
          leaveAPI.balance(),
          leaveAPI.policies(language),
          leaveAPI.benefits(language),
        ])
        setBalances(bal.data)
        setPolicies(pol.data)
        setBenefits(ben.data)
      } catch {
        /* ignore */
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [language])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin w-8 h-8 border-4 border-hr-600 border-t-transparent rounded-full" />
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">{t('Leave & Benefits', 'अवकाश और लाभ')}</h1>

      <section>
        <h2 className="text-lg font-semibold mb-3">{t('Your Leave Balance', 'आपका अवकाश शेष')}</h2>
        <div className="grid sm:grid-cols-3 gap-4">
          {balances.map((b) => {
            const Icon = icons[b.leave_type] || Calendar
            return (
              <div key={b.leave_type} className="card p-5">
                <div className="flex items-center gap-3 mb-3">
                  <div className="p-2 rounded-lg bg-hr-100 dark:bg-hr-900">
                    <Icon size={20} className="text-hr-600" />
                  </div>
                  <span className="font-medium capitalize">{b.leave_type}</span>
                </div>
                <p className="text-3xl font-bold text-hr-600">{b.remaining_days}</p>
                <p className="text-sm text-slate-500 mt-1">
                  {t('days remaining', 'दिन शेष')} ({b.used_days}/{b.total_days} {t('used', 'उपयोग')})
                </p>
              </div>
            )
          })}
          {balances.length === 0 && (
            <p className="text-slate-500 col-span-3">{t('No leave data found.', 'कोई अवकाश डेटा नहीं मिला।')}</p>
          )}
        </div>
      </section>

      <section>
        <h2 className="text-lg font-semibold mb-3">{t('Leave Policies', 'अवकाश नीतियाँ')}</h2>
        <div className="space-y-3">
          {policies.map((p) => (
            <div key={p.id} className="card p-4">
              <h3 className="font-medium text-hr-700 dark:text-hr-300">{p.question}</h3>
              <p className="text-sm text-slate-600 dark:text-slate-400 mt-2">{p.answer}</p>
            </div>
          ))}
        </div>
      </section>

      <section>
        <h2 className="text-lg font-semibold mb-3">{t('Benefits & Reimbursement', 'लाभ और प्रतिपूर्ति')}</h2>
        <div className="space-y-3">
          {benefits.map((b) => (
            <div key={b.id} className="card p-4">
              <h3 className="font-medium">{b.question}</h3>
              <p className="text-sm text-slate-600 dark:text-slate-400 mt-2">{b.answer}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
