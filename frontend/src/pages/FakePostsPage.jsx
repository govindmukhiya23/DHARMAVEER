import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { AlertTriangle, ExternalLink, Clock, RefreshCw, Globe, Calendar, Filter, ChevronDown } from 'lucide-react'
import { gdeltAPI, redditAPI } from '../services/monitoringAPI'

const FakePostsPage = () => {
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [fakePosts, setFakePosts] = useState([])
  const [filteredPosts, setFilteredPosts] = useState([])
  const [error, setError] = useState(null)
  
  // Date filter states
  const [dateFilter, setDateFilter] = useState('all') // all, today, week, month, custom
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [showDatePicker, setShowDatePicker] = useState(false)

  const getSeverityFromThemes = (themes = [], fakeScore = 0) => {
    const criticalThemes = ['HEALTH_MISINFORMATION', 'CONSPIRACY_THEORY', 'FINANCIAL_SCAM']
    const highThemes = ['POLITICAL_MISINFORMATION', 'VIDEO_MANIPULATION', 'FEAR_MONGERING']
    
    if (themes.some(t => criticalThemes.includes(t)) || fakeScore > 70) return 'critical'
    if (themes.some(t => highThemes.includes(t)) || fakeScore > 50) return 'high'
    if (fakeScore > 20) return 'medium'
    return 'low'
  }

  const fetchFakePosts = async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true)
      else setLoading(true)
      setError(null)

      // Fetch from GDELT and Reddit APIs
      const [gdeltRes, redditRes] = await Promise.allSettled([
        gdeltAPI.getMisinfoNews('24h', 20),
        redditAPI.getMisinfoContent(15)
      ])

      const posts = []

      // Process GDELT articles - filter ones with risk indicators
      if (gdeltRes.status === 'fulfilled' && gdeltRes.value.articles) {
        const gdeltPosts = gdeltRes.value.articles
          .filter(a => a.classification?.fake_score > 10 || a.themes?.some(t => 
            ['MISINFORMATION', 'CONSPIRACY', 'HEALTH_MISINFORMATION', 'VIDEO_MANIPULATION', 'CLICKBAIT', 'FINANCIAL_SCAM'].includes(t)
          ))
          .map(article => ({
            id: article.id || `gdelt_${Date.now()}_${Math.random()}`,
            title: article.title || 'Untitled',
            content: article.content || article.title,
            confidence: Math.max((article.classification?.fake_score || 30), 30) / 100,
            severity: getSeverityFromThemes(article.themes, article.classification?.fake_score),
            source_url: article.url,
            explanation: article.classification?.indicators?.join('. ') || 
              (article.themes?.join(', ') || 'Flagged for potential misinformation patterns'),
            analyzed_at: article.collected_at || new Date().toISOString(),
            modalities: ['text'],
            source: article.source || 'GDELT',
            platform: article.platform || 'news'
          }))
        posts.push(...gdeltPosts)
      }

      // Process Reddit posts - filter ones with risk factors
      if (redditRes.status === 'fulfilled' && redditRes.value.posts) {
        const redditPosts = redditRes.value.posts
          .filter(p => p.risk_analysis?.risk_score > 15)
          .map(post => ({
            id: post.id,
            title: post.title,
            content: post.content || post.title,
            confidence: Math.max((post.risk_analysis?.risk_score || 30), 30) / 100,
            severity: post.risk_analysis?.risk_level || 'medium',
            source_url: post.url,
            explanation: post.risk_analysis?.risk_factors?.join('. ') || 'Flagged for suspicious patterns',
            analyzed_at: post.created_utc || new Date().toISOString(),
            modalities: ['text'],
            source: 'Reddit',
            platform: `r/${post.subreddit}`
          }))
        posts.push(...redditPosts)
      }

      // Sort by date (latest first)
      posts.sort((a, b) => new Date(b.analyzed_at) - new Date(a.analyzed_at))

      setFakePosts(posts.length > 0 ? posts : getDemoPosts())
      setFilteredPosts(posts.length > 0 ? posts : getDemoPosts())
    } catch (err) {
      console.error('Error fetching fake posts:', err)
      setError('Failed to fetch data. Using demo posts.')
      setFakePosts(getDemoPosts())
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  const getDemoPosts = () => [
    {
      id: 'demo_001',
      title: 'Backend not connected - Demo Mode',
      content: 'Start the backend server to see real-time misinformation detection...',
      confidence: 0.85,
      severity: 'medium',
      source_url: '#',
      explanation: 'Demo data. Connect backend at http://localhost:8000',
      analyzed_at: new Date().toISOString(),
      modalities: ['text'],
      source: 'Demo',
      platform: 'demo'
    }
  ]

  // Filter posts by date
  const applyDateFilter = (posts, filter, start, end) => {
    const now = new Date()
    let filtered = [...posts]

    switch (filter) {
      case 'today':
        const todayStart = new Date(now.getFullYear(), now.getMonth(), now.getDate())
        filtered = posts.filter(p => new Date(p.analyzed_at) >= todayStart)
        break
      case 'week':
        const weekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
        filtered = posts.filter(p => new Date(p.analyzed_at) >= weekAgo)
        break
      case 'month':
        const monthAgo = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000)
        filtered = posts.filter(p => new Date(p.analyzed_at) >= monthAgo)
        break
      case 'custom':
        if (start) {
          const startDate = new Date(start)
          filtered = filtered.filter(p => new Date(p.analyzed_at) >= startDate)
        }
        if (end) {
          const endDate = new Date(end)
          endDate.setHours(23, 59, 59, 999)
          filtered = filtered.filter(p => new Date(p.analyzed_at) <= endDate)
        }
        break
      default:
        break
    }

    return filtered
  }

  // Apply filter when filter settings change
  useEffect(() => {
    const filtered = applyDateFilter(fakePosts, dateFilter, startDate, endDate)
    setFilteredPosts(filtered)
  }, [fakePosts, dateFilter, startDate, endDate])

  const formatRelativeTime = (dateString) => {
    const date = new Date(dateString)
    const now = new Date()
    const diffMs = now - date
    const diffMins = Math.floor(diffMs / 60000)
    const diffHours = Math.floor(diffMs / 3600000)
    const diffDays = Math.floor(diffMs / 86400000)

    if (diffMins < 1) return 'Just now'
    if (diffMins < 60) return `${diffMins}m ago`
    if (diffHours < 24) return `${diffHours}h ago`
    if (diffDays < 7) return `${diffDays}d ago`
    return date.toLocaleDateString()
  }

  useEffect(() => {
    fetchFakePosts()
  }, [])

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical': return 'text-red-500 bg-red-500/20'
      case 'high': return 'text-orange-500 bg-orange-500/20'
      case 'medium': return 'text-yellow-500 bg-yellow-500/20'
      default: return 'text-slate-400 bg-slate-500/20'
    }
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20">
        <RefreshCw className="h-12 w-12 text-primary-500 animate-spin mb-4" />
        <p className="text-slate-400">Scanning for misinformation...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <AlertTriangle className="h-8 w-8 text-danger-500" />
            Flagged Content
          </h1>
          <p className="text-slate-400 mt-2">
            Real-time detection of potential misinformation from multiple sources
          </p>
        </div>
        <div className="flex items-center gap-4">
          <button
            onClick={() => fetchFakePosts(true)}
            disabled={refreshing}
            className="flex items-center gap-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
          <div className="text-right">
            <div className="text-2xl font-bold text-danger-500">{filteredPosts.length}</div>
            <div className="text-sm text-slate-400">Total detected</div>
          </div>
        </div>
      </div>

      {/* Date Filter Section */}
      <div className="card">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2 text-slate-400">
            <Filter className="h-4 w-4" />
            <span className="text-sm font-medium">Filter by Date:</span>
          </div>
          
          <div className="flex flex-wrap gap-2">
            {[
              { value: 'all', label: 'All Time' },
              { value: 'today', label: 'Today' },
              { value: 'week', label: 'Last 7 Days' },
              { value: 'month', label: 'Last 30 Days' },
              { value: 'custom', label: 'Custom Range' }
            ].map((option) => (
              <button
                key={option.value}
                onClick={() => {
                  setDateFilter(option.value)
                  if (option.value !== 'custom') setShowDatePicker(false)
                  if (option.value === 'custom') setShowDatePicker(true)
                }}
                className={`px-3 py-1.5 text-sm rounded-lg transition-colors ${
                  dateFilter === option.value
                    ? 'bg-primary-600 text-white'
                    : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                }`}
              >
                {option.label}
              </button>
            ))}
          </div>

          {/* Custom Date Picker */}
          {showDatePicker && (
            <div className="flex items-center gap-3 ml-auto">
              <div className="flex items-center gap-2">
                <label className="text-xs text-slate-400">From:</label>
                <input
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="bg-slate-700 text-white text-sm px-3 py-1.5 rounded-lg border border-slate-600 focus:border-primary-500 focus:outline-none"
                />
              </div>
              <div className="flex items-center gap-2">
                <label className="text-xs text-slate-400">To:</label>
                <input
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="bg-slate-700 text-white text-sm px-3 py-1.5 rounded-lg border border-slate-600 focus:border-primary-500 focus:outline-none"
                />
              </div>
              <button
                onClick={() => {
                  setStartDate('')
                  setEndDate('')
                }}
                className="text-xs text-slate-400 hover:text-white"
              >
                Clear
              </button>
            </div>
          )}
        </div>
        
        {dateFilter !== 'all' && (
          <div className="mt-3 pt-3 border-t border-slate-700 text-sm text-slate-400">
            Showing {filteredPosts.length} of {fakePosts.length} posts
            {dateFilter === 'today' && ' from today'}
            {dateFilter === 'week' && ' from the last 7 days'}
            {dateFilter === 'month' && ' from the last 30 days'}
            {dateFilter === 'custom' && startDate && ` from ${startDate}`}
            {dateFilter === 'custom' && endDate && ` to ${endDate}`}
          </div>
        )}
      </div>

      {error && (
        <div className="bg-yellow-500/10 border border-yellow-500/30 text-yellow-400 px-4 py-3 rounded-lg">
          {error}
        </div>
      )}

      <div className="space-y-4">
        {filteredPosts.length === 0 ? (
          <div className="card text-center py-12">
            <Calendar className="h-12 w-12 text-slate-500 mx-auto mb-4" />
            <p className="text-slate-400">No posts found for the selected date range</p>
            <button
              onClick={() => setDateFilter('all')}
              className="mt-4 text-primary-500 hover:text-primary-400"
            >
              Show all posts
            </button>
          </div>
        ) : (
          filteredPosts.map((post) => (
          <Link
            key={post.id}
            to={`/post/${post.id}`}
            className="card block hover:border-danger-500 transition-colors"
          >
            <div className="flex flex-wrap items-center gap-3 mb-3">
              <span className="badge-fake">FLAGGED</span>
              <span className={`px-2 py-0.5 rounded text-xs font-medium uppercase ${getSeverityColor(post.severity)}`}>
                {post.severity}
              </span>
              <span className="text-sm text-slate-400">
                {Math.round(post.confidence * 100)}% risk score
              </span>
              <span className="flex items-center gap-1 text-xs text-slate-500">
                <Globe className="h-3 w-3" />
                {post.source} • {post.platform}
              </span>
              <div className="flex items-center gap-2 text-xs text-slate-500 ml-auto">
                <Clock className="h-3 w-3" />
                <span className="text-primary-400 font-medium">{formatRelativeTime(post.analyzed_at)}</span>
                <span className="text-slate-600">•</span>
                <span>{new Date(post.analyzed_at).toLocaleDateString('en-US', { 
                  month: 'short', 
                  day: 'numeric',
                  year: 'numeric',
                  hour: '2-digit',
                  minute: '2-digit'
                })}</span>
              </div>
            </div>
            
            <h2 className="text-lg font-semibold text-white mb-2">{post.title}</h2>
            <p className="text-slate-400 mb-4 line-clamp-2">{post.content}</p>
            
            <div className="flex flex-wrap items-center gap-4 text-sm">
              <div className="flex items-center gap-2">
                <span className="text-slate-500">Analysis:</span>
                <span className="text-slate-300">{post.explanation}</span>
              </div>
            </div>
            
            <div className="flex flex-wrap items-center gap-2 mt-4 pt-4 border-t border-slate-700">
              <span className="text-xs text-slate-500">Modalities:</span>
              {post.modalities.map((mod) => (
                <span key={mod} className="px-2 py-0.5 bg-slate-700 rounded text-xs text-slate-300 capitalize">
                  {mod}
                </span>
              ))}
              {post.source_url && (
                <span className="flex items-center gap-1 text-xs text-primary-500 ml-auto">
                  <ExternalLink className="h-3 w-3" />
                  View source
                </span>
              )}
            </div>
          </Link>
        ))
        )}
      </div>
    </div>
  )
}

export default FakePostsPage
