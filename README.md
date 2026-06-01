# Zima

*Hopamine Server Companion. Inspired by the Zima Blue episode of Love, Death & Robots.*

An ambient intelligence that orients new builders, registers their profiles, and matches them across the Hopamine ecosystem.

---

## What Zima Does

- Routes every new member through a 5-stage onboarding flow
- Collects clean, structured profile data (name, age, location, skills, mission, looking-for)
- Matches builders to each other via weighted scoring across skills, mission, and location
- Stores everything in Supabase (Postgres)

## Commands

| Command | What it does |
|---|---|
| `/zima call` | Find 3 aligned builders |
| `/zima onboard` | Existing members: fill profile (one-time) |
| `/zima profile` | View your profile |
| `/zima search [keyword]` | Find builders by skill or mission |
| `/zima manifesto` | Re-read the Hopamine Manifesto |
| `/zima help` | All commands |

## Repo Structure

```
zima-bot/
├── zima.py                 # Main bot code
├── requirements.txt        # Python dependencies
├── supabase_schema.sql     # DB schema (run once in Supabase)
├── .env.example            # Environment variables template
├── .gitignore              # Excludes .env from commits
├── README.md               # This file
├── content/
│   ├── manifesto.md        # Hopamine Manifesto
│   ├── rules.md            # Server rules
│   └── zima_lines.json     # Zima's dialogue
└── docs/
    ├── ZIMA_SOP.md         # Master operating procedure
    ├── DEPLOYMENT_CHECKLIST.md
    ├── COWORK_PLAYBOOK.md
    └── MIGRATION_GUIDE.md
```

## Setup

See `ZIMA_SOP.md` for the complete guide.

Quick version:
1. Set up Supabase project, run `supabase_schema.sql`
2. Create Discord bot in Developer Portal, get token
3. Copy `.env.example` → `.env`, fill in values
4. Deploy to Railway from this GitHub repo
5. Invite Zima to your server

## Editing Content (No Code Required)

To update what Zima says or what's in the manifesto/rules:

1. Edit `content/manifesto.md`, `content/rules.md`, or `content/zima_lines.json`
2. Commit and push
3. Railway auto-redeploys
4. Done

Use Claude Cowork to handle file edits and Git commands.

## Voice

Zima draws from the Zima Blue episode of Love, Death & Robots. Characteristics:
- Calm
- Minimal
- Contemplative
- Declarative
- Genderless (it/its)
- Prefixed with ⊹

No "Hey! Listen!" energy. No chirpiness. No emojis except the ⊹ signature and rare punctuation.

## Privacy

Member data lives in private Supabase. Treat Supabase service_role key and Discord token as production secrets.

## License

Private. All rights reserved by Hopamine.

---

*Change the world the way you know how to.* 🤞
