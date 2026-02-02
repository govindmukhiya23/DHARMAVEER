import { createClient } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY

// Check if Supabase is configured
const DEMO_MODE = !supabaseUrl || !supabaseAnonKey || supabaseUrl === 'https://your-project-id.supabase.co'

if (DEMO_MODE) {
  console.warn('🔧 Running in DEMO MODE - Supabase not configured')
}

// Create supabase client only if configured
export const supabase = DEMO_MODE ? null : createClient(supabaseUrl, supabaseAnonKey, {
  auth: {
    autoRefreshToken: true,
    persistSession: true,
    detectSessionInUrl: true
  },
  realtime: {
    params: {
      eventsPerSecond: 10
    }
  }
})

// ============================================
// DEMO DATA
// ============================================
const DEMO_USER = {
  id: 'demo_user_123',
  email: 'demo@sentinelguard.ai',
  user_metadata: { name: 'Demo Officer', role: 'officer' }
}

const DEMO_SESSION = {
  access_token: 'demo_access_token_123',
  refresh_token: 'demo_refresh_token_123',
  user: DEMO_USER
}

const DEMO_POSTS = [
  { id: '1', title: 'Climate Data Manipulation Detected', verification_status: 'fake', confidence_score: 0.94, content_preview: 'Altered satellite imagery falsely claims record temperatures...', source_url: 'https://example.com/fake1', analyzed_at: '2026-02-02T10:00:00Z', modalities_used: ['text', 'image'], severity: 'high' },
  { id: '2', title: 'Official Election Results Confirmed', verification_status: 'real', confidence_score: 0.98, content_preview: 'Official statement from election commission verified...', source_url: 'https://example.com/real1', analyzed_at: '2026-02-02T09:30:00Z', modalities_used: ['text'], severity: 'low' },
  { id: '3', title: 'Viral Health Misinformation', verification_status: 'fake', confidence_score: 0.87, content_preview: 'Unverified medical claims about new treatment spreading...', source_url: 'https://example.com/fake2', analyzed_at: '2026-02-02T09:00:00Z', modalities_used: ['text', 'image'], severity: 'critical' },
  { id: '4', title: 'Scientific Study Verified', verification_status: 'real', confidence_score: 0.92, content_preview: 'Peer-reviewed research confirmed by multiple sources...', source_url: 'https://example.com/real2', analyzed_at: '2026-02-02T08:30:00Z', modalities_used: ['text'], severity: 'low' },
]

const DEMO_ALERTS = [
  { id: '1', title: 'Critical: Viral Disinformation Campaign', description: 'High-confidence fake content spreading rapidly across multiple platforms', severity: 'critical', status: 'new', confidence_score: 0.97, created_at: '2026-02-02T11:00:00Z' },
  { id: '2', title: 'Manipulated Image Detected', description: 'Deepfake image with political implications identified', severity: 'high', status: 'acknowledged', confidence_score: 0.89, created_at: '2026-02-02T10:30:00Z' },
  { id: '3', title: 'Suspicious Coordinated Activity', description: 'Multiple accounts posting identical content detected', severity: 'medium', status: 'investigating', confidence_score: 0.72, created_at: '2026-02-02T09:00:00Z' },
]

const DEMO_CAMPAIGNS = [
  { id: '1', name: 'Operation Infodemic', status: 'active', severity: 'critical', total_posts: 1247, estimated_reach: 2500000, first_detected: '2026-01-28T00:00:00Z', description: 'Coordinated health misinformation campaign' },
  { id: '2', name: 'Climate Denial Wave', status: 'investigating', severity: 'high', total_posts: 523, estimated_reach: 890000, first_detected: '2026-01-30T00:00:00Z', description: 'Organized effort to spread climate misinformation' },
]

// ============================================
// AUTH FUNCTIONS
// ============================================

export const authService = {
  // Sign up new user
  async signUp(email, password, metadata = {}) {
    if (DEMO_MODE) {
      return { user: { ...DEMO_USER, email }, session: DEMO_SESSION }
    }
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: { data: metadata }
    })
    if (error) throw error
    return data
  },
  
  // Sign in with email/password
  async signIn(email, password) {
    if (DEMO_MODE) {
      return { user: { ...DEMO_USER, email }, session: DEMO_SESSION }
    }
    const { data, error } = await supabase.auth.signInWithPassword({
      email,
      password
    })
    if (error) throw error
    return data
  },
  
  // Sign out
  async signOut() {
    if (DEMO_MODE) return
    const { error } = await supabase.auth.signOut()
    if (error) throw error
  },
  
  // Get current session
  async getSession() {
    if (DEMO_MODE) return null
    const { data: { session }, error } = await supabase.auth.getSession()
    if (error) throw error
    return session
  },
  
  // Get current user
  async getUser() {
    if (DEMO_MODE) return null
    const { data: { user }, error } = await supabase.auth.getUser()
    if (error) throw error
    return user
  },
  
  // Get user profile from database
  async getUserProfile(userId) {
    if (DEMO_MODE) {
      return { id: userId, name: 'Demo Officer', role: 'officer', email: 'demo@sentinelguard.ai' }
    }
    const { data, error } = await supabase
      .from('users')
      .select('*')
      .eq('id', userId)
      .single()
    if (error) throw error
    return data
  },
  
  // Listen to auth state changes
  onAuthStateChange(callback) {
    if (DEMO_MODE) {
      return { data: { subscription: { unsubscribe: () => {} } } }
    }
    return supabase.auth.onAuthStateChange(callback)
  }
}

