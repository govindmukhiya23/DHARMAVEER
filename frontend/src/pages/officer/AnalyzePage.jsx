import { useState, useRef } from 'react'
import { Search, Upload, Loader2, AlertTriangle, CheckCircle, FileText, Image, Link as LinkIcon, Shield, Video, Music, Globe } from 'lucide-react'
import toast from 'react-hot-toast'
import { classifyAPI, urlCheckAPI } from '../../services/monitoringAPI'

const API_BASE = 'http://localhost:8000'

const AnalyzePage = () => {
  const [activeTab, setActiveTab] = useState('text')
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [textContent, setTextContent] = useState('')
  const [urlContent, setUrlContent] = useState('')
  const [postUrlContent, setPostUrlContent] = useState('')
  const [titleContent, setTitleContent] = useState('')
  const [result, setResult] = useState(null)
  const [selectedFile, setSelectedFile] = useState(null)
  
  const imageInputRef = useRef(null)
  const videoInputRef = useRef(null)
  const audioInputRef = useRef(null)

  const handleTextAnalysis = async () => {
    if (!textContent.trim()) {
      toast.error('Please enter content to analyze')
      return
    }

    setIsAnalyzing(true)
    setResult(null)

    try {
      // Call the real classification API
      const startTime = Date.now()
      const classificationResult = await classifyAPI.classify(
        textContent,
        titleContent || null,
        urlContent || null
      )
      const processingTime = ((Date.now() - startTime) / 1000).toFixed(2)

      setResult({
        verdict: classificationResult.is_likely_fake ? 'LIKELY FAKE' : 'LIKELY REAL',
        confidence: classificationResult.confidence,
        fake_score: classificationResult.fake_score,
        credibility_score: classificationResult.credibility_score,
        risk_level: classificationResult.risk_level,
        indicators: classificationResult.indicators || [],
        recommendations: classificationResult.recommendations || [],
        linguistic_analysis: classificationResult.linguistic_analysis,
        source_analysis: classificationResult.source_analysis,
        processing_time: `${processingTime}s`
      })
      toast.success('Analysis complete!')
    } catch (error) {
      console.error('Analysis error:', error)
      toast.error('Analysis failed. Make sure the backend is running.')
      // Fallback to demo result
      setResult({
        verdict: textContent.toLowerCase().includes('fake') || 
                 textContent.toLowerCase().includes('hoax') ? 'LIKELY FAKE' : 'LIKELY REAL',
        confidence: 0.75,
        fake_score: 35,
        credibility_score: 50,
        risk_level: 'medium',
        indicators: ['Demo mode - backend not connected'],
        recommendations: ['Start the backend server for real analysis'],
        processing_time: '0.1s (demo)'
      })
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handlePostURLAnalysis = async () => {
    if (!postUrlContent.trim()) {
      toast.error('Please enter a post/article URL to analyze')
      return
    }

    setIsAnalyzing(true)
    setResult(null)

    try {
      const response = await fetch(`${API_BASE}/analyze/url`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer demo-token'
        },
        body: JSON.stringify({ url: postUrlContent })
      })
      
      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || 'Failed to analyze URL')
      }
      
      const data = await response.json()
      
      setResult({
        verdict: data.is_fake ? 'LIKELY FAKE' : 'LIKELY REAL',
        confidence: data.confidence,
        fake_score: data.final_score * 100,
        credibility_score: (1 - data.final_score) * 100,
        risk_level: data.severity,
        indicators: [
          `Content extracted: ${data.content_length} characters`,
          data.explanation
        ],
        recommendations: [
          data.is_fake ? '⚠️ This content shows signs of misinformation' : '✓ Content appears credible',
          'Always verify with multiple sources'
        ],
        content_preview: data.content_preview,
        processing_time: `${data.processing_time_ms}ms`
      })
      toast.success('URL content analyzed!')
    } catch (error) {
      console.error('URL analysis error:', error)
      toast.error(error.message || 'Failed to analyze URL content')
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handleURLCheck = async () => {
    if (!urlContent.trim()) {
      toast.error('Please enter a URL to check')
      return
    }

    setIsAnalyzing(true)
    setResult(null)

    try {
      const urlResult = await urlCheckAPI.checkURL(urlContent)
      setResult({
        verdict: urlResult.is_safe ? 'SAFE URL' : 'SUSPICIOUS URL',
        confidence: 1 - (urlResult.threat_score / 100),
        fake_score: urlResult.threat_score,
        risk_level: urlResult.threat_level,
        indicators: urlResult.threat_types || [],
        recommendations: [
          urlResult.is_safe 
            ? '✓ No threats detected in this URL'
            : '⚠️ Exercise caution with this URL'
        ],
        source_analysis: urlResult.details,
        processing_time: '1.0s'
      })
      toast.success('URL check complete!')
    } catch (error) {
      console.error('URL check error:', error)
      toast.error('URL check failed')
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handleFileUpload = (e, type) => {
    const file = e.target.files?.[0]
    if (file) {
      setSelectedFile({ file, type })
      toast.success(`${type.charAt(0).toUpperCase() + type.slice(1)} "${file.name}" selected`)
    }
  }

  const handleMediaAnalysis = async () => {
    if (!selectedFile) {
      toast.error('Please select a file first')
      return
    }

    setIsAnalyzing(true)
    setResult(null)

    try {
      const formData = new FormData()
      formData.append(selectedFile.type, selectedFile.file)
      
      const response = await fetch(`${API_BASE}/analyze/${selectedFile.type}`, {
        method: 'POST',
        headers: {
          'Authorization': 'Bearer demo-token'
        },
        body: formData
      })
      
      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || `Failed to analyze ${selectedFile.type}`)
      }
      
      const data = await response.json()
      
      const indicators = []
      if (selectedFile.type === 'image') {
        indicators.push(`File: ${data.content_preview || selectedFile.file.name}`)
        indicators.push(data.modality_results?.[0]?.explanation || 'Image analyzed for manipulation')
      } else if (selectedFile.type === 'video') {
        indicators.push(`File: ${data.filename} (${data.file_size_mb}MB)`)
        indicators.push(`Deepfake probability: ${(data.deepfake_probability * 100).toFixed(1)}%`)
        if (data.manipulation_detected) indicators.push('⚠️ Manipulation detected')
      } else if (selectedFile.type === 'audio') {
        indicators.push(`File: ${data.filename} (${data.file_size_mb}MB)`)
        indicators.push(`Synthetic speech probability: ${(data.synthetic_speech_probability * 100).toFixed(1)}%`)
        if (data.voice_cloning_detected) indicators.push('⚠️ Voice cloning detected')
      }
      
      setResult({
        verdict: data.final_verdict || data.verdict,
        confidence: data.confidence || (data.modality_results?.[0]?.confidence) || 0.8,
        fake_score: (data.final_score || 0.3) * 100,
        credibility_score: (1 - (data.final_score || 0.3)) * 100,
        risk_level: data.severity,
        indicators,
        recommendations: [
          data.is_fake || data.final_verdict === 'FAKE'
            ? '⚠️ This media shows signs of manipulation'
            : '✓ No significant manipulation detected',
          'AI detection is not 100% accurate - use human judgment'
        ],
        processing_time: `${data.processing_time_ms}ms`
      })
      toast.success(`${selectedFile.type.charAt(0).toUpperCase() + selectedFile.type.slice(1)} analysis complete!`)
    } catch (error) {
      console.error('Media analysis error:', error)
      toast.error(error.message || `Failed to analyze ${selectedFile.type}`)
      // Demo fallback
      setResult({
        verdict: 'LIKELY REAL',
        confidence: 0.78,
        fake_score: 22,
        credibility_score: 78,
        risk_level: 'low',
        indicators: [`Demo: ${selectedFile.file.name} analyzed`, 'No manipulation detected (demo mode)'],
        recommendations: ['Backend analysis unavailable - showing demo result'],
        processing_time: '0.5s (demo)'
      })
    } finally {
      setIsAnalyzing(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-3">
          <Search className="h-6 w-6 text-primary-500" />
          Analyze Content
        </h1>
        <p className="text-slate-400 mt-1">Submit content for AI-powered disinformation detection</p>
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-700 pb-2">
        <button
          onClick={() => { setActiveTab('text'); setResult(null); setSelectedFile(null); }}
          className={`px-4 py-2 rounded-t-lg flex items-center gap-2 ${
            activeTab === 'text'
              ? 'bg-primary-600 text-white'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <FileText className="h-4 w-4" />
          Text
        </button>
        <button
          onClick={() => { setActiveTab('posturl'); setResult(null); setSelectedFile(null); }}
          className={`px-4 py-2 rounded-t-lg flex items-center gap-2 ${
            activeTab === 'posturl'
              ? 'bg-primary-600 text-white'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <Globe className="h-4 w-4" />
          Post/Article URL
        </button>
        <button
          onClick={() => { setActiveTab('url'); setResult(null); setSelectedFile(null); }}
          className={`px-4 py-2 rounded-t-lg flex items-center gap-2 ${
            activeTab === 'url'
              ? 'bg-primary-600 text-white'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <LinkIcon className="h-4 w-4" />
          URL Safety
        </button>
        <button
          onClick={() => { setActiveTab('image'); setResult(null); setSelectedFile(null); }}
          className={`px-4 py-2 rounded-t-lg flex items-center gap-2 ${
            activeTab === 'image'
              ? 'bg-primary-600 text-white'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <Image className="h-4 w-4" />
          Image
        </button>
        <button
          onClick={() => { setActiveTab('video'); setResult(null); setSelectedFile(null); }}
          className={`px-4 py-2 rounded-t-lg flex items-center gap-2 ${
            activeTab === 'video'
              ? 'bg-primary-600 text-white'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <Video className="h-4 w-4" />
          Video
        </button>
        <button
          onClick={() => { setActiveTab('audio'); setResult(null); setSelectedFile(null); }}
          className={`px-4 py-2 rounded-t-lg flex items-center gap-2 ${
            activeTab === 'audio'
              ? 'bg-primary-600 text-white'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <Music className="h-4 w-4" />
          Audio
        </button>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Input Section */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Input Content</h2>

          {activeTab === 'text' ? (
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-slate-400 mb-1">Title (optional)</label>
                <input
                  type="text"
                  value={titleContent}
                  onChange={(e) => setTitleContent(e.target.value)}
                  placeholder="Article or post title..."
                  className="input-field w-full"
                />
              </div>
              <div>
                <label className="block text-sm text-slate-400 mb-1">Source URL (optional)</label>
                <input
                  type="text"
                  value={urlContent}
                  onChange={(e) => setUrlContent(e.target.value)}
                  placeholder="https://example.com/article"
                  className="input-field w-full"
                />
              </div>
              <div>
                <label className="block text-sm text-slate-400 mb-1">Content to analyze *</label>
                <textarea
                  value={textContent}
                  onChange={(e) => setTextContent(e.target.value)}
                  placeholder="Paste or type content to analyze for disinformation..."
                  className="input-field w-full h-48 resize-none"
                />
              </div>
              <button
                onClick={handleTextAnalysis}
                disabled={isAnalyzing}
                className="btn-primary w-full py-3 flex items-center justify-center gap-2"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Search className="h-5 w-5" />
                    Analyze Text
                  </>
                )}
              </button>
            </div>
          ) : activeTab === 'posturl' ? (
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-slate-400 mb-1">Post or Article URL</label>
                <input
                  type="text"
                  value={postUrlContent}
                  onChange={(e) => setPostUrlContent(e.target.value)}
                  placeholder="https://news-site.com/article/headline"
                  className="input-field w-full"
                />
              </div>
              <div className="bg-slate-700/50 p-4 rounded-lg">
                <h4 className="text-sm font-medium text-white mb-2">Post/Article URL Analysis:</h4>
                <ul className="text-xs text-slate-400 space-y-1">
                  <li>✓ Fetches article content from URL</li>
                  <li>✓ Extracts text from webpage</li>
                  <li>✓ AI-powered content analysis</li>
                  <li>✓ Detects misinformation patterns</li>
                </ul>
              </div>
              <button
                onClick={handlePostURLAnalysis}
                disabled={isAnalyzing || !postUrlContent.trim()}
                className="btn-primary w-full py-3 flex items-center justify-center gap-2"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    Fetching & Analyzing...
                  </>
                ) : (
                  <>
                    <Globe className="h-5 w-5" />
                    Analyze Article Content
                  </>
                )}
              </button>
            </div>
          ) : activeTab === 'url' ? (
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-slate-400 mb-1">URL to check for threats</label>
                <input
                  type="text"
                  value={urlContent}
                  onChange={(e) => setUrlContent(e.target.value)}
                  placeholder="https://suspicious-site.com/article"
                  className="input-field w-full"
                />
              </div>
              <div className="bg-slate-700/50 p-4 rounded-lg">
                <h4 className="text-sm font-medium text-white mb-2">URL Threat Check includes:</h4>
                <ul className="text-xs text-slate-400 space-y-1">
                  <li>✓ URLhaus malware database (FREE)</li>
                  <li>✓ Domain reputation analysis</li>
                  <li>✓ Phishing pattern detection</li>
                  <li>✓ Brand impersonation check</li>
                </ul>
              </div>
              <button
                onClick={handleURLCheck}
                disabled={isAnalyzing || !urlContent.trim()}
                className="btn-primary w-full py-3 flex items-center justify-center gap-2"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    Checking URL...
                  </>
                ) : (
                  <>
                    <Shield className="h-5 w-5" />
                    Check URL Safety
                  </>
                )}
              </button>
            </div>
          ) : activeTab === 'image' ? (
            <div className="space-y-4">
              <label className="block">
                <div className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors cursor-pointer ${
                  selectedFile?.type === 'image' ? 'border-primary-500 bg-primary-500/10' : 'border-slate-600 hover:border-primary-500'
                }`}>
                  <Image className="h-12 w-12 text-slate-400 mx-auto mb-4" />
                  {selectedFile?.type === 'image' ? (
                    <>
                      <p className="text-primary-400 mb-2">✓ {selectedFile.file.name}</p>
                      <p className="text-slate-500 text-sm">Click to change file</p>
                    </>
                  ) : (
                    <>
                      <p className="text-slate-300 mb-2">Drop an image here or click to upload</p>
                      <p className="text-slate-500 text-sm">Supports: JPG, PNG, GIF, WebP (max 10MB)</p>
                    </>
                  )}
                </div>
                <input
                  ref={imageInputRef}
                  type="file"
                  accept="image/*"
                  onChange={(e) => handleFileUpload(e, 'image')}
                  className="hidden"
                />
              </label>
              <div className="bg-slate-700/50 p-4 rounded-lg">
                <h4 className="text-sm font-medium text-white mb-2">Image Analysis includes:</h4>
                <ul className="text-xs text-slate-400 space-y-1">
                  <li>✓ AI manipulation detection</li>
                  <li>✓ Deepfake image detection</li>
                  <li>✓ Metadata analysis</li>
                  <li>✓ Reverse image search indicators</li>
                </ul>
              </div>
              <button
                onClick={handleMediaAnalysis}
                disabled={isAnalyzing || !selectedFile || selectedFile.type !== 'image'}
                className="btn-primary w-full py-3 flex items-center justify-center gap-2"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    Analyzing Image...
                  </>
                ) : (
                  <>
                    <Search className="h-5 w-5" />
                    Analyze Image
                  </>
                )}
              </button>
            </div>
          ) : activeTab === 'video' ? (
            <div className="space-y-4">
              <label className="block">
                <div className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors cursor-pointer ${
                  selectedFile?.type === 'video' ? 'border-primary-500 bg-primary-500/10' : 'border-slate-600 hover:border-primary-500'
                }`}>
                  <Video className="h-12 w-12 text-slate-400 mx-auto mb-4" />
                  {selectedFile?.type === 'video' ? (
                    <>
                      <p className="text-primary-400 mb-2">✓ {selectedFile.file.name}</p>
                      <p className="text-slate-500 text-sm">Click to change file</p>
                    </>
                  ) : (
                    <>
                      <p className="text-slate-300 mb-2">Drop a video here or click to upload</p>
                      <p className="text-slate-500 text-sm">Supports: MP4, MPEG, AVI, WebM (max 50MB)</p>
                    </>
                  )}
                </div>
                <input
                  ref={videoInputRef}
                  type="file"
                  accept="video/*"
                  onChange={(e) => handleFileUpload(e, 'video')}
                  className="hidden"
                />
              </label>
              <div className="bg-slate-700/50 p-4 rounded-lg">
                <h4 className="text-sm font-medium text-white mb-2">Video Analysis includes:</h4>
                <ul className="text-xs text-slate-400 space-y-1">
                  <li>✓ Deepfake detection (face analysis)</li>
                  <li>✓ Lip-sync analysis</li>
                  <li>✓ Frame manipulation detection</li>
                  <li>✓ Audio-visual consistency check</li>
                </ul>
              </div>
              <button
                onClick={handleMediaAnalysis}
                disabled={isAnalyzing || !selectedFile || selectedFile.type !== 'video'}
                className="btn-primary w-full py-3 flex items-center justify-center gap-2"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    Analyzing Video...
                  </>
                ) : (
                  <>
                    <Search className="h-5 w-5" />
                    Analyze Video
                  </>
                )}
              </button>
            </div>
          ) : activeTab === 'audio' ? (
            <div className="space-y-4">
              <label className="block">
                <div className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors cursor-pointer ${
                  selectedFile?.type === 'audio' ? 'border-primary-500 bg-primary-500/10' : 'border-slate-600 hover:border-primary-500'
                }`}>
                  <Music className="h-12 w-12 text-slate-400 mx-auto mb-4" />
                  {selectedFile?.type === 'audio' ? (
                    <>
                      <p className="text-primary-400 mb-2">✓ {selectedFile.file.name}</p>
                      <p className="text-slate-500 text-sm">Click to change file</p>
                    </>
                  ) : (
                    <>
                      <p className="text-slate-300 mb-2">Drop an audio file here or click to upload</p>
                      <p className="text-slate-500 text-sm">Supports: MP3, WAV, OGG, M4A (max 25MB)</p>
                    </>
                  )}
                </div>
                <input
                  ref={audioInputRef}
                  type="file"
                  accept="audio/*"
                  onChange={(e) => handleFileUpload(e, 'audio')}
                  className="hidden"
                />
              </label>
              <div className="bg-slate-700/50 p-4 rounded-lg">
                <h4 className="text-sm font-medium text-white mb-2">Audio Analysis includes:</h4>
                <ul className="text-xs text-slate-400 space-y-1">
                  <li>✓ Synthetic speech detection</li>
                  <li>✓ Voice cloning detection</li>
                  <li>✓ Audio splicing detection</li>
                  <li>✓ Background noise analysis</li>
                </ul>
              </div>
              <button
                onClick={handleMediaAnalysis}
                disabled={isAnalyzing || !selectedFile || selectedFile.type !== 'audio'}
                className="btn-primary w-full py-3 flex items-center justify-center gap-2"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    Analyzing Audio...
                  </>
                ) : (
                  <>
                    <Search className="h-5 w-5" />
                    Analyze Audio
                  </>
                )}
              </button>
            </div>
          ) : null}
        </div>

        {/* Results Section */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Analysis Results</h2>

          {!result && !isAnalyzing && (
            <div className="h-64 flex items-center justify-center text-slate-400">
              <div className="text-center">
                <Search className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>Submit content to see analysis results</p>
              </div>
            </div>
          )}

          {isAnalyzing && (
            <div className="h-64 flex items-center justify-center">
              <div className="text-center">
                <Loader2 className="h-12 w-12 mx-auto mb-4 text-primary-500 animate-spin" />
                <p className="text-slate-400">Analyzing content...</p>
                <p className="text-slate-500 text-sm mt-2">Running multi-modal AI detection</p>
              </div>
            </div>
          )}

          {result && (
            <div className="space-y-6">
              {/* Verdict */}
              <div className={`p-6 rounded-lg text-center ${
                result.verdict.includes('FAKE') || result.verdict.includes('SUSPICIOUS')
                  ? 'bg-danger-600/20 border border-danger-600/50' 
                  : 'bg-success-600/20 border border-success-600/50'
              }`}>
                {result.verdict.includes('FAKE') || result.verdict.includes('SUSPICIOUS') ? (
                  <AlertTriangle className="h-12 w-12 text-danger-500 mx-auto mb-2" />
                ) : (
                  <CheckCircle className="h-12 w-12 text-success-500 mx-auto mb-2" />
                )}
                <div className={`text-2xl font-bold ${
                  result.verdict.includes('FAKE') || result.verdict.includes('SUSPICIOUS') ? 'text-danger-500' : 'text-success-500'
                }`}>
                  {result.verdict}
                </div>
                <div className="text-slate-400 mt-1">
                  {Math.round(result.confidence * 100)}% confidence
                </div>
                {result.risk_level && (
                  <span className={`inline-block mt-2 px-3 py-1 rounded-full text-xs font-medium ${
                    result.risk_level === 'critical' || result.risk_level === 'high'
                      ? 'bg-danger-600/30 text-danger-400'
                      : result.risk_level === 'medium'
                        ? 'bg-warning-600/30 text-warning-400'
                        : 'bg-success-600/30 text-success-400'
                  }`}>
                    Risk Level: {result.risk_level.toUpperCase()}
                  </span>
                )}
              </div>

              {/* Score Bars */}
              <div className="space-y-3">
                {result.fake_score !== undefined && (
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-slate-400">Fake/Threat Score</span>
                      <span className="text-danger-400">{Math.round(result.fake_score)}%</span>
                    </div>
                    <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full bg-danger-500"
                        style={{ width: `${result.fake_score}%` }}
                      />
                    </div>
                  </div>
                )}
                {result.credibility_score !== undefined && (
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-slate-400">Credibility Score</span>
                      <span className="text-success-400">{Math.round(result.credibility_score)}%</span>
                    </div>
                    <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full bg-success-500"
                        style={{ width: `${result.credibility_score}%` }}
                      />
                    </div>
                  </div>
                )}
              </div>

              {/* Indicators */}
              {result.indicators && result.indicators.length > 0 && (
                <div>
                  <h3 className="text-sm font-medium text-slate-400 mb-2">Detection Indicators</h3>
                  <div className="bg-slate-700/50 p-4 rounded-lg space-y-2">
                    {result.indicators.map((indicator, idx) => (
                      <div key={idx} className="flex items-start gap-2 text-sm">
                        <span className={indicator.startsWith('✓') ? 'text-success-400' : 'text-warning-400'}>
                          {indicator.startsWith('✓') ? '✓' : '⚠️'}
                        </span>
                        <span className="text-slate-300">{indicator.replace(/^[✓⚠️]\s*/, '')}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Recommendations */}
              {result.recommendations && result.recommendations.length > 0 && (
                <div>
                  <h3 className="text-sm font-medium text-slate-400 mb-2">Recommendations</h3>
                  <div className="bg-primary-600/10 border border-primary-600/30 p-4 rounded-lg space-y-2">
                    {result.recommendations.map((rec, idx) => (
                      <p key={idx} className="text-sm text-slate-300">{rec}</p>
                    ))}
                  </div>
                </div>
              )}

              {/* Meta */}
              <div className="flex justify-between text-sm text-slate-400 pt-4 border-t border-slate-700">
                <span>Processing time: {result.processing_time}</span>
                <span>Powered by FREE APIs</span>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default AnalyzePage
