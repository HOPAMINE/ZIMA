# COWORK PLAYBOOK FOR ZIMA (v2)
## How to Operate Zima Without Touching Code

Your **non-coding control panel**. Use these commands in Cowork. Connect to Supabase for data tasks; edit files for content/voice tasks.

---

## INITIAL SETUP

### Clone the repo
```
Clone my GitHub repo [your-org]/zima-bot to my Desktop.
```

### Create .env (after collecting all IDs)
```
In zima-bot folder, create .env file. Contents in next message.
```
Then paste the .env contents.

### Push to GitHub
```
Commit all files in zima-bot (except .env) and push to GitHub.
```

### Connect Cowork to Supabase
```
Connect to my Supabase project at [YOUR-PROJECT].supabase.co. Use the service_role key I have stored.
```

(Cowork should handle this via your Supabase API connection. If not, you can run queries by pasting them.)

---

## CONTENT EDITING

### Update the Manifesto
```
Open content/manifesto.md. I want to change [specific text]. Make the edit, commit, and push.
```

### Update Server Rules
```
Open content/rules.md. Add new rule about [topic]. Commit and push.
```

### Change Zima's Voice
```
Open content/zima_lines.json. Find the line "welcome". Change it to: [new text]. Save and push.
```

### Add a Skill or Mission Tag
```
Open zima.py. Find SKILL_OPTIONS (or MISSION_OPTIONS). Add a new entry: label="X", emoji="Y", description="Z". Commit and push.
```

---

## DATA INSIGHTS (SUPABASE)

### Total members + onboarding rate
```
Run this Supabase query:

select 
  count(*) as total,
  count(*) filter (where onboarding_stage in ('complete', 'backfilled')) as onboarded,
  round(100.0 * count(*) filter (where onboarding_stage in ('complete', 'backfilled')) / count(*), 1) as percent
from users;
```

### Recent profiles (last 7 days)
```
Run this query and show me the results:

select name, location, mission, looking_for, onboarding_completed_at
from users
where onboarding_completed_at > now() - interval '7 days'
order by onboarding_completed_at desc;
```

### Stuck members
```
Find members who registered but didn't complete onboarding (joined >3 days ago):

select name, discord_username, onboarding_stage, joined_at
from users
where onboarding_stage not in ('complete', 'backfilled')
and joined_at < now() - interval '3 days'
order by joined_at;
```

### Top missions in the network
```
What are the most common mission tags?

select 
  jsonb_array_elements_text(mission_roles) as mission,
  count(*) as members
from users
where onboarding_stage in ('complete', 'backfilled')
group by mission
order by members desc;
```

### Top cities
```
Where are members located?

select city, country, count(*) as members
from users
where onboarding_stage in ('complete', 'backfilled')
and city is not null
group by city, country
order by members desc
limit 20;
```

### Find specific builders
```
Find anyone whose mission or skills mention "[keyword]":

select name, location, skills, mission
from users
where onboarding_stage in ('complete', 'backfilled')
and (
  skills ilike '%[keyword]%'
  or mission ilike '%[keyword]%'
  or background ilike '%[keyword]%'
);
```

### Match history
```
Show me all matches Zima has suggested in the last 30 days:

select 
  ua.name as user_a, 
  ub.name as user_b, 
  m.score, 
  m.created_at
from matches m
join users ua on m.user_a = ua.user_id
join users ub on m.user_b = ub.user_id
where m.created_at > now() - interval '30 days'
order by m.score desc
limit 50;
```

### Export to CSV
```
Export the users table to CSV. Columns: name, age, location, skills, mission, looking_for, joined_at, onboarding_stage. Save to my Desktop as members_export_[today].csv.
```

---

## MIGRATION TRACKING (THE 500)

### Onboarding progress over time
```
How many existing members are running /zima onboard?

select 
  date_trunc('day', onboarding_completed_at) as day,
  count(*) as registrations
from users
where is_existing_member = true 
and onboarding_completed_at is not null
group by day
order by day desc;
```

### Who hasn't onboarded yet
```
List existing members (already in server) who haven't run /zima onboard:

select discord_username, joined_at
from users
where is_existing_member = true
and onboarding_stage not in ('complete', 'backfilled');
```

### Generate personalized nudge list
```
Find existing members who haven't onboarded, ranked by how recently they were active.

Then draft a personalized DM template I can copy-paste to each one. Use this format:

"Hey [name], Zima's matching is now active across the server. Two builders in [their likely interest] have registered profiles this week. Run /zima onboard when you have 60 seconds — Zima can connect you."
```

