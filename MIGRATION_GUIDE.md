# MIGRATION GUIDE: ONBOARDING THE 500
## Backfilling Existing Hopamine Members

You have ~500 members already in the server. They haven't been through Zima's flow. This guide handles the transition.

---

## THE PROBLEM

- 500 existing members have no profile data
- They need profiles for Zima's matching to be useful
- You can't force them through a full re-onboarding without losing them
- You can't have Zima call work for them without their data

## THE SOLUTION: HYBRID ROLLOUT

Two paths, running in parallel:

| Member Type | Path |
|---|---|
| **New members** (post-launch) | Full 5-stage onboarding flow |
| **Existing 500 members** | One-time `/zima onboard` command → fills profile directly |

The bot detects which path applies based on whether Zima has seen them before.

---

## ROLLOUT PHASES

### PHASE 1: Soft Launch (Day 1-7)

**Goal**: Deploy Zima, test with new members and a few trusted existing ones.

1. Deploy Zima per the SOP
2. Pin an announcement in your #announcements channel:

```
⊹ Zima is online.

She's our new server companion. Two things to know:

NEW MEMBERS: When you join, you'll be guided through orientation 
automatically. Just follow the prompts.

EXISTING MEMBERS: Once you're ready, run /zima onboard in any 
channel to register your profile. It takes 60 seconds and unlocks:
- /zima call (find 3 builders aligned with your work)
- /zima search (find people by skill or cause)
- Better connection-making across the community

No pressure. Take your time. But the network gets sharper for 
everyone when more profiles are filled in.

🤞
```

3. DM 10-20 trusted members directly, ask them to test `/zima onboard`
4. Watch for bugs, friction, confusion

### PHASE 2: Public Push (Week 2-3)

**Goal**: Get 30-50% of existing members onboarded.

Post in 3-5 channels (general, builders, opportunities, etc.):

```
⊹ Status check.

Zima can now connect you with 3 aligned builders in this 
community via /zima call.

But she can only do that if your profile is registered.

If you haven't yet: type /zima onboard anywhere. Takes 60s.

So far [X] of [TOTAL] members have registered. Top missions 
in the network right now: [list top 3 mission tags].
```

This works because:
- Specific number creates urgency
- Showing top missions hints at who they could meet
- "60 seconds" reframes effort cost

### PHASE 3: Personalized Nudge (Week 4-6)

**Goal**: Get 70-80% onboarded.

For members who still haven't registered, send a personalized DM (use Cowork to draft these):

```
Hey [name],

Quick one — Zima's matching tool is now running across the 
community. Two people in [shared location/interest] just 
registered profiles, and based on what I know about your work, 
I think there's a strong connection there.

Run /zima onboard when you have a sec — 60s and Zima can 
introduce you.
```

The personalized nudge works for stragglers because:
- Specific (mentions location/interest)
- Implies missed opportunity
- Easy ask (60s)

### PHASE 4: Steady State (Ongoing)

**Goal**: 90%+ onboarded; new members handled automatically.

- New members go through full flow on join
- Quarterly nudge to remaining un-onboarded members
- Use `/zima_admin` to track completion rate

---

## EXPECTED COMPLETION CURVE

Based on similar community migrations:

```
Week 1:   15-20% (trusted early adopters)
Week 2:   40-50% (after announcement)
Week 4:   65-75% (after personalized nudges)
Week 8:   80-85% (steady state)
Month 6:  90%+ (with occasional reminders)
```

The last 10% may never onboard. That's fine. They're either lurkers or churning anyway. Don't chase them.

---

## ANNOUNCEMENT TEMPLATES

### Pin in #announcements (Day 1)

```
⊹ ZIMA IS LIVE ⊹

Our new server companion is online. Here's what changes:

→ NEW MEMBERS: Auto-guided through orientation
→ EXISTING MEMBERS: Run /zima onboard to register (60s)

What Zima does:
• /zima call — Find 3 builders aligned with your work
• /zima search [keyword] — Find specific types of builders
• /zima profile — See/edit what Zima knows about you
• /zima manifesto — Re-read the Hopamine Manifesto

This is how we stop being a server and start being a network.

Change the world the way you know how to. 🤞
```

### DM to Trusted 10-20 (Day 2)

```
Hey [name] — just deployed Zima to the server. She's the 
companion bot that'll connect builders to each other.

Could you do me a favor and run /zima onboard? Want to make 
sure the flow doesn't break before I push it to everyone. 
Takes 60s, and once enough people register, /zima call starts 
returning legit connection suggestions.

LMK if anything breaks.
```

### Reminder Post (Week 2)

```
⊹ Quick status

500 of you are in this server. 
[X] have run /zima onboard so far.

Top missions registered: [Climate], [Frontier Tech], [Built Env]
Top locations: [Montreal], [NYC], [Toronto]

If you haven't registered yet: /zima onboard, 60s, you're done.
Once you're in, /zima call finds you 3 builders to know.
```

---

## TROUBLESHOOTING THE MIGRATION

### "/zima onboard isn't working for me"

Most likely:
- Member is currently typing the command in DMs (slash commands only work in server channels)
- Bot is offline (check Railway logs)
- Discord cache issue — have them refresh Discord

### "I onboarded but /zima call returns nothing"

- Wait until at least 5-10 other people have onboarded
- Verify their profile saved: `/zima profile`
- Check Supabase dashboard → users table for their record

### "I made a mistake in my profile, how do I fix it?"

For now: have them tell you, you fix it directly in Supabase. Later we can build `/zima edit` command if needed.

In Cowork:
```
Connect to Supabase. In the users table, find the user with name '[X]'. 
Update their [field] to [new value].
```

### "Some existing members never join channels — they're inactive"

Don't worry about them. The migration handles active members. Inactive members will see Zima's flow if they ever come back.

---

## SUPABASE QUERIES FOR TRACKING PROGRESS

In Supabase Dashboard → SQL Editor:

### Total members vs onboarded
```sql
select 
  count(*) as total,
  count(*) filter (where onboarding_stage in ('complete', 'backfilled')) as onboarded,
  round(100.0 * count(*) filter (where onboarding_stage in ('complete', 'backfilled')) / count(*), 1) as percent
from users;
```

### Recent onboardings (last 7 days)
```sql
select name, location, mission, onboarding_completed_at
from users
where onboarding_completed_at > now() - interval '7 days'
order by onboarding_completed_at desc;
```

### Stuck members (registered but didn't finish)
```sql
select name, discord_username, onboarding_stage, joined_at
from users
where onboarding_stage not in ('complete', 'backfilled')
and joined_at < now() - interval '3 days';
```

### Top missions in network
```sql
select 
  jsonb_array_elements_text(mission_roles) as mission,
  count(*) as members
from users
where onboarding_stage in ('complete', 'backfilled')
group by mission
order by members desc;
```

You can also paste these queries into Cowork: *"Run this Supabase query: [paste]"*.

---

## ONE-WEEK CHECKLIST POST-LAUNCH

- [ ] Day 1: Deploy Zima, post announcement, DM 10 trusted members
- [ ] Day 2: Check Supabase for first 10 profiles, verify data is clean
- [ ] Day 3: Address any feedback from trusted testers, push fixes via Cowork
- [ ] Day 5: Post second reminder in main channels
- [ ] Day 7: Run completion rate query, decide if Phase 2 push is needed

---

🤞
