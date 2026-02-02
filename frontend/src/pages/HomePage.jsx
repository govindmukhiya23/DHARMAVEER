import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Shield, AlertTriangle, CheckCircle, Search, Zap, Eye, TrendingUp, RefreshCw, Globe, Rss } from 'lucide-react'
import { gdeltAPI, rssAPI, monitoringAPI } from '../services/monitoringAPI'

const HomePage = () => {
  const [recentPosts, setRecentPosts] = useState([])
  const [loading, setLoading] = useState(true)
  const [liveStats, setLiveStats] = useState({
    fakePosts: 0,
    realPosts: 0,
    sourcesMonitored: 0,
    lastUpdated: null
  })
  const features = [
    {
      icon: Search,
      title: 'Multi-Modal Analysis',
      description: 'Analyze text, images, audio, and video for disinformation detection.'
    },
    {
      icon: Zap,
      title: 'Real-Time Detection',
      description: 'Get results in under 3 seconds with our high-performance AI engine.'
    },
    {
      icon: Eye,
      title: 'Explainable AI',
      description: 'Understand why content is flagged with detailed explanations.'
    },
    {
      icon: TrendingUp,
      title: 'Campaign Tracking',
      description: 'Trace disinformation campaigns to their origin.'
    },
  ]

  const stats = [
    { value: liveStats.fakePosts.toString(), label: 'Threats Detected', icon: AlertTriangle, color: 'text-danger-500' },
    { value: liveStats.realPosts.toString(), label: 'Verified Content', icon: CheckCircle, color: 'text-success-500' },
    { value: liveStats.sourcesMonitored.toString(), label: 'Sources Monitored', icon: Globe, color: 'text-primary-500' },
    { value: '24/7', label: 'Live Monitoring', icon: Zap, color: 'text-yellow-500' },
  ]

  useEffect(() => {
    async function fetchData() {
      try {
        setLoading(true)
        
        // Fetch from multiple sources
        const [gdeltRes, rssRes] = await Promise.allSettled([
          gdeltAPI.getMisinfoNews('24h', 10),
          rssAPI.getFactChecks(10)
        ])

        const posts = []
        let fakeCount = 0
        let realCount = 0

        // Process GDELT
        if (gdeltRes.status === 'fulfilled' && gdeltRes.value.articles) {
          gdeltRes.value.articles.forEach(article => {
            const isFake = (article.classification?.fake_score || 0) > 30
            if (isFake) fakeCount++
            else realCount++
            
            posts.push({
              id: article.id,
              title: article.title,
              content: article.content || article.title,
              isFake,
              confidence: isFake 
                ? (article.classification?.fake_score || 50) / 100 
                : 1 - ((article.classification?.fake_score || 0) / 100),
              source: 'GDELT'
            })
          })
        }

        // Process RSS
        if (rssRes.status === 'fulfilled' && rssRes.value.articles) {
          rssRes.value.articles.slice(0, 5).forEach(article => {
            realCount++
            posts.push({
              id: article.id,
              title: article.title,
              content: article.summary || article.title,
              isFake: false,
              confidence: 0.95,
              source: article.source
            })
          })
        }

        // Update live stats
        setLiveStats({
          fakePosts: fakeCount,
          realPosts: realCount,
          sourcesMonitored: 8, // GDELT, RSS feeds (Snopes, PolitiFact, etc.)
          lastUpdated: new Date()
        })

        setRecentPosts(posts.slice(0, 6))
      } catch (error) {
        console.error('Error fetching data:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchData()
    
    // Refresh every 60 seconds
    const interval = setInterval(fetchData, 60000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="space-y-16">
      {/* Hero Section */}
      <section className="text-center py-16">
        <div className="flex justify-center mb-6">
          <div className="p-4 bg-primary-600/20 rounded-full">
            <Shield className="h-16 w-16 text-primary-500" />
          </div>
        </div>
        <h1 className="text-4xl md:text-5xl font-bold text-white mb-6">
          AI-Powered Disinformation
          <span className="text-primary-500"> Detection</span>
        </h1>
        <p className="text-xl text-slate-400 max-w-2xl mx-auto mb-8">
          SentinelGuard uses advanced multi-modal AI to detect, classify, and track 
          disinformation in real-time. Protecting truth in the digital age.
        </p>
        <div className="flex flex-wrap justify-center gap-4">
          <Link to="/fake" className="btn-primary px-8 py-3 text-lg flex items-center gap-2">
            <AlertTriangle className="h-5 w-5" />
            View Fake Posts
          </Link>
          <Link to="/real" className="btn-secondary px-8 py-3 text-lg flex items-center gap-2">
            <CheckCircle className="h-5 w-5" />
            View Real Posts
          </Link>
        </div>
      </section>

      {/* Stats */}
      <section className="grid grid-cols-2 md:grid-cols-4 gap-6">
        {stats.map((stat, index) => (
          <div key={index} className="card text-center">
            <stat.icon className={`h-8 w-8 ${stat.color} mx-auto mb-2`} />
            <div className={`text-3xl font-bold ${stat.color} mb-2`}>{stat.value}</div>
            <div className="text-slate-400">{stat.label}</div>
          </div>
        ))}
      </section>

      {liveStats.lastUpdated && (
        <div className="text-center text-slate-500 text-sm">
          Last updated: {liveStats.lastUpdated.toLocaleTimeString()}
        </div>
      )}

      {/* Features */}
      <section>
        <h2 className="text-2xl font-bold text-white text-center mb-8">
          How It Works
        </h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature, index) => (
            <div key={index} className="card hover:border-primary-500 transition-colors">
              <div className="p-3 bg-primary-600/20 rounded-lg w-fit mb-4">
                <feature.icon className="h-6 w-6 text-primary-500" />
              </div>
              <h3 className="text-lg font-semibold text-white mb-2">{feature.title}</h3>
              <p className="text-slate-400">{feature.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Recent Verified Posts Preview */}
      <section>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-white">Live Feed</h2>
          <Link to="/fake" className="text-primary-500 hover:text-primary-400">
            View all →
          </Link>
        </div>
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <RefreshCw className="h-8 w-8 text-primary-500 animate-spin mr-3" />
            <span className="text-slate-400">Loading real-time data...</span>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {recentPosts.map((post, index) => (
              <Link 
                key={post.id || index} 
                to={post.isFake ? '/fake' : '/real'}
                className="card hover:border-primary-500 transition-colors"
              >
                <div className="flex items-center gap-2 mb-3">
                  <span className={post.isFake ? 'badge-fake' : 'badge-real'}>
                    {post.isFake ? 'FLAGGED' : 'VERIFIED'}
                  </span>
                  <span className="text-sm text-slate-400">
                    {Math.round(post.confidence * 100)}% confidence
                  </span>
                </div>
                <h3 className="text-white font-medium mb-2 line-clamp-2">{post.title}</h3>
                <p className="text-slate-400 text-sm line-clamp-2">{post.content}</p>
                <div className="mt-3 text-xs text-slate-500">
                  Source: {post.source}
                </div>
              </Link>
            ))}
            {recentPosts.length === 0 && !loading && (
              <div className="col-span-3 text-center py-8 text-slate-400">
                <Globe className="h-12 w-12 mx-auto mb-3 opacity-50" />
                <p>No data available. Make sure the backend is running.</p>
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  )
}

export default HomePage
