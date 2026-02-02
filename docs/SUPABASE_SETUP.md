# Supabase Setup Guide for SentinelGuard

This guide walks you through setting up Supabase for authentication, database, and real-time features.

## 1. Create a Supabase Project

1. Go to [supabase.com](https://supabase.com) and create a free account
2. Click **"New Project"**
3. Enter project details:
   - **Name**: SentinelGuard
   - **Database Password**: Generate a strong password (save this!)
   - **Region**: Choose closest to your users
4. Click **"Create new project"** and wait for setup (~2 minutes)

## 2. Get Your API Keys

After project creation:

1. Go to **Settings** (gear icon) → **API**
2. Copy these values:
   - **Project URL** → `SUPABASE_URL` / `VITE_SUPABASE_URL`
   - **anon public** key → `SUPABASE_KEY` / `VITE_SUPABASE_ANON_KEY`
   - **service_role** key → `SUPABASE_SERVICE_KEY` (backend only!)

⚠️ **Never expose the service_role key in frontend code!**

## 3. Run Database Schema

1. Go to **SQL Editor** in your Supabase dashboard
2. Click **"New query"**
3. Copy the entire contents of `database/schema.sql`
4. Click **"Run"** to execute

This creates:
- ✅ Users table (linked to Auth)
- ✅ Posts, Analysis, Verified Posts tables
- ✅ Alerts table (with real-time enabled)
- ✅ Campaigns & Propagation tables
- ✅ Row Level Security policies
- ✅ Auto-triggers for updated_at
- ✅ Auto-create user profile on signup

## 4. Enable Real-time

Real-time is enabled in the schema, but verify:

1. Go to **Database** → **Replication**
2. Ensure these tables have realtime enabled:
   - `alerts` ✅
   - `verified_posts` ✅
   - `campaigns` ✅

To manually enable for a table:
```sql
ALTER PUBLICATION supabase_realtime ADD TABLE table_name;
```

## 5. Configure Authentication

### Email/Password Auth (Default)
Already enabled by default.

### Optional: Disable Email Confirmation (for development)
1. Go to **Authentication** → **Providers**
2. Click **Email**
3. Toggle off **"Confirm email"**

### Optional: Add OAuth Providers
1. Go to **Authentication** → **Providers**
2. Enable Google, GitHub, etc.
3. Add client ID and secret from respective providers

## 6. Set Up Environment Variables

### Backend (`backend/.env`)
```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6...
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6...
```

### Frontend (`frontend/.env`)
```env
VITE_SUPABASE_URL=https://your-project-id.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6...
```

## 7. Test the Setup

### Test Authentication
```javascript
// In browser console
const { data, error } = await supabase.auth.signUp({
  email: 'test@example.com',
  password: 'testpassword123'
})
console.log(data, error)
```

### Test Database
```javascript
// Check if user profile was created
const { data } = await supabase.from('users').select('*')
console.log(data)
```

### Test Real-time
```javascript
// Subscribe to alerts
supabase
  .channel('alerts')
  .on('postgres_changes', { event: '*', schema: 'public', table: 'alerts' }, 
    (payload) => console.log('Change:', payload)
  )
  .subscribe()

// In another tab, insert an alert to see real-time update
```

## 8. Create Test Users

Run in SQL Editor:

```sql
-- Create an officer account (after they sign up via the app)
UPDATE users SET role = 'officer' WHERE email = 'officer@example.com';

-- Create an admin account
UPDATE users SET role = 'admin' WHERE email = 'admin@example.com';
```

## 9. Seed Sample Data (Optional)

Run `database/seed.sql` in SQL Editor to add sample alerts, posts, and campaigns.

## Troubleshooting

### "Invalid API key"
- Double-check you're using the correct key (anon for frontend, service for backend)
- Ensure no extra spaces in the env variables

### "new row violates row-level security policy"
- Check RLS policies in **Database** → **Policies**
- Ensure user has correct role (user/officer/admin)

### Real-time not working
- Check **Database** → **Replication** → table is enabled
- Check browser console for WebSocket connection errors
- Ensure client is properly subscribed

### User profile not created on signup
- Check if `handle_new_user` function exists in **Database** → **Functions**
- Check if trigger `on_auth_user_created` exists in **Database** → **Triggers**

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      SUPABASE                               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌───────────┐    ┌───────────┐    ┌───────────────────┐   │
│  │   Auth    │    │  Database │    │    Real-time      │   │
│  │           │    │ PostgreSQL│    │    (WebSocket)    │   │
│  │ • Sign up │    │           │    │                   │   │
│  │ • Sign in │    │ • Users   │    │ • Alerts stream   │   │
│  │ • JWT     │    │ • Posts   │    │ • Live updates    │   │
│  │ • OAuth   │    │ • Alerts  │    │ • Subscriptions   │   │
│  └─────┬─────┘    └─────┬─────┘    └─────────┬─────────┘   │
│        │                │                    │             │
│        └────────────────┼────────────────────┘             │
│                         │                                   │
│                    ┌────┴────┐                             │
│                    │   RLS   │  Row Level Security         │
│                    │ Policies│  (user/officer/admin)       │
│                    └─────────┘                             │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                          │
                          │ HTTPS / WSS
                          ▼
         ┌─────────────────────────────────────┐
         │         SentinelGuard App           │
         │  ┌──────────┐      ┌──────────┐    │
         │  │ Frontend │      │ Backend  │    │
         │  │  React   │◄────►│ FastAPI  │    │
         │  └──────────┘      └──────────┘    │
         └─────────────────────────────────────┘
```

## Next Steps

1. ✅ Supabase project created
2. ✅ Schema deployed
3. ✅ Environment variables configured
4. ⬜ Run backend: `cd backend && pip install -r requirements.txt && python main.py`
5. ⬜ Run frontend: `cd frontend && npm install && npm run dev`
6. ⬜ Test sign up and login
7. ⬜ Verify real-time alerts
