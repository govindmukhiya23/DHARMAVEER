# SentinelGuard Database Setup

This directory contains the database schema and seed data for SentinelGuard.

## Database: Supabase (PostgreSQL)

### Setup Instructions

1. **Create a Supabase Project**
   - Go to [supabase.com](https://supabase.com)
   - Create a new project
   - Note your project URL and anon key

2. **Run Schema**
   - Open SQL Editor in Supabase Dashboard
   - Copy and paste contents of `schema.sql`
   - Run the query

3. **Run Seed Data (Optional)**
   - For development/demo purposes
   - Copy and paste contents of `seed.sql`
   - Run the query

4. **Configure Backend**
   - Update `backend/.env` with your Supabase credentials:
   ```
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your-anon-key
   ```

## Tables Overview

| Table | Description |
|-------|-------------|
| `users` | User accounts with roles (user, officer, admin) |
| `posts` | Ingested content for analysis |
| `analysis_results` | AI analysis outputs with scores |
| `verified_posts` | Final verified content (public feed) |
| `alerts` | Real-time alerts for officers |
| `campaigns` | Tracked disinformation campaigns |
| `campaign_posts` | Junction table for campaign posts |
| `propagation_nodes` | Graph nodes for campaign visualization |
| `audit_log` | Action tracking for compliance |

## Row Level Security

RLS policies are configured to:
- Allow public read access to verified posts
- Restrict alerts/campaigns to officers and admins
- Require authentication for write operations

## Demo Credentials

After running seed data:
- **Admin:** admin@sentinelguard.ai / password123
- **Officer:** officer@sentinelguard.ai / password123
- **User:** user@example.com / password123
