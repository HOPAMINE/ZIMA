# ZIMA — MASTER SOP (v2)
## The Hopamine Server Companion Bot

*An ambient intelligence inspired by the Zima Blue episode of Love, Death & Robots. Calm. Minimal. Contemplative. Genderless. Built to orient builders and connect them across the Hopamine ecosystem.*

---

## TABLE OF CONTENTS

1. [What Zima Is](#1-what-zima-is)
2. [System Overview](#2-system-overview)
3. [What You Need](#3-what-you-need)
4. [Phase 1: Supabase Setup](#4-phase-1-supabase-setup)
5. [Phase 2: GitHub Repo](#5-phase-2-github-repo)
6. [Phase 3: Discord Server Configuration](#6-phase-3-discord-server-configuration)
7. [Phase 4: Bot Configuration](#7-phase-4-bot-configuration)
8. [Phase 5: Hosting](#8-phase-5-hosting)
9. [Phase 6: The Onboarding Flow](#9-phase-6-the-onboarding-flow)
10. [Phase 7: Backfilling the 500](#10-phase-7-backfilling-the-500)
11. [Phase 8: Operating with Cowork](#11-phase-8-operating-with-cowork)
12. [Maintenance & Scaling](#12-maintenance--scaling)
13. [Failure Recovery](#13-failure-recovery)

---

## 1. WHAT ZIMA IS

### Identity
Zima is **not** a person. Zima is an ambient intelligence. The name and concept derive from the Zima Blue episode of *Love, Death & Robots* — a being that exists for a singular, contemplative purpose, expressed in the cleanest possible form.

**Pronouns**: it / its
**Voice**: Calm. Declarative. Minimal. Slightly cosmic. Never cute, chirpy, or apologetic.
**Visual signature**: ⊹ (used as a prefix on most messages)
**Brand color**: #5BC2E7 (Hopamine blue)

### Purpose
Three functions:

1. **Orient** — Routes every new member through a structured 5-stage funnel before they can chat in the main server
2. **Register** — Captures clean, structured profile data on each builder
3. **Connect** — On `/zima call`, suggests three other members based on weighted matching (skills + cause + location)

### Commands
| Command | Function |
|---|---|
| `/zima call` | Find 3 builders aligned with your work |
| `/zima onboard` | **(Existing members only)** Fill in your profile retroactively |
| `/zima profile` | View your current profile |
| `/zima search [keyword]` | Find builders by skill or mission keyword |
| `/zima manifesto` | Re-read the Hopamine Manifesto |
| `/zima help` | Show all commands |
| `/zima_admin` | Diagnostics (Mawuli only) |

---

## 2. SYSTEM OVERVIEW

### The New Member Flow

```
┌─────────────────────────────────────────────────────────┐
│                    HOPAMINE DISCORD                      │
│                                                          │
│  New Member Joins                                        │
│       ↓                                                  │
│  [#01-welcome-gate]  ← Zima posts welcome               │
│       ↓                                                  │
│  [#02-manifesto]     ← React ✅ to acknowledge          │
│       ↓                                                  │
│  [#03-rules]         ← React ✅ to acknowledge          │
│       ↓                                                  │
│  [#get-role]         ← Profile modal + role selection   │
│       ↓                                                  │
│  [#05-introductions] ← Zima auto-posts intro card       │
│       ↓                                                  │
│  [MAIN SERVER UNLOCKED]                                  │
│       ↓                                                  │
│  Member uses /zima call → Gets 3 connection suggestions │
└─────────────────────────────────────────────────────────┘
                          ↕
        ┌─────────────────┴─────────────────┐
        │                                    │
   ┌────▼────┐                          ┌───▼────┐
   │Supabase │                          │Railway │
   │(Postgres│ ←── stores all data ──── │ (host) │
   │  DB)    │                          │        │
   └─────────┘                          └────────┘
        ↑                                    ↑
        └────────────────┬───────────────────┘
                         │
                    ┌────┴────┐
                    │ Claude  │
                    │ Cowork  │ ← Mawuli manages here
                    └─────────┘
```

### The Existing Member Flow (Backfill)

```
Existing Member runs /zima onboard
       ↓
  [Profile Modal opens]
       ↓
  [Role selection]
       ↓
  [Auto-introduction posted]
       ↓
  Now eligible for /zima call
```

### Tech Stack
- **Bot**: Python (discord.py 2.3+)
- **Database**: Supabase (Postgres, free tier)
- **Hosting**: Railway ($5 free credit/mo)
- **Code repo**: GitHub (private)
- **Management**: Claude Cowork

### Cost
- Supabase: **$0** (free tier supports 500MB DB, 50k MAU)
- Railway: **$0-5/mo** (free credit usually covers small bots)
- GitHub: **$0**
- **Total: $0-5/month**

---

## 3. WHAT YOU NEED

### Accounts
- [x] Discord account
- [x] GitHub account + organization
- [x] Claude Cowork
- [ ] **Supabase account** ([supabase.com](https://supabase.com)) — sign up free
- [ ] **Railway account** ([railway.app](https://railway.app)) — sign up free

### Existing Discord Server
- [x] 500 members already in server
- [x] Channels and roles already configured
- [ ] Need to ADD: 5 onboarding channels under a new category
- [ ] Need to ADD: 5 progression roles
- [ ] Need to ADD: 8 skill roles + 8 mission roles (or use existing equivalents)

### Time Investment
- **Initial setup**: ~3 hours (one-time)
- **Migration of 500 members**: 4-6 weeks of light comms work
- **Ongoing operation**: ~15 min/week

---

## 4. PHASE 1: SUPABASE SETUP

### Step 1.1: Create Supabase Project
1. Go to [supabase.com](https://supabase.com) → Sign up with GitHub
2. New Project → name it `hopamine-zima`
3. Set a strong database password (save it)
4. Region: closest to Montreal (Eastern US: `us-east-1`)
5. Wait ~2 min for provisioning

### Step 1.2: Run the Schema
1. In Supabase dashboard → **SQL Editor** → **New Query**
2. Open `supabase_schema.sql` from the files I provided
3. Copy entire contents → paste into SQL editor → click **Run**
4. Should see: "Success. No rows returned." for each statement
5. Go to **Table Editor** → verify 4 tables exist: `users`, `matches`, `role_map`, `event_log`

### Step 1.3: Get API Credentials
1. Supabase dashboard → **Settings** → **API**
2. Copy these two values:
   - **Project URL** (looks like `https://xxxxx.supabase.co`)
   - **service_role key** (under "Project API keys" — NOT the anon key)
3. Save both — you'll add them to `.env` later

> ⚠️ The `service_role` key bypasses Row Level Security. Treat it like the database password. Never commit it. Never paste in public.

---

## 5. PHASE 2: GITHUB REPO

### Step 2.1: Create the Repo
1. GitHub → your organization → **New Repository**
2. Name: `zima-bot`
3. **Private**
4. Add README
5. Create

### Step 2.2: No PAT Needed
Since we're using Supabase for storage (not GitHub JSON), you don't need a Personal Access Token anymore. The repo is just for code storage and Railway deployment.

---

## 6. PHASE 3: DISCORD SERVER CONFIGURATION

Your server already exists. You'll add a few things.

### Step 3.1: Verify or Create the "Get-Role" Channel
Memory note: You mentioned this channel already exists. Confirm it's there. If not, create `#get-role` under your onboarding category.

### Step 3.2: Create Onboarding Channels (if missing)
Under a category called `🚪 ENTRY ZONE`:

| Channel | Purpose |
|---|---|
| `#01-welcome-gate` | First contact with Zima |
| `#02-manifesto` | Read & acknowledge Manifesto |
| `#03-rules` | Read & acknowledge rules |
| `#get-role` | **Existing channel** — profile modal happens here |
| `#05-introductions` | Auto-generated intro post |

### Step 3.3: Create Progression Roles
- `🌱 Arriving` (default for new members)
- `📖 Read Manifesto`
- `📋 Read Rules`
- `👤 Profile Complete`
- `✨ Hopamine Builder` (full server access)

### Step 3.4: Skill & Mission Roles
Already exist if you've configured them. Otherwise, create the 8 skill + 8 mission roles per the original SOP.

### Step 3.5: Channel Permissions
Configure each onboarding channel so only the appropriate progression role can see it:

```
#01-welcome-gate
  @everyone: ❌ View
  🌱 Arriving: ✅ View, ❌ Send

#02-manifesto
  @everyone: ❌ View
  🌱 Arriving: ✅ View + Add Reactions, ❌ Send

#03-rules
  @everyone: ❌ View
  📖 Read Manifesto: ✅ View + Add Reactions, ❌ Send

#get-role
  @everyone: ❌ View
  📋 Read Rules: ✅ View + Send
  ✨ Hopamine Builder: ✅ View (so existing members can run /zima onboard here)

#05-introductions
  @everyone: ❌ View
  👤 Profile Complete: ✅ View + Send
  ✨ Hopamine Builder: ✅ View + Send

Main server channels
  @everyone: ❌ View (or current settings)
  ✨ Hopamine Builder: ✅ View + Send
```

### Step 3.6: Role Hierarchy
In Server Settings → Roles, drag in this order:
```
[You/Admins]
Zima                  ← MUST be near top
✨ Hopamine Builder
👤 Profile Complete
📋 Read Rules
📖 Read Manifesto
[Skill + Mission roles]
🌱 Arriving
@everyone
```

### Step 3.7: Create Bot Application
1. [Discord Developer Portal](https://discord.com/developers/applications) → New Application → "Zima"
2. Bot tab → Reset Token → copy + save
3. Enable: Presence Intent, Server Members Intent, Message Content Intent
4. OAuth2 → URL Generator → scopes: `bot`, `applications.commands` → permission: Administrator
5. Use URL to invite Zima to your server

---

## 7. PHASE 4: BOT CONFIGURATION

### Step 4.1: Get the Code Files
You should have these files from this conversation:
- `zima.py`
- `requirements.txt`
- `.env.example`
- `supabase_schema.sql` (already used in Phase 1)
- `content/zima_lines.json`
- `content/rules.md`
- `README.md`

(Note: I deleted my manifesto draft since you have your own. Add yours as `content/manifesto.md`.)

### Step 4.2: Use Cowork to Set Up Local Repo
Tell Cowork:
```
Clone my GitHub repo [your-org]/zima-bot to my Desktop. Then create a folder structure: zima-bot/content/. Move the files I'm about to give you into the correct locations.
```

### Step 4.3: Add Your Manifesto
Place your existing Hopamine Manifesto file in `content/manifesto.md`. Tell Cowork:
```
Save my Hopamine Manifesto as content/manifesto.md in the zima-bot folder.
```

### Step 4.4: Create .env File
In Cowork:
```
Create a file named .env in zima-bot folder with these contents:
[paste from .env.example with your actual values filled in]
```

### Step 4.5: Create .gitignore
```
Create a file named .gitignore in zima-bot folder with:
.env
__pycache__/
*.pyc
```

### Step 4.6: Push to GitHub
```
Commit all files except .env to the zima-bot repo and push to GitHub.
```

---

## 8. PHASE 5: HOSTING

### Railway Setup
1. [railway.app](https://railway.app) → Sign in with GitHub
2. New Project → Deploy from GitHub repo → select `zima-bot`
3. Railway detects Python automatically
4. Click the service → **Variables** tab → **Raw Editor**
5. Paste contents of your `.env` file (same key=value format)
6. Click **Deploy** → wait ~2 minutes
7. Check logs — should see:
   ```
   ⊹ Starting Zima...
   ⊹ Zima online as Zima#XXXX
   ⊹ Connected to 1 guild(s)
   ⊹ Synced X commands
   ```
8. In Discord, Zima should now show green (online)

---

## 9. PHASE 6: THE ONBOARDING FLOW

### Stage 1: `#01-welcome-gate`
Zima auto-posts on member join:
> ⊹
>
> **[Name].**
>
> I am Zima.
>
> You have entered an ecosystem of builders. Before you participate, you will move through three points of orientation.
>
> Proceed to <#02-manifesto>.

### Stage 2: `#02-manifesto`
You manually pin your Hopamine Manifesto at the top of this channel (one-time setup). At the bottom of the post, add:
> *React ✅ when you've read and internalized this.*

Zima watches for ✅ reactions in this channel. When a member reacts:
- Removes `🌱 Arriving` role
- Adds `📖 Read Manifesto` role
- DMs: *"⊹ Noted. Proceed to <#03-rules>."*

### Stage 3: `#03-rules`
You manually pin the server rules (use the draft in `content/rules.md` or write your own). End with:
> *React ✅ when you've read and agreed.*

When a member reacts:
- Adds `📋 Read Rules` role
- Zima posts in `#get-role` with a button
- DMs: *"⊹ Understood. I need to register who you are. Proceed to <#get-role>."*

### Stage 4: `#get-role`
Member sees Zima's button: **"Open profile form"**. Clicking opens a modal:

| Field | Example |
|---|---|
| Your name | "Mawuli Campbell" |
| Age, Location | "33, Montreal QC" |
| Your skills | "Brand strategy, video direction, systems design" |
| How are you changing the world? | "Building media for regenerative builders" |
| What builders are you looking for? | "Filmmakers, regen ag founders, engineers" |

On submit:
- Saves to Supabase
- Shows skill + mission dropdown menus
- Member selects 1-4 skills + 1-3 missions
- Roles auto-assigned in Discord

### Stage 5: `#05-introductions`
Zima auto-posts an intro card:

> ⊹ A new builder has arrived ⊹
>
> **Mawuli Campbell • Montreal, QC**
>
> **Brings**: Brand strategy, video direction, systems design
>
> **Mission**: Building media for regenerative builders
>
> **Looking for**: Filmmakers, regen ag founders, engineers in Montreal
>
> *Say hi 👋*

Then:
- `👤 Profile Complete` role removed
- `✨ Hopamine Builder` role added
- **FULL SERVER UNLOCKED**

---

## 10. PHASE 7: BACKFILLING THE 500

See `MIGRATION_GUIDE.md` for the full playbook.

Short version:
1. Deploy Zima (per above)
2. Announce in your main channel: *"Existing members: run `/zima onboard` to register your profile"*
3. DM 10-20 trusted members first to test
4. Wait 1-2 weeks for organic adoption
5. Post personalized nudges to stragglers
6. Track progress via `/zima_admin` or Supabase dashboard

Expected timeline: **80% onboarded within 6-8 weeks**.

---

## 11. PHASE 8: OPERATING WITH COWORK

### Daily: 0 minutes (Zima runs itself)

### Weekly: 15 minutes
Tell Cowork:
```
Weekly Zima review. Connect to Supabase, then tell me:
1. How many new profiles registered this week?
2. Who is stuck mid-onboarding (joined >3 days ago, not complete)?
3. Any errors in the event_log?
```

### Monthly: 1 hour
```
Monthly Zima report. Connect to Supabase. Generate:
1. Total members, onboarded count, completion rate
2. Top 5 cities by member count
3. Most common skill + mission tags
4. Match call count (from event_log)
5. Suggest matching weight adjustments
```

### Editing Zima's Voice
```
Open content/zima_lines.json in zima-bot. Find the line called "welcome". Change the third paragraph to: [new text]. Commit and push.
```

Railway auto-redeploys in ~30 seconds. Zima now uses new content.

### Editing the Manifesto
```
Open content/manifesto.md. [Describe edit]. Commit and push.
```

### Pulling Data
```
Connect to Supabase. Show me all users who registered "Climate & Ecology" as a mission AND list Montreal as their city.
```

---

## 12. MAINTENANCE & SCALING

### When Things Grow

| Members | Notes |
|---|---|
| 500-1,000 | Current architecture works fine |
| 1,000-5,000 | Add caching layer, optimize match queries |
| 5,000+ | Add web dashboard, hire help |

### Backup
Supabase auto-backs-up daily. Manual export anytime via:
- Supabase dashboard → Database → Backups
- Or in Cowork: *"Export Supabase users table to CSV on my Desktop"*

### Updating Skills/Missions
To add a new skill or mission tag:
1. Add to Discord (create role)
2. In Cowork: *"Open zima.py. Add new entry to SKILL_OPTIONS: label='Healer', emoji='🩺'. Commit and push."*

---

## 13. FAILURE RECOVERY

### Zima offline (red dot)
```
Check Railway logs for zima-bot. Show me the last error.
```
Common causes: token expired, Supabase key revoked, code error from last commit.

### Members not getting roles
- Verify Zima's role is ABOVE all roles she assigns
- Check Supabase users table for the member — what's their `onboarding_stage`?
- Force-fix in Cowork: *"In Supabase, set user [ID]'s onboarding_stage to 'complete' and apply the Hopamine Builder role manually in Discord."*

### Data not saving
- Check SUPABASE_KEY in Railway env vars — must be `service_role` key, not `anon`
- Check Supabase project isn't paused (free tier pauses after 1 week of zero activity)

### Bad matches from /zima call
In Cowork: *"Open zima.py. Find WEIGHTS dictionary. Change to: skills=0.50, mission=0.30, location=0.20. Commit and push."*

---

## APPENDIX: KEY FILES REFERENCE

| File | What it does |
|---|---|
| `zima.py` | Main bot code |
| `requirements.txt` | Python dependencies |
| `.env` | Your secrets (NEVER commit) |
| `supabase_schema.sql` | DB schema (run once) |
| `content/manifesto.md` | Your Hopamine Manifesto |
| `content/rules.md` | Server rules |
| `content/zima_lines.json` | Zima's dialogue |

---

🤞 **Change the world the way you know how to.**
