-- SentinelGuard Seed Data for Development/Demo
-- Run after schema.sql

-- ============================================
-- SEED USERS
-- ============================================
INSERT INTO users (id, email, password_hash, name, role) VALUES
    ('11111111-1111-1111-1111-111111111111', 'admin@sentinelguard.ai', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VGURHddMjKm6C6', 'Admin User', 'admin'),
    ('22222222-2222-2222-2222-222222222222', 'officer@sentinelguard.ai', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VGURHddMjKm6C6', 'Officer One', 'officer'),
    ('33333333-3333-3333-3333-333333333333', 'analyst@sentinelguard.ai', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VGURHddMjKm6C6', 'Analyst User', 'officer'),
    ('44444444-4444-4444-4444-444444444444', 'user@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VGURHddMjKm6C6', 'Normal User', 'user');

-- Note: Password for all users is 'password123'

-- ============================================
-- SEED POSTS
-- ============================================
INSERT INTO posts (id, title, content, source_url, source_platform, ingestion_method, created_by) VALUES
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 
     'Breaking: Major Climate Report Released', 
     'Scientists confirm accelerating climate change impacts with detailed analysis and projections for the coming decades. The report, compiled by leading researchers from 50 countries, presents comprehensive data on temperature rises, sea level changes, and extreme weather events.',
     'https://example.com/climate-report',
     'News Website',
     'auto',
     '22222222-2222-2222-2222-222222222222'),
    
    ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
     'Viral Image Claims to Show Fake Event',
     'This image has been circulating on social media with claims about a recent event. However, our analysis shows significant signs of digital manipulation.',
     'https://social.example.com/viral-post',
     'Twitter',
     'manual',
     '22222222-2222-2222-2222-222222222222'),
    
    ('cccccccc-cccc-cccc-cccc-cccccccccccc',
     'Health Misinformation Spreading',
     'A viral post claims that a common household item can cure serious diseases. Medical experts warn this is dangerous misinformation that could lead people to avoid proven treatments.',
     'https://social.example.com/health-post',
     'Facebook',
     'auto',
     '22222222-2222-2222-2222-222222222222'),
    
    ('dddddddd-dddd-dddd-dddd-dddddddddddd',
     'Tech Company Announces New Product Line',
     'Official press release from major technology company detailing their new product lineup for 2026. The announcement was made during their annual developer conference.',
     'https://news.example.com/tech-announcement',
     'News Website',
     'auto',
     '33333333-3333-3333-3333-333333333333');

-- ============================================
-- SEED ANALYSIS RESULTS
-- ============================================
INSERT INTO analysis_results (id, post_id, final_verdict, final_score, confidence, severity, fusion_explanation, modalities_used, text_score, text_explanation, processing_time_ms, model_version) VALUES
    ('a1111111-1111-1111-1111-111111111111',
     'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
     'REAL', 0.06, 0.94, 'low',
     'Content verified against multiple authoritative sources including IPCC reports.',
     ARRAY['text'],
     0.06, 'Text analysis found no disinformation indicators. Content aligns with verified scientific reports.',
     1250, 'v1.0'),
    
    ('b1111111-1111-1111-1111-111111111111',
     'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
     'FAKE', 0.89, 0.89, 'high',
     'Image metadata inconsistent. Reverse image search shows original unaltered version from 2019.',
     ARRAY['text', 'image'],
     0.35, 'Text contains sensational language but limited verifiable claims.',
     0.89, 'Image shows signs of digital manipulation including inconsistent lighting and EXIF data anomalies.',
     2340, 'v1.0'),
    
    ('c1111111-1111-1111-1111-111111111111',
     'cccccccc-cccc-cccc-cccc-cccccccccccc',
     'FAKE', 0.97, 0.97, 'critical',
     'Claims contradict peer-reviewed medical research and WHO guidelines.',
     ARRAY['text'],
     0.97, 'Multiple disinformation indicators detected. Claims have been debunked by medical authorities.',
     890, 'v1.0'),
    
    ('d1111111-1111-1111-1111-111111111111',
     'dddddddd-dddd-dddd-dddd-dddddddddddd',
     'REAL', 0.09, 0.91, 'low',
     'Press release verified through official company channels and multiple news sources.',
     ARRAY['text'],
     0.09, 'Content verified against official sources. No disinformation indicators found.',
     780, 'v1.0');

-- ============================================
-- SEED VERIFIED POSTS
-- ============================================
INSERT INTO verified_posts (id, post_id, analysis_id, verification_status, confidence_score, severity, explanation, title, content_preview, source_url, modalities_used, reviewed_by) VALUES
    ('v1111111-1111-1111-1111-111111111111',
     'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
     'a1111111-1111-1111-1111-111111111111',
     'real', 0.94, 'low',
     'Content verified against multiple authoritative sources including IPCC reports.',
     'Breaking: Major Climate Report Released',
     'Scientists confirm accelerating climate change impacts...',
     'https://example.com/climate-report',
     ARRAY['text'],
     '22222222-2222-2222-2222-222222222222'),
    
    ('v2222222-2222-2222-2222-222222222222',
     'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
     'b1111111-1111-1111-1111-111111111111',
     'fake', 0.89, 'high',
     'Image metadata inconsistent. Reverse image search shows original unaltered version from 2019.',
     'Viral Image Claims to Show Fake Event',
     'This image has been digitally manipulated...',
     'https://social.example.com/viral-post',
     ARRAY['text', 'image'],
     '22222222-2222-2222-2222-222222222222'),
    
    ('v3333333-3333-3333-3333-333333333333',
     'cccccccc-cccc-cccc-cccc-cccccccccccc',
     'c1111111-1111-1111-1111-111111111111',
     'fake', 0.97, 'critical',
     'Claims contradict peer-reviewed medical research and WHO guidelines.',
     'Health Misinformation Spreading',
     'False claims about medical treatments...',
     'https://social.example.com/health-post',
     ARRAY['text'],
     '33333333-3333-3333-3333-333333333333'),
    
    ('v4444444-4444-4444-4444-444444444444',
     'dddddddd-dddd-dddd-dddd-dddddddddddd',
     'd1111111-1111-1111-1111-111111111111',
     'real', 0.91, 'low',
     'Press release verified through official company channels.',
     'Tech Company Announces New Product Line',
     'Official press release confirmed...',
     'https://news.example.com/tech-announcement',
     ARRAY['text'],
     '22222222-2222-2222-2222-222222222222');

-- ============================================
-- SEED CAMPAIGNS
-- ============================================
INSERT INTO campaigns (id, name, description, status, severity, origin_detected, origin_platform, origin_url, total_posts, estimated_reach, created_by) VALUES
    ('camp1111-1111-1111-1111-111111111111',
     'Health Misinformation Wave',
     'Coordinated campaign spreading false medical claims across multiple platforms',
     'active', 'critical',
     true, 'Twitter', 'https://twitter.com/example/status/123',
     47, 250000,
     '22222222-2222-2222-2222-222222222222'),
    
    ('camp2222-2222-2222-2222-222222222222',
     'Political Image Manipulation',
     'Deepfake images being used to spread political misinformation',
     'investigating', 'high',
     false, NULL, NULL,
     12, 75000,
     '33333333-3333-3333-3333-333333333333');

-- ============================================
-- SEED ALERTS
-- ============================================
INSERT INTO alerts (id, title, description, severity, status, post_id, analysis_id, campaign_id, confidence_score, source_url) VALUES
    ('alert111-1111-1111-1111-111111111111',
     'Critical: Viral Disinformation Campaign Detected',
     'High-confidence fake content spreading rapidly across multiple platforms',
     'critical', 'new',
     'cccccccc-cccc-cccc-cccc-cccccccccccc',
     'c1111111-1111-1111-1111-111111111111',
     'camp1111-1111-1111-1111-111111111111',
     0.97,
     'https://social.example.com/viral-post'),
    
    ('alert222-2222-2222-2222-222222222222',
     'High: Manipulated Image Identified',
     'Deepfake image detected with political implications',
     'high', 'acknowledged',
     'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
     'b1111111-1111-1111-1111-111111111111',
     NULL,
     0.89,
     'https://example.com/image-post'),
    
    ('alert333-3333-3333-3333-333333333333',
     'Medium: Suspicious Content Pattern',
     'Multiple related posts detected with coordinated timing',
     'medium', 'investigating',
     NULL, NULL,
     'camp2222-2222-2222-2222-222222222222',
     0.72,
     NULL);

-- Update assigned_to for some alerts
UPDATE alerts SET assigned_to = '22222222-2222-2222-2222-222222222222', acknowledged_at = NOW() 
WHERE id = 'alert222-2222-2222-2222-222222222222';

UPDATE alerts SET assigned_to = '33333333-3333-3333-3333-333333333333'
WHERE id = 'alert333-3333-3333-3333-333333333333';

-- ============================================
-- SEED PROPAGATION NODES
-- ============================================
INSERT INTO propagation_nodes (id, campaign_id, platform, url, timestamp, reach, is_origin) VALUES
    ('node1111-1111-1111-1111-111111111111',
     'camp1111-1111-1111-1111-111111111111',
     'Twitter',
     'https://twitter.com/origin/123',
     '2026-02-01 10:30:00+00',
     5000, true),
    
    ('node2222-2222-2222-2222-222222222222',
     'camp1111-1111-1111-1111-111111111111',
     'Facebook',
     'https://facebook.com/share/456',
     '2026-02-01 12:45:00+00',
     25000, false),
    
    ('node3333-3333-3333-3333-333333333333',
     'camp1111-1111-1111-1111-111111111111',
     'Reddit',
     'https://reddit.com/r/example/789',
     '2026-02-01 14:20:00+00',
     100000, false),
    
    ('node4444-4444-4444-4444-444444444444',
     'camp1111-1111-1111-1111-111111111111',
     'Instagram',
     'https://instagram.com/p/abc123',
     '2026-02-01 16:00:00+00',
     50000, false);

-- Set parent relationships
UPDATE propagation_nodes SET parent_node_id = 'node1111-1111-1111-1111-111111111111' 
WHERE id = 'node2222-2222-2222-2222-222222222222';

UPDATE propagation_nodes SET parent_node_id = 'node2222-2222-2222-2222-222222222222' 
WHERE id = 'node3333-3333-3333-3333-333333333333';

UPDATE propagation_nodes SET parent_node_id = 'node2222-2222-2222-2222-222222222222' 
WHERE id = 'node4444-4444-4444-4444-444444444444';
