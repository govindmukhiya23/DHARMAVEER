import { Link } from 'react-router-dom'
import { Network, Users, Clock, AlertTriangle, ExternalLink } from 'lucide-react'

const CampaignsPage = () => {
  const campaigns = [
    {
      id: 'campaign_001',
      name: 'Health Misinformation Wave',
      description: 'Coordinated campaign spreading false medical claims',
      status: 'active',
      severity: 'critical',
      posts: 47,
      reach: 250000,
      first_detected: '2026-02-01',
      origin_detected: true
    },
    {
      id: 'campaign_002',
      name: 'Political Image Manipulation',
      description: 'Deepfake images used for political misinformation',
      status: 'investigating',
      severity: 'high',
      posts: 12,
      reach: 75000,
      first_detected: '2026-02-02',
      origin_detected: false
    },
  ]

  const getStatusBadge = (status) => {
    switch (status) {
      case 'active': return 'bg-red-500/20 text-red-500'
      case 'investigating': return 'bg-yellow-500/20 text-yellow-500'
      case 'contained': return 'bg-blue-500/20 text-blue-500'
      case 'resolved': return 'bg-green-500/20 text-green-500'
      default: return 'bg-slate-500/20 text-slate-500'
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-3">
          <Network className="h-6 w-6 text-warning-500" />
          Campaign Tracking
        </h1>
        <p className="text-slate-400 mt-1">Monitor and trace disinformation campaigns</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card">
          <div className="text-2xl font-bold text-white">2</div>
          <div className="text-slate-400 text-sm">Active Campaigns</div>
        </div>
        <div className="card">
          <div className="text-2xl font-bold text-white">59</div>
          <div className="text-slate-400 text-sm">Total Posts</div>
        </div>
        <div className="card">
          <div className="text-2xl font-bold text-white">325K</div>
          <div className="text-slate-400 text-sm">Est. Reach</div>
        </div>
        <div className="card">
          <div className="text-2xl font-bold text-white">1</div>
          <div className="text-slate-400 text-sm">Origins Found</div>
        </div>
      </div>

      {/* Campaigns List */}
      <div className="space-y-4">
        {campaigns.map((campaign) => (
          <Link
            key={campaign.id}
            to={`/campaigns/${campaign.id}`}
            className="card block hover:border-primary-500 transition-colors"
          >
            <div className="flex items-start justify-between gap-4">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-2">
                  <AlertTriangle className={`h-5 w-5 ${
                    campaign.severity === 'critical' ? 'text-red-500' :
                    campaign.severity === 'high' ? 'text-orange-500' : 'text-yellow-500'
                  }`} />
                  <h3 className="text-lg font-semibold text-white">{campaign.name}</h3>
                  <span className={`px-2 py-1 rounded text-xs font-medium uppercase ${getStatusBadge(campaign.status)}`}>
                    {campaign.status}
                  </span>
                </div>
                <p className="text-slate-400 mb-4">{campaign.description}</p>
                
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                  <div>
                    <span className="text-slate-500">Posts</span>
                    <p className="text-white font-medium">{campaign.posts}</p>
                  </div>
                  <div>
                    <span className="text-slate-500">Est. Reach</span>
                    <p className="text-white font-medium">{campaign.reach.toLocaleString()}</p>
                  </div>
                  <div>
                    <span className="text-slate-500">First Detected</span>
                    <p className="text-white font-medium">{campaign.first_detected}</p>
                  </div>
                  <div>
                    <span className="text-slate-500">Origin</span>
                    <p className={campaign.origin_detected ? 'text-success-500' : 'text-warning-500'}>
                      {campaign.origin_detected ? 'Detected' : 'Investigating'}
                    </p>
                  </div>
                </div>
              </div>
              <ExternalLink className="h-5 w-5 text-slate-400" />
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}

export default CampaignsPage
