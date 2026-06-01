# ZIMA DEPLOYMENT CHECKLIST (v2)
## Step-by-Step From Zero to Live

Work through this in order. Each session is independent.

**Total time: ~3 hours initial setup + 4-6 weeks for full 500-member migration**

---

## ⬜ SESSION 1: Accounts & Database (45 min)

### Step 1: Supabase Setup
- [ ] Sign up at [supabase.com](https://supabase.com) with GitHub
- [ ] New Project → name `hopamine-zima`
- [ ] Set strong DB password → SAVE IT
- [ ] Region: closest to Montreal (us-east-1)
- [ ] Wait ~2 min for provisioning

### Step 2: Run Database Schema
- [ ] Supabase dashboard → SQL Editor → New Query
- [ ] Open `supabase_schema.sql` from the files
- [ ] Copy entire contents → paste → Run
- [ ] Verify: Table Editor shows `users`, `matches`, `role_map`, `event_log`

### Step 3: Get Supabase Credentials
- [ ] Supabase → Settings → API
- [ ] Copy **Project URL** → save
- [ ] Copy **service_role key** (NOT anon key) → save securely

### Step 4: GitHub Repo
- [ ] New private repo in your org named `zima-bot`
- [ ] Initialize with README

### Step 5: Discord Bot Application
- [ ] [Discord Developer Portal](https://discord.com/developers/applications)
- [ ] New Application → "Zima"
- [ ] Bot tab → Reset Token → SAVE
- [ ] Enable intents:
  - [ ] Presence Intent
  - [ ] Server Members Intent
  - [ ] Message Content Intent
- [ ] Save changes

### Step 6: Invite Zima
- [ ] OAuth2 → URL Generator
- [ ] Scopes: ✅ `bot` ✅ `applications.commands`
- [ ] Permissions: ✅ Administrator
- [ ] Use URL → invite to your server
- [ ] Verify Zima appears (offline) in member list

### Step 7: Railway Account
- [ ] Sign up at [railway.app](https://railway.app) with GitHub

✅ **End of Session 1**: Accounts, database, and Discord app ready.

---

## ⬜ SESSION 2: Discord Server Configuration (45 min)

### Step 8: Enable Developer Mode
- [ ] Discord → User Settings → Advanced → Toggle ON Developer Mode

### Step 9: Create Onboarding Channels
Under category `🚪 ENTRY ZONE`:
- [ ] `#01-welcome-gate`
- [ ] `#02-manifesto`
- [ ] `#03-rules`
- [ ] `#get-role` ← **verify this exists; if so use existing**
- [ ] `#05-introductions`

### Step 10: Create Progression Roles
- [ ] `🌱 Arriving`
- [ ] `📖 Read Manifesto`
- [ ] `📋 Read Rules`
- [ ] `👤 Profile Complete`
- [ ] `✨ Hopamine Builder`

### Step 11: Skill Roles (if not already in your server)
- [ ] `🛠️ Builder`
- [ ] `🎨 Creator`
- [ ] `📝 Writer`
- [ ] `📊 Strategist`
- [ ] `🌱 Grower`
- [ ] `🎓 Academic`
- [ ] `💼 Founder`
- [ ] `🤝 Connector`

### Step 12: Mission Roles (if not already in your server)
- [ ] `🌍 Climate & Ecology`
- [ ] `🥕 Regenerative Ag`
- [ ] `🏗️ Built Environment`
- [ ] `🧬 Bio & Health`
- [ ] `🤖 Frontier Tech`
- [ ] `🎓 Education`
- [ ] `🎨 Arts & Culture`
- [ ] `⚡ Energy`

### Step 13: Role Hierarchy
Drag in order (top = most powerful):
- [ ] Zima (top, just below you)
- [ ] ✨ Hopamine Builder
- [ ] 👤 Profile Complete
- [ ] 📋 Read Rules
- [ ] 📖 Read Manifesto
- [ ] Skill + Mission roles
- [ ] 🌱 Arriving
- [ ] @everyone

### Step 14: Channel Permissions
For each onboarding channel:

**#01-welcome-gate**:
- [ ] @everyone: ❌ View
- [ ] 🌱 Arriving: ✅ View, ❌ Send

**#02-manifesto**:
- [ ] @everyone: ❌ View
- [ ] 🌱 Arriving: ✅ View + Add Reactions, ❌ Send

**#03-rules**:
- [ ] @everyone: ❌ View
- [ ] 📖 Read Manifesto: ✅ View + Add Reactions, ❌ Send

**#get-role**:
- [ ] @everyone: ❌ View
- [ ] 📋 Read Rules: ✅ View + Send
- [ ] ✨ Hopamine Builder: ✅ View (so existing members can run /zima onboard here)

**#05-introductions**:
- [ ] @everyone: ❌ View
- [ ] 👤 Profile Complete: ✅ View + Send
- [ ] ✨ Hopamine Builder: ✅ View + Send

### Step 15: Pin Manifesto and Rules
- [ ] Post your existing Hopamine Manifesto in `#02-manifesto`. Add a closing line: *"React ✅ when you've read and internalized this."*
- [ ] Post server rules in `#03-rules`. End with: *"React ✅ when you've read and agreed."*
- [ ] Pin both posts to their channels
- [ ] React ✅ yourself first so the reaction is visible

### Step 16: Collect IDs
Right-click each → Copy ID. Save to a notes file:
- [ ] Server (Guild) ID
- [ ] Welcome channel ID
- [ ] Manifesto channel ID
- [ ] Rules channel ID
- [ ] **Get-role channel ID**
- [ ] Intro channel ID
- [ ] Arriving role ID
- [ ] Read Manifesto role ID
- [ ] Read Rules role ID
- [ ] Profile Complete role ID
- [ ] Hopamine Builder role ID

✅ **End of Session 2**: Discord fully configured.

---

## ⬜ SESSION 3: Code Setup (30 min)

### Step 17: Open Cowork
- [ ] Launch Claude Cowork

### Step 18: Clone Repo
Tell Cowork:
```
Clone my GitHub repo [your-org]/zima-bot to my Desktop.
```

### Step 19: Add Files
Save these into `zima-bot/`:
- [ ] `zima.py`
- [ ] `requirements.txt`
- [ ] `.env.example`
- [ ] `README.md`
- [ ] `MIGRATION_GUIDE.md`
- [ ] `ZIMA_SOP.md`

Create folder `zima-bot/content/` and add:
- [ ] `content/zima_lines.json`
- [ ] `content/rules.md` (or your version)
- [ ] **`content/manifesto.md`** ← your existing Hopamine Manifesto goes here

### Step 20: Create .gitignore
Tell Cowork:
```
In zima-bot folder, create .gitignore with contents:
.env
__pycache__/
*.pyc
```

### Step 21: Create .env File
```
In zima-bot folder, create a file named .env. Contents in next message.
```

Then paste (with real values):
```
DISCORD_TOKEN=[your token]
SUPABASE_URL=https://YOUR-PROJECT.supabase.co
SUPABASE_KEY=[your service_role key]
GUILD_ID=[your server ID]
WELCOME_CHANNEL_ID=[ID]
MANIFESTO_CHANNEL_ID=[ID]
RULES_CHANNEL_ID=[ID]
GET_ROLE_CHANNEL_ID=[ID]
INTRO_CHANNEL_ID=[ID]
ROLE_ARRIVING=[ID]
ROLE_READ_MANIFESTO=[ID]
ROLE_READ_RULES=[ID]
ROLE_PROFILE_COMPLETE=[ID]
ROLE_HOPAMINE_BUILDER=[ID]
```

### Step 22: Push to GitHub
```
Commit all files (except .env, which is gitignored) and push to GitHub.
```

✅ **End of Session 3**: Code ready to deploy.

---

## ⬜ SESSION 4: Deploy (20 min)

### Step 23: Connect Railway to GitHub
- [ ] Railway dashboard → New Project → Deploy from GitHub
- [ ] Authorize Railway for your org
- [ ] Select `zima-bot`

### Step 24: Add Environment Variables
- [ ] Click service → Variables → Raw Editor
- [ ] Paste contents of `.env` (key=value format)
- [ ] Save

### Step 25: Trigger Deploy
- [ ] Wait ~2 min for build
- [ ] Check logs:
  ```
  ⊹ Starting Zima...
  ⊹ Zima online as Zima#XXXX
  ⊹ Connected to 1 guild(s)
  ⊹ Synced X commands
  ```

### Step 26: Verify Live
- [ ] Discord → Zima shows green (online)
- [ ] Type `/zima help` → should show help embed

✅ **End of Session 4**: Zima is LIVE.

---

## ⬜ SESSION 5: Testing (30 min)

### Step 27: Test as Existing Member (Yourself)
Since you're an existing member:
- [ ] Type `/zima onboard` in any channel
- [ ] Modal should open
- [ ] Fill it out → submit
- [ ] Select skills + missions
- [ ] Verify intro post appears in #05-introductions
- [ ] Verify you got ✨ Hopamine Builder role
- [ ] Verify Supabase → users table has your record

### Step 28: Test as New Member
With a test account or trusted friend:
- [ ] Have them join the server with invite link
- [ ] Welcome message in #01-welcome-gate
- [ ] React ✅ in #02-manifesto → role progresses
- [ ] React ✅ in #03-rules → Zima posts button in #get-role
- [ ] Click button → modal → fill out → submit
- [ ] Select skills/missions
- [ ] Intro auto-posts in #05-introductions
- [ ] Full server access granted

### Step 29: Test Matching
- [ ] Run `/zima call` → should return your test account (and vice versa)
- [ ] Run `/zima search [keyword]` → should find matching profiles

### Step 30: Test Admin
- [ ] Run `/zima_admin` → shows diagnostics

✅ **End of Session 5**: Fully tested, ready for migration.

---

## ⬜ PHASE 6: 500-MEMBER MIGRATION (4-6 weeks)

See `MIGRATION_GUIDE.md` for the full playbook.

### Week 1: Soft Launch
- [ ] Post announcement in main channel
- [ ] DM 10-20 trusted members → ask them to run `/zima onboard`
- [ ] Monitor for bugs
- [ ] Goal: 15-20% onboarded

### Week 2-3: Public Push
- [ ] Post reminder with current stats
- [ ] Highlight top missions/locations in the network
- [ ] Goal: 50% onboarded

### Week 4-6: Personalized Nudges
- [ ] Use Cowork to query: who's stuck?
- [ ] Send personalized DMs to high-priority members
- [ ] Goal: 80% onboarded

### Ongoing
- [ ] Weekly `/zima_admin` check
- [ ] Monthly report via Cowork

---

## TROUBLESHOOTING

### "Zima won't come online"
1. Railway logs → what error?
2. Most common: wrong token in env vars

### "Member reacted ✅ but didn't get role"
1. Zima's role must be ABOVE all member roles
2. Check that intents are enabled in Developer Portal

### "Modal doesn't appear"
1. Re-invite bot with `applications.commands` scope
2. Restart bot in Railway

### "/zima onboard isn't working"
1. Only works in server channels, not DMs
2. Wait 1-2 min after deploy for slash commands to register

### "Data not saving to Supabase"
1. Check SUPABASE_KEY is `service_role`, not `anon`
2. Supabase free tier pauses after 7 days inactivity — log into dashboard to wake it

---

🤞 **Welcome to mission control.**
