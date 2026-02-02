import { useState, useEffect } from 'react'
import { AlertTriangle, CheckCircle, Bell, TrendingUp, Clock, Activity, Globe, Rss, MessageSquare, Shield, RefreshCw, ExternalLink } from 'lucide-react'
import { Link } from 'react-router-dom'
import { monitoringAPI, gdeltAPI, rssAPI, redditAPI } from '../../services/monitoringAPI'

const OfficerDashboard = () => {
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [dashboardData, setDashboardData] = useState(null)
  const [gdeltNews, setGdeltNews] = useState([])
  const [factChecks, setFactChecks] = useState([])
  const [redditPosts, setRedditPosts] = useState([])
  const [serviceStatus, setServiceStatus] = useState(null)
  const [error, setError] = useState(null)

  // Stats computed from data
  const [stats, setStats] = useState([
    { label: 'News Monitored', value: '0', icon: Globe, color: 'text-primary-500' },
    { label: 'High Risk Items', value: '0', icon: AlertTriangle, color: 'text-danger-500' },
    { label: 'Fact Checks', value: '0', icon: CheckCircle, color: 'text-success-500' },
    { label: 'Reddit Posts', value: '0', icon: MessageSquare, color: 'text-warning-500' },
  ])

  const fetchData = async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true)
      else setLoading(true)
      setError(null)

      // Fetch all data concurrently
      const [statusRes, gdeltRes, rssRes, redditRes] = await Promise.allSettled([
        monitoringAPI.getStatus(),
        gdeltAPI.getMisinfoNews('24h', 10),
        rssAPI.getFactChecks(24),
        redditAPI.getMisinfoContent(10)
      ])

      // Process status
      if (statusRes.status === 'fulfilled') {
        setServiceStatus(statusRes.value)
      }

      // Process GDELT news
      let gdeltArticles = []
      if (gdeltRes.status === 'fulfilled' && gdeltRes.value.articles) {
        gdeltArticles = gdeltRes.value.articles
        setGdeltNews(gdeltArticles)
      }

      // Process fact checks
      let factCheckArticles = []
      if (rssRes.status === 'fulfilled' && rssRes.value.articles) {
        factCheckArticles = rssRes.value.articles
        setFactChecks(factCheckArticles)
      }

      // Process Reddit
      let redditItems = []
      if (redditRes.status === 'fulfilled' && redditRes.value.posts) {
        redditItems = redditRes.value.posts
        setRedditPosts(redditItems)
      }

      // Count high risk items
      const highRiskCount = gdeltArticles.filter(
        a => a.classification?.risk_level === 'high' || a.classification?.risk_level === 'critical'
      ).length + redditItems.filter(
        p => p.risk_analysis?.risk_level === 'high'
      ).length

      // Update stats
      setStats([
        { label: 'News Monitored', value: gdeltArticles.length.toString(), icon: Globe, color: 'text-primary-500' },
        { label: 'High Risk Items', value: highRiskCount.toString(), icon: AlertTriangle, color: 'text-danger-500' },
        { label: 'Fact Checks', value: factCheckArticles.length.toString(), icon: CheckCircle, color: 'text-success-500' },
        { label: 'Reddit Posts', value: redditItems.length.toString(), icon: MessageSquare, color: 'text-warning-500' },
      ])

    } catch (err) {
      console.error('Dashboard fetch error:', err)
      setError('Failed to fetch monitoring data. Backend may be offline.')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    fetchData()
    // Refresh every 5 minutes
    const interval = setInterval(() => fetchData(true), 300000)
    return () => clearInterval(interval)
  }, [])

  const formatTime = (dateString) => {
    if (!dateString) return 'Unknown'
    const date = new Date(dateString)
    const now = new Date()
    const diffMs = now - date
    const diffMins = Math.floor(diffMs / 60000)
    if (diffMins < 60) return `${diffMins}m ago`
    const diffHours = Math.floor(diffMins / 60)
    if (diffHours < 24) return `${diffHours}h ago`
    return date.toLocaleDateString()
  }

  const getRiskColor = (level) => {
    switch (level) {
      case 'critical': return 'bg-red-500'
      case 'high': return 'bg-orange-500'
      case 'medium': return 'bg-yellow-500'
      default: return 'bg-green-500'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-2xl font-bold text-white mb-2">🛡️ SentinelGuard Dashboard</h1>
          <p className="text-slate-400">Real-time disinformation monitoring powered by FREE APIs</p>
        </div>
        <button
          onClick={() => fetchData(true)}
          disabled={refreshing}
          className="flex items-center gap-2 px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded-lg text-white transition-colors disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${refreshing ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="bg-danger-600/20 border border-danger-600/50 rounded-lg p-4 text-danger-500">
          {error}
        </div>
      )}

      {/* Service Status */}
      {serviceStatus && (
        <div className="card bg-slate-800/50">
          <h3 className="text-sm font-medium text-slate-400 mb-2">Active Services (All FREE)</h3>
          <div className="flex flex-wrap gap-3">
            {Object.entries(serviceStatus.services || {}).map(([name, info]) => (
              <span
                key={name}
                className={`px-3 py-1 rounded-full text-xs font-medium ${
                  info.status === 'active' ? 'bg-success-600/20 text-success-500' : 'bg-yellow-600/20 text-yellow-500'
                }`}
              >
                {name.toUpperCase()}: {info.status}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((stat, index) => (
          <div key={index} className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-slate-400 text-sm">{stat.label}</p>
                <p className="text-2xl font-bold text-white mt-1">{stat.value}</p>
              </div>
              <div className={`p-3 rounded-lg bg-slate-700 ${stat.color}`}>
                <stat.icon className="h-6 w-6" />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* GDELT Global News */}
        <div className="card">
          <div className="flex justify-between items-center mb-4">
            <div className="flex items-center gap-2">
              <Globe className="h-5 w-5 text-primary-500" />
              <h2 className="text-lg font-semibold text-white">Global News (GDELT)</h2>
            </div>
            <span className="text-xs text-slate-500">FREE - No API Key</span>
          </div>
          <div className="space-y-3 max-h-80 overflow-y-auto">
            {gdeltNews.length === 0 ? (
              <p className="text-slate-400 text-sm">No news articles loaded</p>
            ) : (
              gdeltNews.slice(0, 5).map((article, idx) => (
                <div key={idx} className="p-3 bg-slate-700/50 rounded-lg">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1">
                      <a
                        href={article.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-white text-sm font-medium hover:text-primary-400 line-clamp-2"
                      >
                        {article.title}
                      </a>
                      <div className="flex items-center gap-2 mt-1">
                        <span className="text-xs text-slate-400">{article.platform}</span>
                        {article.classification && (
                          <span className={`text-xs px-2 py-0.5 rounded-full ${
                            article.classification.risk_level === 'high' || article.classification.risk_level === 'critical'
                              ? 'bg-danger-600/20 text-danger-500'
                              : article.classification.risk_level === 'medium'
                                ? 'bg-warning-600/20 text-warning-500'
                                : 'bg-success-600/20 text-success-500'
                          }`}>
                            Risk: {article.classification.fake_score?.toFixed(0) || 0}%
                          </span>
                        )}
                      </div>
                    </div>
                    <ExternalLink className="h-4 w-4 text-slate-500 flex-shrink-0" />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Fact Checks */}
        <div className="card">
          <div className="flex justify-between items-center mb-4">
            <div className="flex items-center gap-2">
              <CheckCircle className="h-5 w-5 text-success-500" />
              <h2 className="text-lg font-semibold text-white">Latest Fact Checks (RSS)</h2>
            </div>
            <span className="text-xs text-slate-500">FREE - RSS Feeds</span>
          </div>
          <div className="space-y-3 max-h-80 overflow-y-auto">
            {factChecks.length === 0 ? (
              <p className="text-slate-400 text-sm">No fact checks loaded</p>
            ) : (
              factChecks.slice(0, 5).map((article, idx) => (
                <div key={idx} className="p-3 bg-slate-700/50 rounded-lg">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1">
                      <a
                        href={article.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-white text-sm font-medium hover:text-primary-400 line-clamp-2"
                      >
                        {article.title}
                      </a>
                      <div className="flex items-center gap-2 mt-1">
                        <span className="text-xs text-success-500">{article.source}</span>
                        <span className="text-xs text-slate-400">{formatTime(article.published_at)}</span>
                      </div>
                    </div>
                    <Shield className="h-4 w-4 text-success-500 flex-shrink-0" />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Reddit Monitoring */}
      <div className="card">
        <div className="flex justify-between items-center mb-4">
          <div className="flex items-center gap-2">
            <MessageSquare className="h-5 w-5 text-orange-500" />
            <h2 className="text-lg font-semibold text-white">Reddit Monitoring</h2>
          </div>
          <span className="text-xs text-slate-500">FREE - PRAW API</span>
        </div>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {redditPosts.length === 0 ? (
            <p className="text-slate-400 text-sm col-span-full">No Reddit posts loaded (demo mode or API not configured)</p>
          ) : (
            redditPosts.slice(0, 6).map((post, idx) => (
              <div key={idx} className="p-4 bg-slate-700/50 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`w-2 h-2 rounded-full ${getRiskColor(post.risk_analysis?.risk_level)}`}></span>
                  <span className="text-xs text-slate-400">r/{post.subreddit}</span>
                  <span className="text-xs text-slate-500">• {post.score} pts</span>
                </div>
                <a
                  href={post.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-white text-sm font-medium hover:text-primary-400 line-clamp-2"
                >
                  {post.title}
                </a>
                {post.risk_analysis?.risk_factors?.length > 0 && (
                  <p className="text-xs text-danger-400 mt-2">
                    ⚠️ {post.risk_analysis.risk_factors[0]}
                  </p>
                )}
              </div>
            ))
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Link
            to="/analyze"
            className="p-4 bg-primary-600/20 border border-primary-600/50 rounded-lg hover:bg-primary-600/30 transition-colors text-center"
          >
            <TrendingUp className="h-8 w-8 text-primary-500 mx-auto mb-2" />
            <span className="text-white font-medium">Analyze Content</span>
          </Link>
          <Link
            to="/alerts"
            className="p-4 bg-danger-600/20 border border-danger-600/50 rounded-lg hover:bg-danger-600/30 transition-colors text-center"
          >
            <Bell className="h-8 w-8 text-danger-500 mx-auto mb-2" />
            <span className="text-white font-medium">View Alerts</span>
          </Link>
          <Link
            to="/campaigns"
            className="p-4 bg-warning-600/20 border border-warning-600/50 rounded-lg hover:bg-warning-600/30 transition-colors text-center"
          >
            <Activity className="h-8 w-8 text-warning-500 mx-auto mb-2" />
            <span className="text-white font-medium">Track Campaigns</span>
          </Link>
        </div>
      </div>

      {/* API Attribution */}
      <div className="text-center text-slate-500 text-xs">
        <p>Powered by FREE APIs: GDELT Project • RSS Feeds (PolitiFact, Snopes, Reuters) • Reddit PRAW • URLhaus</p>
      </div>
    </div>
  )
}

export default OfficerDashboard
