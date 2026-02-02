import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, ExternalLink, Clock, AlertTriangle, CheckCircle, Info } from 'lucide-react'

const PostDetailsPage = () => {
  const { postId } = useParams()

  // Mock data - replace with API call
  const post = {
    id: postId,
    title: 'Health Misinformation Spreading',
    content: `This post contains false claims about medical treatments that contradict established medical science. 
    
The content suggests unproven remedies as alternatives to evidence-based medicine, which could potentially harm individuals who follow this advice.

Multiple claims in this content have been debunked by medical professionals and health organizations worldwide.`,
    verification_status: 'fake',
    confidence: 0.97,
    severity: 'critical',
    source_url: 'https://social.example.com/health-post',
    explanation: 'Claims contradict peer-reviewed medical research and WHO guidelines. The suggested treatments have no scientific evidence supporting their effectiveness.',
    analyzed_at: '2026-02-02T09:15:00Z',
    modalities: [
      {
        type: 'text',
        is_fake: true,
        confidence: 0.97,
        explanation: 'Text analysis detected multiple disinformation indicators including false medical claims.'
      }
    ],
    fusion_score: 0.97,
    analysis_details: {
      indicators_found: 5,
      model_version: 'v1.0',
      processing_time: '1.2s'
    }
  }

  const isFake = post.verification_status === 'fake'

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      {/* Back button */}
      <Link
        to={isFake ? '/fake' : '/real'}
        className="inline-flex items-center gap-2 text-slate-400 hover:text-white transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to {isFake ? 'Fake' : 'Real'} Posts
      </Link>

      {/* Header */}
      <div className="card">
        <div className="flex flex-wrap items-center gap-3 mb-4">
          {isFake ? (
            <span className="badge-fake flex items-center gap-1">
              <AlertTriangle className="h-4 w-4" />
              FAKE
            </span>
          ) : (
            <span className="badge-real flex items-center gap-1">
              <CheckCircle className="h-4 w-4" />
              REAL
            </span>
          )}
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${
            post.severity === 'critical' ? 'bg-red-500/20 text-red-500' :
            post.severity === 'high' ? 'bg-orange-500/20 text-orange-500' :
            'bg-yellow-500/20 text-yellow-500'
          }`}>
            {post.severity?.toUpperCase()} SEVERITY
          </span>
        </div>

        <h1 className="text-2xl font-bold text-white mb-4">{post.title}</h1>

        <div className="flex flex-wrap items-center gap-4 text-sm text-slate-400 mb-6">
          <div className="flex items-center gap-1">
            <Clock className="h-4 w-4" />
            Analyzed: {new Date(post.analyzed_at).toLocaleString()}
          </div>
          {post.source_url && (
            <a
              href={post.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-primary-500 hover:text-primary-400"
            >
              <ExternalLink className="h-4 w-4" />
              View Original Source
            </a>
          )}
        </div>

        <div className="prose prose-invert max-w-none">
          <p className="text-slate-300 whitespace-pre-line">{post.content}</p>
        </div>
      </div>

      {/* Analysis Results */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Info className="h-5 w-5 text-primary-500" />
          AI Analysis Results
        </h2>

        {/* Confidence Score */}
        <div className="mb-6">
          <div className="flex justify-between items-center mb-2">
            <span className="text-slate-400">Confidence Score</span>
            <span className="text-2xl font-bold text-white">
              {Math.round(post.confidence * 100)}%
            </span>
          </div>
          <div className="h-3 bg-slate-700 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full ${isFake ? 'bg-danger-500' : 'bg-success-500'}`}
              style={{ width: `${post.confidence * 100}%` }}
            />
          </div>
        </div>

        {/* Explanation */}
        <div className="mb-6">
          <h3 className="text-sm font-medium text-slate-400 mb-2">Explanation</h3>
          <p className="text-slate-300 bg-slate-700/50 p-4 rounded-lg">
            {post.explanation}
          </p>
        </div>

        {/* Modality Breakdown */}
        <div>
          <h3 className="text-sm font-medium text-slate-400 mb-3">Modality Analysis</h3>
          <div className="space-y-3">
            {post.modalities.map((mod, index) => (
              <div key={index} className="bg-slate-700/50 p-4 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-medium text-white capitalize">{mod.type}</span>
                  <span className={mod.is_fake ? 'text-danger-500' : 'text-success-500'}>
                    {mod.is_fake ? 'Fake Detected' : 'Verified Real'}
                  </span>
                </div>
                <p className="text-sm text-slate-400">{mod.explanation}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Technical Details */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4">Technical Details</h2>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          <div>
            <span className="text-slate-400 text-sm">Fusion Score</span>
            <p className="text-white font-medium">{post.fusion_score}</p>
          </div>
          <div>
            <span className="text-slate-400 text-sm">Processing Time</span>
            <p className="text-white font-medium">{post.analysis_details.processing_time}</p>
          </div>
          <div>
            <span className="text-slate-400 text-sm">Model Version</span>
            <p className="text-white font-medium">{post.analysis_details.model_version}</p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default PostDetailsPage
