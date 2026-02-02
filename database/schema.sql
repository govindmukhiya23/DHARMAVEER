-- SentinelGuard Database Schema for Supabase
-- Updated with Supabase Auth Integration & Real-time Support
-- Run this in Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- USERS TABLE (linked to Supabase Auth)
-- ============================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'user' CHECK (role IN ('user', 'officer', 'admin')),
    avatar_url VARCHAR(500),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index for faster email lookups
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

-- ============================================
-- POSTS TABLE (Ingested content)
-- ============================================
CREATE TABLE posts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(500),
    content TEXT NOT NULL,
    source_url VARCHAR(2000),
    image_url VARCHAR(2000),
    source_platform VARCHAR(100),
    original_author VARCHAR(255),
    original_post_date TIMESTAMP WITH TIME ZONE,
    ingestion_method VARCHAR(50) CHECK (ingestion_method IN ('auto', 'manual', 'api')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by UUID REFERENCES users(id)
);

-- Index for faster queries
CREATE INDEX idx_posts_created_at ON posts(created_at DESC);
CREATE INDEX idx_posts_source_platform ON posts(source_platform);

-- ============================================
-- ANALYSIS RESULTS TABLE
-- ============================================
CREATE TABLE analysis_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
    
    -- Overall verdict
    final_verdict VARCHAR(20) CHECK (final_verdict IN ('FAKE', 'REAL', 'PENDING')),
    final_score DECIMAL(5,4) NOT NULL CHECK (final_score >= 0 AND final_score <= 1),
    confidence DECIMAL(5,4) CHECK (confidence >= 0 AND confidence <= 1),
    severity VARCHAR(20) CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    
    -- Fusion engine results
    fusion_explanation TEXT,
    modalities_used TEXT[], -- Array of modalities used
    
    -- Individual modality scores
    text_score DECIMAL(5,4),
    text_explanation TEXT,
    image_score DECIMAL(5,4),
    image_explanation TEXT,
    audio_score DECIMAL(5,4),
    audio_explanation TEXT,
    video_score DECIMAL(5,4),
    video_explanation TEXT,
    
    -- Metadata
    processing_time_ms INTEGER,
    model_version VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index for faster lookups
CREATE INDEX idx_analysis_post_id ON analysis_results(post_id);
CREATE INDEX idx_analysis_verdict ON analysis_results(final_verdict);
CREATE INDEX idx_analysis_severity ON analysis_results(severity);

-- ============================================
-- VERIFIED POSTS TABLE (Final verified content)
-- ============================================
CREATE TABLE verified_posts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
    analysis_id UUID REFERENCES analysis_results(id) ON DELETE CASCADE,
    
    verification_status VARCHAR(20) CHECK (verification_status IN ('fake', 'real', 'pending')),
    confidence_score DECIMAL(5,4),
    severity VARCHAR(20),
    explanation TEXT,
    
    -- Denormalized for faster public queries
    title VARCHAR(500),
    content_preview VARCHAR(500),
    source_url VARCHAR(2000),
    modalities_used TEXT[],
    
    is_public BOOLEAN DEFAULT true,
    analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    reviewed_by UUID REFERENCES users(id),
    reviewed_at TIMESTAMP WITH TIME ZONE
);

-- Index for public feed queries
CREATE INDEX idx_verified_status ON verified_posts(verification_status);
CREATE INDEX idx_verified_analyzed_at ON verified_posts(analyzed_at DESC);
CREATE INDEX idx_verified_public ON verified_posts(is_public) WHERE is_public = true;

-- ============================================
-- ALERTS TABLE
-- ============================================
CREATE TABLE alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(500) NOT NULL,
    description TEXT,
    
    severity VARCHAR(20) CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    status VARCHAR(20) DEFAULT 'new' CHECK (status IN ('new', 'acknowledged', 'investigating', 'resolved', 'dismissed')),
    
    post_id UUID REFERENCES posts(id),
    analysis_id UUID REFERENCES analysis_results(id),
    campaign_id UUID, -- Foreign key added after campaigns table
    
    confidence_score DECIMAL(5,4),
    source_url VARCHAR(2000),
    
    assigned_to UUID REFERENCES users(id),
    notes TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    acknowledged_at TIMESTAMP WITH TIME ZONE,
    resolved_at TIMESTAMP WITH TIME ZONE
);

-- Indexes for alert queries
CREATE INDEX idx_alerts_status ON alerts(status);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_created_at ON alerts(created_at DESC);
CREATE INDEX idx_alerts_assigned_to ON alerts(assigned_to);