---

## MAINTENANCE

### Backup database
```
Connect to Supabase. Export the entire users table to a CSV. Save as zima_backup_users_[today].csv on my Desktop. Do the same for matches and event_log tables.
```

### Check recent errors
```
Connect to Supabase. Run:

select metadata, created_at
from event_log
where event_type = 'error'
order by created_at desc
limit 20;

Tell me if there are any patterns.
```

### Review last code change
```
Show me the last commit in zima-bot. What was changed?
```

### Revert a bad change
```
The last change broke something. Revert the most recent commit and push to GitHub.
```

---

## ADJUSTING ZIMA'S BEHAVIOR

### Change matching weights
```
Open zima.py. Find WEIGHTS dictionary near the top. Change to:
- skills: [new value]
- mission: [new value]
- location: [new value]
(Must sum to 1.0.) Commit and push.
```

### Make matching more global
```
Open zima.py. Find WEIGHTS. Change location to 0.10 and increase skills to 0.50. This will deprioritize geography. Commit and push.
```

### Make Zima more verbose
```
Open content/zima_lines.json. For each line, add a follow-up sentence that gives more context. Maintain the Zima Blue tone — calm, minimal, contemplative.
```

### Make Zima more terse
```
Open content/zima_lines.json. Cut every line by 30%. Remove anything that's not essential. Keep the ⊹ prefix.
```

---

## DIAGNOSTICS

### Zima offline?
```
Check Railway dashboard for zima-bot deployment. Show me the status and the last 50 lines of logs.
```

### Failed deploys?
```
Show me the last 5 deploys in Railway and which ones failed. For failed ones, show the error.
```

### Slow performance?
```
Connect to Supabase. Show me the slowest queries in the last 24 hours.
```

---

## WEEKLY ROUTINE (15 MIN, EVERY MONDAY)

Paste this:
```
Weekly Zima review. Connect to Supabase, then:

1. How many new profiles registered in the last 7 days?
2. List members who joined but are stuck in onboarding (joined >3 days ago, not complete).
3. Top 3 missions and locations among recent registrations.
4. Any errors in event_log this week?
5. Suggest one action I should take this week based on the data.
```

---

## MONTHLY ROUTINE (1 HOUR, FIRST OF MONTH)

```
Monthly Zima report. Connect to Supabase. Generate a markdown document covering:

1. Membership growth this month
2. Onboarding completion rate (running total)
3. Top 5 cities, top 5 missions, top 5 skill tags
4. Match call frequency (how often is /zima call used?)
5. Any "super-connectors" (members appearing in many matches)
6. Any concerning patterns (e.g., onboarding drop-off at specific stage)
7. Recommended actions for next month

Save as monthly_report_[YYYY-MM].md on my Desktop.
```

---

## EMERGENCY COMMANDS

### Wrong role assigned
```
Member [Discord ID] has the wrong role. Check their onboarding_stage in Supabase. If it doesn't match their current role, suggest a fix command for me to run in Discord.
```

### Corrupted profile
```
Member [name] says their profile is wrong. Pull their record from Supabase. Show me what's in each field. I'll tell you what to fix.
```

### Force complete onboarding (for VIPs)
```
Connect to Supabase. Update user with discord_username = '[name]':
SET onboarding_stage = 'backfilled', 
    onboarding_completed_at = now(),
    is_existing_member = true.

Then tell me their Discord ID so I can manually add the ✨ Hopamine Builder role.
```

### Pause Zima temporarily
```
In Railway, pause the zima-bot deployment. Tell me when it's paused so I can announce the maintenance window.
```

---

## LANGUAGE TIPS FOR COWORK

✅ **Specific**: "Open content/manifesto.md, change paragraph 3 to: [text]. Commit and push."
✅ **Actionable**: "Run this Supabase query: [SQL]. Show me results in a table."
✅ **Bounded**: "Top 5 missions. Last 30 days. Format as markdown table."

❌ **Vague**: "Make Zima better"
❌ **Open-ended**: "Tell me about the data"

---

## QUICK REFERENCE

| Task | Pattern |
|---|---|
| Edit content | "Open [file], change [X] to [Y], push" |
| Query data | "Run this Supabase query: [SQL]" |
| Backup | "Export Supabase table [X] to CSV on Desktop" |
| Diagnose | "Check Railway logs, show last error" |
| Migrate user | "Update user [X] in Supabase: set [field] = [value]" |

🤞
