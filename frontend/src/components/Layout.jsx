import { Link, useLocation, useNavigate } from 'react-router-dom'
import {
  MessageSquare, LayoutDashboard, FileText, Calendar, Wallet,
  Sun, Moon, LogOut, Globe, Menu, X,
} from 'lucide-react'
import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'

const navItems = [
  { path: '/chat', label: 'Chat', icon: MessageSquare, labelHi: 'चैट' },
  { path: '/leave', label: 'Leave', icon: Calendar, labelHi: 'अवकाश' },
  { path: '/payroll', label: 'Payroll', icon: Wallet, labelHi: 'वेतन' },
  { path: '/faqs', label: 'FAQs', icon: FileText, labelHi: 'FAQ' },
]

export default function Layout({ children }) {
  const { user, logout, language, changeLanguage, isAdmin } = useAuth()
  const { dark, toggle } = useTheme()
  const location = useLocation()
  const navigate = useNavigate()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const t = (en, hi) => (language === 'hi' ? hi : en)

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const toggleLang = () => changeLanguage(language === 'en' ? 'hi' : 'en')

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-slate-950">
      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-hr-900 text-white transform transition-transform lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex flex-col h-full p-4">
          <div className="flex items-center gap-3 px-2 py-4 border-b border-hr-700">
            <div className="w-10 h-10 rounded-xl bg-hr-500 flex items-center justify-center font-bold text-lg">
              HR
            </div>
            <div>
              <h1 className="font-semibold text-sm leading-tight">HR FAQ Chatbot</h1>
              <p className="text-hr-300 text-xs">{t('Employee Portal', 'कर्मचारी पोर्टल')}</p>
            </div>
          </div>

          <nav className="flex-1 mt-6 space-y-1">
            {navItems.map(({ path, label, labelHi, icon: Icon }) => (
              <Link
                key={path}
                to={path}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg transition-colors ${
                  location.pathname === path
                    ? 'bg-hr-600 text-white'
                    : 'text-hr-200 hover:bg-hr-800'
                }`}
              >
                <Icon size={18} />
                <span>{t(label, labelHi)}</span>
              </Link>
            ))}
            {isAdmin && (
              <Link
                to="/admin"
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg transition-colors ${
                  location.pathname === '/admin'
                    ? 'bg-hr-600 text-white'
                    : 'text-hr-200 hover:bg-hr-800'
                }`}
              >
                <LayoutDashboard size={18} />
                <span>{t('Admin', 'एडमिन')}</span>
              </Link>
            )}
          </nav>

          <div className="border-t border-hr-700 pt-4 space-y-2">
            <p className="px-3 text-xs text-hr-400 truncate">{user?.full_name}</p>
            <p className="px-3 text-xs text-hr-500 truncate">{user?.email}</p>
          </div>
        </div>
      </aside>

      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Main */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 bg-white/80 dark:bg-slate-900/80 backdrop-blur border-b border-slate-200 dark:border-slate-800 px-4 py-3 flex items-center justify-between gap-4">
          <button
            className="lg:hidden p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800"
            onClick={() => setSidebarOpen(!sidebarOpen)}
          >
            {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
          </button>

          <div className="flex items-center gap-2 ml-auto">
            <button
              onClick={toggleLang}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 transition"
              title="Switch language"
            >
              <Globe size={16} />
              {language === 'en' ? 'EN' : 'हिं'}
            </button>
            <button
              onClick={toggle}
              className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 transition"
            >
              {dark ? <Sun size={18} /> : <Moon size={18} />}
            </button>
            <button
              onClick={handleLogout}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm text-red-600 hover:bg-red-50 dark:hover:bg-red-950/30 transition"
            >
              <LogOut size={16} />
              <span className="hidden sm:inline">{t('Logout', 'लॉगआउट')}</span>
            </button>
          </div>
        </header>

        <main className="flex-1 overflow-auto p-4 lg:p-6">{children}</main>
      </div>
    </div>
  )
}
