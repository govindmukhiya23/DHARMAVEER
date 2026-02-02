import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Network, MapPin, Clock, Users, AlertTriangle } from 'lucide-react'

const CampaignDetailsPage = () => {
  const { campaignId } = useParams()

  // Mock campaign data
  const campaign = {
    id: campaignId,
    name: 'Health Misinformation Wave',
    description: 'Coordinated campaign spreading false medical claims across multiple platforms',
    status: 'active',
    severity: 'critical',
    first_detected: '2026-02-01T10:30:00Z',
    total_posts: 47,
    estimated_reach: 250000,
    origin_detected: true,
    origin_platform: 'Twitter',
    origin_url: 'https://twitter.com/example/status/123',
    propagation: [
      { platform: 'Twitter', posts: 15, reach: 50000, time: '10:30 AM', is_origin: true },
      { platform: 'Facebook', posts: 18, reach: 100000, time: '12:45 PM', is_origin: false },
      { platform: 'Reddit', posts: 8, reach: 75000, time: '2:20 PM', is_origin: false },
      { platform: 'Instagram', posts: 6, reach: 25000, time: '4:00 PM', is_origin: false },
    ],
    related_posts: [
      { id: 'post_003', title: 'False health claims', platform: 'Twitter', confidence: 97 },
      { id: 'post_005', title: 'Reposted misinformation', platform: 'Facebook', confidence: 92 },
      { id: 'post_007', title: 'Health hoax viral', platform: 'Reddit', confidence: 89 },
    ]
  }

  return (
    <div className="space-y-6">
      {/* Back button */}
      <Link
        to="/campaigns"
        className="inline-flex items-center gap-2 text-slate-400 hover:text-white transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Campaigns
      </Link>

      {/* Header */}
      <div className="card">
        <div className="flex items-center gap-3 mb-4">
          <Network className="h-6 w-6 text-warning-500" />
          <h1 className="text-2xl font-bold text-white">{campaign.name}</h1>
          <span className="px-3 py-1 rounded-full text-sm font-medium bg-red-500/20 text-red-500 uppercase">
            {campaign.status}
          </span>
        </div>
        <p className="text-slate-400 mb-6">{campaign.description}</p>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          <div>
            <span className="text-slate-500 text-sm">Total Posts</span>
            <p className="text-2xl font-bold text-white">{campaign.total_posts}</p>
          </div>
          <div>
            <span className="text-slate-500 text-sm">Estimated Reach</span>
            <p className="text-2xl font-bold text-white">{campaign.estimated_reach.toLocaleString()}</p>
          </div>
          <div>
            <span className="text-slate-500 text-sm">First Detected</span>
            <p className="text-lg text-white">{new Date(campaign.first_detected).toLocaleDateString()}</p>
          </div>
          <div>
            <span className="text-slate-500 text-sm">Origin Status</span>
            <p className={`text-lg font-medium ${campaign.origin_detected ? 'text-success-500' : 'text-warning-500'}`}>
              {campaign.origin_detected ? '✓ Detected' : 'Investigating'}
            </p>
          </div>
        </div>
      </div>

      {/* Origin Info */}
      {campaign.origin_detected && (
        <div className="card border-success-500/50">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <MapPin className="h-5 w-5 text-success-500" />
            Ground Zero - Origin Detected
          </h2>
          <div className="bg-success-500/10 p-4 rounded-lg">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-success-500/20 rounded-lg">
                <Network className="h-8 w-8 text-success-500" />
              </div>
              <div>
                <p className="text-white font-medium">Platform: {campaign.origin_platform}</p>
                <a 
                  href={campaign.origin_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-primary-500 text-sm hover:underline"
                >
                  {campaign.origin_url}
                </a>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Propagation Timeline */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4">Propagation Timeline</h2>
        <div className="space-y-4">
          {campaign.propagation.map((node, index) => (
            <div 
              key={index}
              className={`flex items-center gap-4 p-4 rounded-lg ${
                node.is_origin ? 'bg-success-500/10 border border-success-500/30' : 'bg-slate-700/50'
              }`}
            >
              <div className={`w-3 h-3 rounded-full ${
                node.is_origin ? 'bg-success-500' : 'bg-primary-500'
              }`} />
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <span className="font-medium text-white">{node.platform}</span>
                  {node.is_origin && (
                    <span className="text-xs bg-success-500/20 text-success-500 px-2 py-0.5 rounded">
                      ORIGIN
                    </span>
                  )}
                </div>
                <div className="text-sm text-slate-400 flex items-center gap-4 mt-1">
                  <span className="flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    {node.time}
                  </span>
                  <span>{node.posts} posts</span>
                  <span className="flex items-center gap-1">
                    <Users className="h-3 w-3" />
                    {node.reach.toLocaleString()} reach
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Related Posts */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4">Related Posts</h2>
        <div className="space-y-3">
          {campaign.related_posts.map((post) => (
            <div
              key={post.id}
              className="flex items-center justify-between p-4 bg-slate-700/50 rounded-lg"
            >
              <div className="flex items-center gap-3">
                <AlertTriangle className="h-4 w-4 text-danger-500" />
                <div>
                  <p className="text-white">{post.title}</p>
                  <p className="text-sm text-slate-400">{post.platform}</p>
                </div>
              </div>
              <span className="text-danger-500">{post.confidence}% fake</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default CampaignDetailsPage