-- ============================================
-- CAMPAIGNS TABLE
-- ============================================
CREATE TABLE campaigns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'investigating', 'contained', 'resolved')),
    severity VARCHAR(20) CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    
    -- Origin tracking
    origin_detected BOOLEAN DEFAULT false,
    origin_platform VARCHAR(100),
    origin_url VARCHAR(2000),
    origin_timestamp TIMESTAMP WITH TIME ZONE,
    
    -- Stats
    total_posts INTEGER DEFAULT 0,
    estimated_reach INTEGER DEFAULT 0,
    
    first_detected TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_activity TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Add foreign key to alerts
ALTER TABLE alerts ADD CONSTRAINT fk_alerts_campaign 
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id);

-- Indexes
CREATE INDEX idx_campaigns_status ON campaigns(status);
CREATE INDEX idx_campaigns_first_detected ON campaigns(first_detected DESC);

-- ============================================
-- CAMPAIGN POSTS (Junction table)
-- ============================================
CREATE TABLE campaign_posts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    campaign_id UUID REFERENCES campaigns(id) ON DELETE CASCADE,
    post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
    
    platform VARCHAR(100),
    detected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    confidence DECIMAL(5,4),
    
    UNIQUE(campaign_id, post_id)
);

CREATE INDEX idx_campaign_posts_campaign ON campaign_posts(campaign_id);

-- ============================================
-- PROPAGATION NODES (For graph visualization)
-- ============================================
CREATE TABLE propagation_nodes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    campaign_id UUID REFERENCES campaigns(id) ON DELETE CASCADE,
    
    platform VARCHAR(100) NOT NULL,
    url VARCHAR(2000),
    timestamp TIMESTAMP WITH TIME ZONE,
    reach INTEGER DEFAULT 0,
    is_origin BOOLEAN DEFAULT false,
    
    parent_node_id UUID REFERENCES propagation_nodes(id),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_propagation_campaign ON propagation_nodes(campaign_id);
CREATE INDEX idx_propagation_origin ON propagation_nodes(is_origin) WHERE is_origin = true;

-- ============================================
-- AUDIT LOG (For tracking actions)
-- ============================================
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50),
    entity_id UUID,
    details JSONB,
    ip_address INET,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_audit_user ON audit_log(user_id);
CREATE INDEX idx_audit_created_at ON audit_log(created_at DESC);

-- ============================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- ============================================

-- Enable RLS on tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE analysis_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE verified_posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE campaigns ENABLE ROW LEVEL SECURITY;

-- Public can view verified posts
CREATE POLICY "Public can view verified posts"
    ON verified_posts FOR SELECT
    USING (is_public = true);

-- Officers can view all
CREATE POLICY "Officers can view all verified posts"
    ON verified_posts FOR SELECT
    USING (auth.jwt() ->> 'role' IN ('officer', 'admin'));

-- Officers can view alerts
CREATE POLICY "Officers can view alerts"
    ON alerts FOR SELECT
    USING (auth.jwt() ->> 'role' IN ('officer', 'admin'));

-- Officers can update alerts
CREATE POLICY "Officers can update alerts"
    ON alerts FOR UPDATE
    USING (auth.jwt() ->> 'role' IN ('officer', 'admin'));

-- ============================================
-- FUNCTIONS & TRIGGERS
-- ============================================

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to relevant tables
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_alerts_updated_at
    BEFORE UPDATE ON alerts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_campaigns_updated_at
    BEFORE UPDATE ON campaigns
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- Function to update campaign stats
CREATE OR REPLACE FUNCTION update_campaign_stats()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE campaigns
    SET 
        total_posts = (SELECT COUNT(*) FROM campaign_posts WHERE campaign_id = NEW.campaign_id),
        last_activity = NOW()
    WHERE id = NEW.campaign_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_campaign_stats_trigger
    AFTER INSERT ON campaign_posts
    FOR EACH ROW EXECUTE FUNCTION update_campaign_stats();

-- ============================================
-- ENABLE REALTIME FOR SPECIFIC TABLES
-- ============================================

-- Enable realtime for alerts (for officer notifications)
ALTER PUBLICATION supabase_realtime ADD TABLE alerts;

-- Enable realtime for verified_posts (for public feed updates)
ALTER PUBLICATION supabase_realtime ADD TABLE verified_posts;

-- Enable realtime for campaigns
ALTER PUBLICATION supabase_realtime ADD TABLE campaigns;

-- ============================================
-- AUTO-CREATE USER PROFILE ON SIGNUP
-- ============================================
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.users (id, email, name, role)
    VALUES (
        NEW.id,
        NEW.email,
        COALESCE(NEW.raw_user_meta_data->>'name', split_part(NEW.email, '@', 1)),
        COALESCE(NEW.raw_user_meta_data->>'role', 'user')
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger to auto-create profile on signup
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();
