import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom'
import { 
  Shield, 
  LayoutDashboard, 
  Bell, 
  Search, 
  Network, 
  LogOut,
  User,
  ChevronDown
} from 'lucide-react'
import { useState } from 'react'
import { useAuthStore } from '../store/authStore'

const DashboardLayout = () => {
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()
  
  const sidebarLinks = [
    { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { path: '/alerts', label: 'Alerts', icon: Bell },
    { path: '/analyze', label: 'Analyze Content', icon: Search },
    { path: '/campaigns', label: 'Campaigns', icon: Network },
  ]
  
  const isActive = (path) => location.pathname === path
  
  const handleLogout = () => {
    logout()
    navigate('/login')
  }
  
  return (
    <div className="min-h-screen bg-slate-900 flex">
      {/* Sidebar */}
      <aside className="w-64 bg-slate-800 border-r border-slate-700 fixed h-full">
        {/* Logo */}
        <div className="h-16 flex items-center px-6 border-b border-slate-700">
          <Link to="/" className="flex items-center gap-2">
            <Shield className="h-8 w-8 text-primary-500" />
            <span className="text-xl font-bold text-white">SentinelGuard</span>
          </Link>
        </div>
        
        {/* Navigation */}
        <nav className="p-4 space-y-2">
          {sidebarLinks.map((link) => (
            <Link
              key={link.path}
              to={link.path}
              className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                isActive(link.path)
                  ? 'bg-primary-600 text-white'
                  : 'text-slate-300 hover:text-white hover:bg-slate-700'
              }`}
            >
              <link.icon className="h-5 w-5" />
              {link.label}
              {link.path === '/alerts' && (
                <span className="ml-auto bg-danger-600 text-white text-xs px-2 py-0.5 rounded-full">
                  3
                </span>
              )}
            </Link>
          ))}
        </nav>
        
        {/* Back to Public View */}
        <div className="absolute bottom-20 left-0 right-0 px-4">
          <Link
            to="/"
            className="flex items-center gap-3 px-4 py-3 rounded-lg text-slate-400 hover:text-white hover:bg-slate-700 transition-colors"
          >
            <Shield className="h-5 w-5" />
            Public View
          </Link>
        </div>
      </aside>
      
      {/* Main Content */}
      <div className="flex-1 ml-64">
        {/* Top Header */}
        <header className="h-16 bg-slate-800 border-b border-slate-700 flex items-center justify-between px-6 sticky top-0 z-40">
          <div className="flex items-center gap-4">
            <h1 className="text-lg font-semibold text-white">
              {sidebarLinks.find(l => isActive(l.path))?.label || 'Dashboard'}
            </h1>
          </div>
          
          {/* User Menu */}
          <div className="relative">
            <button
              onClick={() => setUserMenuOpen(!userMenuOpen)}
              className="flex items-center gap-3 px-4 py-2 rounded-lg hover:bg-slate-700 transition-colors"
            >
              <div className="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center">
                <User className="h-4 w-4 text-white" />
              </div>
              <div className="text-left">
                <p className="text-sm font-medium text-white">{user?.name || 'Officer'}</p>
                <p className="text-xs text-slate-400 capitalize">{user?.role || 'officer'}</p>
              </div>
              <ChevronDown className="h-4 w-4 text-slate-400" />
            </button>
            
            {userMenuOpen && (
              <div className="absolute right-0 mt-2 w-48 bg-slate-800 border border-slate-700 rounded-lg shadow-lg py-2">
                <button
                  onClick={handleLogout}
                  className="w-full flex items-center gap-2 px-4 py-2 text-slate-300 hover:bg-slate-700 hover:text-white"
                >
                  <LogOut className="h-4 w-4" />
                  Logout
                </button>
              </div>
            )}
          </div>
        </header>
        
        {/* Page Content */}
        <main className="p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

export default DashboardLayout
