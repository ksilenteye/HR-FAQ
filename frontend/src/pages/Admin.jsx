import { useEffect, useState } from 'react'
import { Plus, Pencil, Trash2, Users, FileText, MessageSquare } from 'lucide-react'
import { adminAPI, faqAPI } from '../services/api'
import { useAuth } from '../context/AuthContext'

const CATEGORIES = ['leave', 'payroll', 'benefits', 'attendance', 'reimbursement', 'workplace']

const emptyFaq = { question: '', answer: '', category: 'leave', language: 'en', tags: '' }

export default function Admin() {
  const { language } = useAuth()
  const [stats, setStats] = useState(null)
  const [faqs, setFaqs] = useState([])
  const [users, setUsers] = useState([])
  const [modal, setModal] = useState(null)
  const [form, setForm] = useState(emptyFaq)
  const [tab, setTab] = useState('faqs')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadAll()
  }, [])

  const loadAll = async () => {
    setLoading(true)
    try {
      const [s, f, u] = await Promise.all([
        adminAPI.stats(),
        faqAPI.list({ language: 'en' }),
        adminAPI.users(),
      ])
      setStats(s.data)
      setFaqs(f.data)
      setUsers(u.data)
    } catch {
      /* ignore */
    } finally {
      setLoading(false)
    }
  }

  const openCreate = () => {
    setForm(emptyFaq)
    setModal('create')
  }

  const openEdit = (faq) => {
    setForm({
      question: faq.question,
      answer: faq.answer,
      category: faq.category,
      language: faq.language,
      tags: faq.tags || '',
    })
    setModal(faq.id)
  }

  const saveFaq = async () => {
    try {
      if (modal === 'create') {
        await faqAPI.create(form)
      } else {
        await faqAPI.update(modal, form)
      }
      setModal(null)
      loadAll()
    } catch (err) {
      alert(err.response?.data?.detail || 'Save failed')
    }
  }

  const deleteFaq = async (id) => {
    if (!confirm('Deactivate this FAQ?')) return
    await faqAPI.delete(id)
    loadAll()
  }

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <div className="animate-spin w-8 h-8 border-4 border-hr-600 border-t-transparent rounded-full" />
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">Admin Dashboard</h1>

      {/* Stats */}
      <div className="grid sm:grid-cols-4 gap-4">
        {[
          { label: 'Users', value: stats?.total_users, icon: Users },
          { label: 'FAQs', value: stats?.total_faqs, icon: FileText },
          { label: 'Sessions', value: stats?.total_sessions, icon: MessageSquare },
          { label: 'Messages', value: stats?.total_messages, icon: MessageSquare },
        ].map(({ label, value, icon: Icon }) => (
          <div key={label} className="card p-4 flex items-center gap-3">
            <div className="p-2 rounded-lg bg-hr-100 dark:bg-hr-900">
              <Icon size={20} className="text-hr-600" />
            </div>
            <div>
              <p className="text-2xl font-bold">{value ?? 0}</p>
              <p className="text-sm text-slate-500">{label}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div className="flex gap-2 border-b border-slate-200 dark:border-slate-800">
        {['faqs', 'users'].map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-medium capitalize border-b-2 -mb-px transition ${
              tab === t
                ? 'border-hr-600 text-hr-600'
                : 'border-transparent text-slate-500 hover:text-slate-700'
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === 'faqs' && (
        <>
          <div className="flex justify-between items-center">
            <h2 className="text-lg font-semibold">FAQ Management</h2>
            <button onClick={openCreate} className="btn-primary flex items-center gap-2 text-sm">
              <Plus size={16} /> Add FAQ
            </button>
          </div>
          <div className="space-y-2">
            {faqs.map((f) => (
              <div key={f.id} className="card p-4 flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <span className="text-xs capitalize px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800">
                    {f.category} · {f.language}
                  </span>
                  <p className="font-medium mt-1 truncate">{f.question}</p>
                </div>
                <div className="flex gap-2 flex-shrink-0">
                  <button onClick={() => openEdit(f)} className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800">
                    <Pencil size={16} />
                  </button>
                  <button onClick={() => deleteFaq(f.id)} className="p-2 rounded-lg hover:bg-red-50 text-red-600">
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      {tab === 'users' && (
        <div className="card overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-200 dark:border-slate-800 text-left">
                <th className="p-3">Name</th>
                <th className="p-3">Email</th>
                <th className="p-3">Role</th>
                <th className="p-3">Department</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id} className="border-b border-slate-100 dark:border-slate-800">
                  <td className="p-3">{u.full_name}</td>
                  <td className="p-3">{u.email}</td>
                  <td className="p-3 capitalize">{u.role}</td>
                  <td className="p-3">{u.department || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Modal */}
      {modal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="card w-full max-w-lg p-6 space-y-4 max-h-[90vh] overflow-y-auto">
            <h3 className="text-lg font-semibold">{modal === 'create' ? 'Add FAQ' : 'Edit FAQ'}</h3>
            <input
              className="input-field"
              placeholder="Question"
              value={form.question}
              onChange={(e) => setForm({ ...form, question: e.target.value })}
            />
            <textarea
              className="input-field min-h-[120px]"
              placeholder="Answer"
              value={form.answer}
              onChange={(e) => setForm({ ...form, answer: e.target.value })}
            />
            <select
              className="input-field"
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
            >
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <select
              className="input-field"
              value={form.language}
              onChange={(e) => setForm({ ...form, language: e.target.value })}
            >
              <option value="en">English</option>
              <option value="hi">Hindi</option>
            </select>
            <input
              className="input-field"
              placeholder="Tags (comma separated)"
              value={form.tags}
              onChange={(e) => setForm({ ...form, tags: e.target.value })}
            />
            <div className="flex gap-2 justify-end">
              <button onClick={() => setModal(null)} className="btn-secondary">Cancel</button>
              <button onClick={saveFaq} className="btn-primary">Save</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