// ============================================
// DATABASE FUNCTIONS
// ============================================

export const dbService = {
  // ---- Posts ----
  async getVerifiedPosts(status = null, limit = 20) {
    if (DEMO_MODE) {
      let posts = DEMO_POSTS
      if (status) {
        posts = posts.filter(p => p.verification_status === status)
      }
      return posts.slice(0, limit)
    }
    let query = supabase
      .from('verified_posts')
      .select('*')
      .eq('is_public', true)
      .order('analyzed_at', { ascending: false })
      .limit(limit)
    if (status) {
      query = query.eq('verification_status', status)
    }
    const { data, error } = await query
    if (error) throw error
    return data
  },
  
  async getPostById(postId) {
    if (DEMO_MODE) {
      return DEMO_POSTS.find(p => p.id === postId) || DEMO_POSTS[0]
    }
    const { data, error } = await supabase
      .from('verified_posts')
      .select('*')
      .eq('id', postId)
      .single()
    if (error) throw error
    return data
  },
  
  // ---- Alerts ----
  async getAlerts(filters = {}) {
    if (DEMO_MODE) {
      let alerts = DEMO_ALERTS
      if (filters.status) alerts = alerts.filter(a => a.status === filters.status)
      if (filters.severity) alerts = alerts.filter(a => a.severity === filters.severity)
      return alerts
    }
    let query = supabase
      .from('alerts')
      .select('*')
      .order('created_at', { ascending: false })
    if (filters.status) query = query.eq('status', filters.status)
    if (filters.severity) query = query.eq('severity', filters.severity)
    const { data, error } = await query
    if (error) throw error
    return data
  },
  
  async updateAlert(alertId, updates) {
    if (DEMO_MODE) {
      return { ...DEMO_ALERTS.find(a => a.id === alertId), ...updates }
    }
    const { data, error } = await supabase
      .from('alerts')
      .update({ ...updates, updated_at: new Date().toISOString() })
      .eq('id', alertId)
      .select()
      .single()
    if (error) throw error
    return data
  },
  
  async acknowledgeAlert(alertId, userId) {
    return this.updateAlert(alertId, {
      status: 'acknowledged',
      assigned_to: userId,
      acknowledged_at: new Date().toISOString()
    })
  },
  
  // ---- Campaigns ----
  async getCampaigns(status = null) {
    if (DEMO_MODE) {
      let campaigns = DEMO_CAMPAIGNS
      if (status) campaigns = campaigns.filter(c => c.status === status)
      return campaigns
    }
    let query = supabase
      .from('campaigns')
      .select('*')
      .order('first_detected', { ascending: false })
    if (status) query = query.eq('status', status)
    const { data, error } = await query
    if (error) throw error
    return data
  },
  
  async getCampaignById(campaignId) {
    if (DEMO_MODE) {
      const campaign = DEMO_CAMPAIGNS.find(c => c.id === campaignId) || DEMO_CAMPAIGNS[0]
      return {
        ...campaign,
        propagation_graph: [
          { id: '1', platform: 'Twitter', reach: 500000, is_origin: true, timestamp: '2026-01-28T08:00:00Z' },
          { id: '2', platform: 'Facebook', reach: 1200000, is_origin: false, timestamp: '2026-01-28T12:00:00Z' },
          { id: '3', platform: 'WhatsApp', reach: 800000, is_origin: false, timestamp: '2026-01-29T06:00:00Z' },
        ],
        related_posts: DEMO_POSTS.slice(0, 2)
      }
    }
    const { data: campaign, error } = await supabase
      .from('campaigns')
      .select('*')
      .eq('id', campaignId)
      .single()
    if (error) throw error
    const { data: nodes } = await supabase
      .from('propagation_nodes')
      .select('*')
      .eq('campaign_id', campaignId)
      .order('timestamp', { ascending: true })
    const { data: posts } = await supabase
      .from('campaign_posts')
      .select('*, post:posts(*)')
      .eq('campaign_id', campaignId)
    return {
      ...campaign,
      propagation_graph: nodes || [],
      related_posts: posts || []
    }
  }
}

// ============================================
// REAL-TIME SUBSCRIPTIONS
// ============================================

export const realtimeService = {
  subscribeToAlerts(callback) {
    if (DEMO_MODE) {
      console.log('Demo mode: Real-time alerts simulated')
      return { unsubscribe: () => {} }
    }
    return supabase
      .channel('alerts-channel')
      .on('postgres_changes', { event: '*', schema: 'public', table: 'alerts' }, callback)
      .subscribe()
  },
  
  subscribeToVerifiedPosts(callback) {
    if (DEMO_MODE) {
      return { unsubscribe: () => {} }
    }
    return supabase
      .channel('verified-posts-channel')
      .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'verified_posts' }, callback)
      .subscribe()
  },
  
  subscribeToCampaigns(callback) {
    if (DEMO_MODE) {
      return { unsubscribe: () => {} }
    }
    return supabase
      .channel('campaigns-channel')
      .on('postgres_changes', { event: '*', schema: 'public', table: 'campaigns' }, callback)
      .subscribe()
  },
  
  unsubscribe(channel) {
    if (DEMO_MODE || !channel) return
    supabase.removeChannel(channel)
  }
}

export default supabase
