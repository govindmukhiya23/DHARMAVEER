import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { CheckCircle, ExternalLink, Clock, RefreshCw, Globe } from 'lucide-react'
import { rssAPI, gdeltAPI } from '../services/monitoringAPI'

const RealPostsPage = () => {
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [realPosts, setRealPosts] = useState([])
  const [error, setError] = useState(null)

  const fetchRealPosts = async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true)
      else setLoading(true)
      setError(null)

      // Fetch from RSS fact-check feeds and GDELT
      const [rssRes, gdeltRes] = await Promise.allSettled([
        rssAPI.getFactChecks(30),
        gdeltAPI.getMisinfoNews('24h', 30)
      ])

      const posts = []

      // Process RSS fact-check articles - these are trusted sources
      if (rssRes.status === 'fulfilled' && rssRes.value.articles) {
        const rssPosts = rssRes.value.articles.map(article => ({
          id: article.id || `rss_${Date.now()}_${Math.random()}`,
          title: article.title,
          content: article.summary || article.title,
          confidence: 0.95,
          source_url: article.link,
          explanation: `Verified fact-check from ${article.source}`,
          analyzed_at: article.published || new Date().toISOString(),
          modalities: ['text'],
          source: article.source,
          platform: 'Fact-Check'
        }))
        posts.push(...rssPosts)
      }

      // Process GDELT articles - filter LOW risk ones as "verified"
      if (gdeltRes.status === 'fulfilled' && gdeltRes.value.articles) {
        const gdeltPosts = gdeltRes.value.articles
          .filter(a => (a.classification?.fake_score || 0) < 25)
          .slice(0, 10)
          .map(article => ({
            id: article.id || `gdelt_real_${Date.now()}_${Math.random()}`,
            title: article.title,
            content: article.content || article.title,
            confidence: 1 - ((article.classification?.fake_score || 0) / 100),
            source_url: article.url,
            explanation: 'Low misinformation indicators detected',
            analyzed_at: article.collected_at || new Date().toISOString(),
            modalities: ['text'],
            source: 'GDELT',
            platform: article.platform || 'news'
          }))
        posts.push(...gdeltPosts)
      }

      // Sort by confidence
      posts.sort((a, b) => b.confidence - a.confidence)

      setRealPosts(posts.length > 0 ? posts : getDemoPosts())
    } catch (err) {
      console.error('Error fetching real posts:', err)
      setError('Failed to fetch data. Using demo posts.')
      setRealPosts(getDemoPosts())
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  const getDemoPosts = () => [
    {
      id: 'demo_001',
      title: 'Backend not connected - Demo Mode',
      content: 'Start the backend server to see real-time verified content from fact-checkers...',
      confidence: 0.95,
      source_url: '#',
      explanation: 'Demo data. Connect backend at http://localhost:8000',
      analyzed_at: new Date().toISOString(),
      modalities: ['text'],
      source: 'Demo',
      platform: 'demo'
    }
  ]

  useEffect(() => {
    fetchRealPosts()
  }, [])

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20">
        <RefreshCw className="h-12 w-12 text-success-500 animate-spin mb-4" />
        <p className="text-slate-400">Fetching verified content from fact-checkers...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <CheckCircle className="h-8 w-8 text-success-500" />
            Verified Content
          </h1>
          <p className="text-slate-400 mt-2">
            Fact-checked articles from trusted sources (Snopes, PolitiFact, Reuters, etc.)
          </p>
        </div>
        <div className="flex items-center gap-4">
          <button
            onClick={() => fetchRealPosts(true)}
            disabled={refreshing}
            className="flex items-center gap-2 px-4 py-2 bg-success-600 hover:bg-success-700 text-white rounded-lg transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
          <div className="text-right">
            <div className="text-2xl font-bold text-success-500">{realPosts.length}</div>
            <div className="text-sm text-slate-400">Verified articles</div>
          </div>
        </div>
      </div>

      {error && (
        <div className="bg-yellow-500/10 border border-yellow-500/30 text-yellow-400 px-4 py-3 rounded-lg">
          {error}
        </div>
      )}

      <div className="space-y-4">
        {realPosts.map((post) => (
          <Link
            key={post.id}
            to={`/post/${post.id}`}
            className="card block hover:border-success-500 transition-colors"
          >
            <div className="flex flex-wrap items-center gap-3 mb-3">
              <span className="badge-real">VERIFIED</span>
              <span className="text-sm text-slate-400">
                {Math.round(post.confidence * 100)}% confidence
              </span>
              <span className="flex items-center gap-1 text-xs text-slate-500">
                <Globe className="h-3 w-3" />
                {post.source} • {post.platform}
              </span>
              <div className="flex items-center gap-1 text-xs text-slate-500 ml-auto">
                <Clock className="h-3 w-3" />
                {new Date(post.analyzed_at).toLocaleString()}
              </div>
            </div>
            
            <h2 className="text-lg font-semibold text-white mb-2">{post.title}</h2>
            <p className="text-slate-400 mb-4 line-clamp-2">{post.content}</p>
            
            <div className="flex flex-wrap items-center gap-4 text-sm">
              <div className="flex items-center gap-2">
                <span className="text-slate-500">Verification:</span>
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
              {post.source_url && post.source_url !== '#' && (
                <a 
                  href={post.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-1 text-xs text-primary-500 ml-auto hover:text-primary-400"
                  onClick={(e) => e.stopPropagation()}
                >
                  <ExternalLink className="h-3 w-3" />
                  View source
                </a>
              )}
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}

export default RealPostsPage
