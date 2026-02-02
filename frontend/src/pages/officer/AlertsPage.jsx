import { useState, useEffect } from 'react'
import { Bell, Check, Clock, Filter, AlertTriangle, RefreshCw } from 'lucide-react'
import { dbService, realtimeService } from '../../services/supabase'
import { useAuthStore } from '../../store/authStore'
import toast from 'react-hot-toast'

const AlertsPage = () => {
  const [alerts, setAlerts] = useState([])
  const [filter, setFilter] = useState('all')
  const [isLoading, setIsLoading] = useState(true)
  const { profile } = useAuthStore()

  // Fetch alerts from Supabase
  const fetchAlerts = async () => {
    setIsLoading(true)
    try {
      const filters = filter !== 'all' ? { severity: filter } : {}
      const data = await dbService.getAlerts(filters)
      setAlerts(data)
    } catch (error) {
      console.error('Error fetching alerts:', error)
      toast.error('Failed to load alerts')
    } finally {
      setIsLoading(false)
    }
  }

  // Subscribe to real-time updates
  useEffect(() => {
    fetchAlerts()
    
    // Set up real-time subscription
    const channel = realtimeService.subscribeToAlerts((payload) => {
      console.log('Real-time alert update:', payload)
      
      if (payload.eventType === 'INSERT') {
        setAlerts(prev => [payload.new, ...prev])
        toast.success('🚨 New alert received!', { icon: '🔔' })
      } else if (payload.eventType === 'UPDATE') {
        setAlerts(prev => prev.map(a => 
          a.id === payload.new.id ? payload.new : a
        ))
      } else if (payload.eventType === 'DELETE') {
        setAlerts(prev => prev.filter(a => a.id !== payload.old.id))
      }
    })
    
    return () => {
      realtimeService.unsubscribe(channel)
    }
  }, [filter])

  // Acknowledge alert
  const handleAcknowledge = async (alertId) => {
    try {
      await dbService.acknowledgeAlert(alertId, profile?.id)
      toast.success('Alert acknowledged')
      fetchAlerts()
    } catch (error) {
      toast.error('Failed to acknowledge alert')
    }
  }

  const getSeverityStyles = (severity) => {
    switch (severity) {
      case 'critical': return 'border-l-red-500 bg-red-500/5'
      case 'high': return 'border-l-orange-500 bg-orange-500/5'
      case 'medium': return 'border-l-yellow-500 bg-yellow-500/5'
      default: return 'border-l-slate-500 bg-slate-500/5'
    }
  }

  const getStatusBadge = (status) => {
    switch (status) {
      case 'new': return 'bg-red-500/20 text-red-500'
      case 'acknowledged': return 'bg-blue-500/20 text-blue-500'
      case 'investigating': return 'bg-yellow-500/20 text-yellow-500'
      case 'resolved': return 'bg-green-500/20 text-green-500'
      default: return 'bg-slate-500/20 text-slate-500'
    }
  }

  const newCount = alerts.filter(a => a.status === 'new').length

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-3">
            <Bell className="h-6 w-6 text-danger-500" />
            Alerts
            {newCount > 0 && (
              <span className="bg-danger-600 text-white text-sm px-2 py-1 rounded-full">
                {newCount} new
              </span>
            )}
          </h1>
          <p className="text-slate-400 mt-1">Real-time disinformation alerts</p>
        </div>
        <div className="flex items-center gap-4">
          <button 
            onClick={fetchAlerts}
            className="btn-secondary py-2 px-3 flex items-center gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
          <div className="flex items-center gap-2">
            <Filter className="h-4 w-4 text-slate-400" />
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="input-field py-1 px-3 text-sm"
            >
              <option value="all">All</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
            </select>
          </div>
        </div>
      </div>

      {/* Real-time indicator */}
      <div className="flex items-center gap-2 text-sm text-slate-400">
        <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
        Real-time updates enabled
      </div>

      {/* Alert Stats */}
      <div className="grid grid-cols-4 gap-4">
        <div className="card bg-red-500/10 border-red-500/30">
          <div className="text-red-500 text-2xl font-bold">
            {alerts.filter(a => a.severity === 'critical').length}
          </div>
          <div className="text-slate-400 text-sm">Critical</div>
        </div>
        <div className="card bg-orange-500/10 border-orange-500/30">
          <div className="text-orange-500 text-2xl font-bold">
            {alerts.filter(a => a.severity === 'high').length}
          </div>
          <div className="text-slate-400 text-sm">High</div>
        </div>
        <div className="card bg-yellow-500/10 border-yellow-500/30">
          <div className="text-yellow-500 text-2xl font-bold">
            {alerts.filter(a => a.severity === 'medium').length}
          </div>
          <div className="text-slate-400 text-sm">Medium</div>
        </div>
        <div className="card bg-blue-500/10 border-blue-500/30">
          <div className="text-blue-500 text-2xl font-bold">{newCount}</div>
          <div className="text-slate-400 text-sm">Unread</div>
        </div>
      </div>

      {/* Alerts List */}
      {isLoading ? (
        <div className="text-center py-12">
          <RefreshCw className="h-8 w-8 text-primary-500 animate-spin mx-auto mb-4" />
          <p className="text-slate-400">Loading alerts...</p>
        </div>
      ) : alerts.length === 0 ? (
        <div className="card text-center py-12">
          <Bell className="h-12 w-12 text-slate-600 mx-auto mb-4" />
          <p className="text-slate-400">No alerts found</p>
        </div>
      ) : (
        <div className="space-y-4">
          {alerts.map((alert) => (
            <div
              key={alert.id}
              className={`card border-l-4 ${getSeverityStyles(alert.severity)}`}
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <AlertTriangle className={`h-5 w-5 ${
                      alert.severity === 'critical' ? 'text-red-500' :
                      alert.severity === 'high' ? 'text-orange-500' : 'text-yellow-500'
                    }`} />
                    <h3 className="text-lg font-semibold text-white">{alert.title}</h3>
                  </div>
                  <p className="text-slate-400 mb-4">{alert.description}</p>
                  <div className="flex flex-wrap items-center gap-4 text-sm">
                    <span className={`px-2 py-1 rounded text-xs font-medium uppercase ${getStatusBadge(alert.status)}`}>
                      {alert.status}
                    </span>
                    <span className="text-slate-400 flex items-center gap-1">
                      <Clock className="h-3 w-3" />
                      {new Date(alert.created_at).toLocaleString()}
                    </span>
                    {alert.confidence_score && (
                      <span className="text-slate-400">
                        Confidence: <span className="text-white">{Math.round(alert.confidence_score * 100)}%</span>
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex gap-2">
                  {alert.status === 'new' && (
                    <button 
                      onClick={() => handleAcknowledge(alert.id)}
                      className="btn-primary py-2 px-4 flex items-center gap-2"
                    >
                      <Check className="h-4 w-4" />
                      Acknowledge
                    </button>
                  )}
                  <button className="btn-secondary py-2 px-4">
                    View Details
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default AlertsPage
