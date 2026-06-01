"""
═══════════════════════════════════════════════════════════════════
ZIMA — HOPAMINE SERVER COMPANION
═══════════════════════════════════════════════════════════════════

A Zima Blue-inspired ambient intelligence that:
- Onboards new members through a 5-stage flow
- Backfills profiles for existing members via /zima onboard
- Stores all data in Supabase (Postgres)
- Matches builders by skills + mission + location

Voice: Calm. Minimal. Contemplative. Ungendered (it/its).
Inspired by the Zima Blue episode of Love, Death & Robots.

For setup instructions, see ZIMA_SOP.md
For content edits, edit files in /content (no need to touch this file)
═══════════════════════════════════════════════════════════════════
"""

import os
import json
from datetime import datetime, timezone
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
from supabase import create_client, Client

# ═══════════════════════════════════════════════════════════════
# CONFIGURATION (loaded from .env)
# ═══════════════════════════════════════════════════════════════

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
GUILD_ID = int(os.getenv("GUILD_ID", 0))

# Channel IDs
WELCOME_CHANNEL_ID = int(os.getenv("WELCOME_CHANNEL_ID", 0))
MANIFESTO_CHANNEL_ID = int(os.getenv("MANIFESTO_CHANNEL_ID", 0))
RULES_CHANNEL_ID = int(os.getenv("RULES_CHANNEL_ID", 0))
GET_ROLE_CHANNEL_ID = int(os.getenv("GET_ROLE_CHANNEL_ID", 0))
INTRO_CHANNEL_ID = int(os.getenv("INTRO_CHANNEL_ID", 0))

# Role IDs
ROLE_ARRIVING = int(os.getenv("ROLE_ARRIVING", 0))
ROLE_READ_MANIFESTO = int(os.getenv("ROLE_READ_MANIFESTO", 0))
ROLE_READ_RULES = int(os.getenv("ROLE_READ_RULES", 0))
ROLE_PROFILE_COMPLETE = int(os.getenv("ROLE_PROFILE_COMPLETE", 0))
ROLE_HOPAMINE_BUILDER = int(os.getenv("ROLE_HOPAMINE_BUILDER", 0))

# Brand
HOPAMINE_BLUE = 0x5BC2E7

# Matching weights (must sum to 1.0)
WEIGHTS = {
    "skills": 0.40,
    "mission": 0.35,
    "location": 0.25,
}

# ═══════════════════════════════════════════════════════════════
# SUPABASE STORAGE
# ═══════════════════════════════════════════════════════════════

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def db_upsert_user(user_id: str, data: dict) -> bool:
    try:
        data["user_id"] = user_id
        supabase.table("users").upsert(data).execute()
        return True
    except Exception as e:
        print(f"✗ DB upsert error: {e}")
        return False


def db_get_user(user_id: str) -> Optional[dict]:
    try:
        result = supabase.table("users").select("*").eq("user_id", user_id).execute()
        return result.data[0] if result.data else None
    except Exception as e:
        print(f"✗ DB get error: {e}")
        return None


def db_get_all_completed() -> list:
    """Get all users eligible for matching (completed or backfilled)."""
    try:
        result = (
            supabase.table("users")
            .select("*")
            .in_("onboarding_stage", ["complete", "backfilled"])
            .execute()
        )
        return result.data or []
    except Exception as e:
        print(f"✗ DB query error: {e}")
        return []


def db_update_stage(user_id: str, stage: str, **timestamps):
    data = {"onboarding_stage": stage}
    data.update(timestamps)
    return db_upsert_user(user_id, data)


def log_event(event_type: str, user_id: str = None, metadata: dict = None):
    try:
        supabase.table("event_log").insert({
            "event_type": event_type,
            "user_id": user_id,
            "metadata": metadata or {},
        }).execute()
    except Exception:
        pass


def log_match(user_a: str, user_b: str, scores: dict):
    try:
        supabase.table("matches").insert({
            "user_a": user_a,
            "user_b": user_b,
            "score": scores["total"],
            "skill_score": scores["skills"],
            "mission_score": scores["mission"],
            "location_score": scores["location"],
        }).execute()
    except Exception as e:
        print(f"✗ Match log error: {e}")


# ═══════════════════════════════════════════════════════════════
# BOT SETUP
# ═══════════════════════════════════════════════════════════════

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.reactions = True

bot = commands.Bot(command_prefix="!", intents=intents)

LINES = {}


def load_lines() -> dict:
    try:
        with open("content/zima_lines.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def load_content_file(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"[Content file not found: {path}]"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_location(location: str) -> tuple:
    if not location:
        return ("", "")
    parts = [p.strip().lower() for p in location.split(",")]
    if len(parts) >= 2:
        return (parts[0], parts[-1])
    return (parts[0], parts[0])


async def safe_dm(member: discord.Member, content: str):
    try:
        await member.send(content)
    except discord.Forbidden:
        pass


# ═══════════════════════════════════════════════════════════════
# ON_READY
# ═══════════════════════════════════════════════════════════════

@bot.event
async def on_ready():
    global LINES
    LINES = load_lines()
    print(f"⊹ Zima online as {bot.user}")
    print(f"⊹ Connected to {len(bot.guilds)} guild(s)")
    
    try:
        synced = await bot.tree.sync()
        print(f"⊹ Synced {len(synced)} commands")
    except Exception as e:
        print(f"✗ Sync error: {e}")


# ═══════════════════════════════════════════════════════════════
# ON_MEMBER_JOIN
# ═══════════════════════════════════════════════════════════════

@bot.event
async def on_member_join(member: discord.Member):
    if member.bot:
        return
    
    role = member.guild.get_role(ROLE_ARRIVING)
    if role:
        try:
            await member.add_roles(role)
        except discord.Forbidden:
            print(f"✗ Cannot assign role — check Zima's role hierarchy")
    
    db_upsert_user(str(member.id), {
        "discord_username": member.name,
        "display_name": member.display_name,
        "onboarding_stage": "arrived",
        "joined_at": now_iso(),
        "is_existing_member": False,
    })
    log_event("join", str(member.id), {"username": member.name})
    
    channel = bot.get_channel(WELCOME_CHANNEL_ID)
    if channel:
        embed = discord.Embed(
            title="⊹",
            description=LINES.get("welcome", "").format(
                name=member.display_name,
                manifesto_channel=MANIFESTO_CHANNEL_ID,
            ),
            color=HOPAMINE_BLUE,
        )
        await channel.send(f"{member.mention}", embed=embed)


# ═══════════════════════════════════════════════════════════════
# ON_RAW_REACTION_ADD
# ═══════════════════════════════════════════════════════════════

@bot.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent):
    if str(payload.emoji) != "✅":
        return
    
    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    
    member = guild.get_member(payload.user_id)
    if not member or member.bot:
        return
    
    if payload.channel_id == MANIFESTO_CHANNEL_ID:
        arriving = guild.get_role(ROLE_ARRIVING)
        manifesto = guild.get_role(ROLE_READ_MANIFESTO)
        
        if arriving in member.roles:
            await member.remove_roles(arriving)
            await member.add_roles(manifesto)
            db_update_stage(str(member.id), "manifesto_read", manifesto_read_at=now_iso())
            log_event("manifesto_read", str(member.id))
            await safe_dm(member, LINES.get("manifesto_done", "").format(
                rules_channel=RULES_CHANNEL_ID
            ))
    
    elif payload.channel_id == RULES_CHANNEL_ID:
        manifesto = guild.get_role(ROLE_READ_MANIFESTO)
        rules = guild.get_role(ROLE_READ_RULES)
        
        if manifesto in member.roles:
            await member.remove_roles(manifesto)
            await member.add_roles(rules)
            db_update_stage(str(member.id), "rules_read", rules_read_at=now_iso())
            log_event("rules_read", str(member.id))
            
            channel = bot.get_channel(GET_ROLE_CHANNEL_ID)
            if channel:
                embed = discord.Embed(
                    title="⊹",
                    description=LINES.get("rules_done_public", "").format(
                        name=member.display_name,
                    ),
                    color=HOPAMINE_BLUE,
                )
                view = ProfileButton()
                await channel.send(f"{member.mention}", embed=embed, view=view)
            
            await safe_dm(member, LINES.get("rules_done", "").format(
                get_role_channel=GET_ROLE_CHANNEL_ID
            ))


# ═══════════════════════════════════════════════════════════════
# PROFILE MODAL
# ═══════════════════════════════════════════════════════════════

class ProfileModal(discord.ui.Modal, title="Builder Profile"):
    name = discord.ui.TextInput(
        label="Your name",
        placeholder="Mawuli Campbell",
        max_length=100,
        required=True,
    )
    age_location = discord.ui.TextInput(
        label="Age, Location (e.g. '33, Montreal QC')",
        placeholder="33, Montreal QC",
        max_length=100,
        required=True,
    )
    skills = discord.ui.TextInput(
        label="Your skills",
        placeholder="Brand strategy, video direction, systems design...",
        style=discord.TextStyle.paragraph,
        max_length=500,
        required=True,
    )
    mission = discord.ui.TextInput(
        label="How are you changing the world?",
        placeholder="Building a media ecosystem for regenerative builders...",
        style=discord.TextStyle.paragraph,
        max_length=500,
        required=True,
    )
    looking_for = discord.ui.TextInput(
        label="What builders are you looking for?",
        placeholder="Filmmakers, regen ag founders, engineers...",
        style=discord.TextStyle.paragraph,
        max_length=500,
        required=True,
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        age_loc = self.age_location.value.split(",", 1)
        age = age_loc[0].strip() if age_loc else ""
        location = age_loc[1].strip() if len(age_loc) > 1 else ""
        city, country = parse_location(location)
        
        existing = db_get_user(str(interaction.user.id))
        is_backfill = existing and existing.get("is_existing_member", False)
        
        db_upsert_user(str(interaction.user.id), {
            "discord_username": interaction.user.name,
            "display_name": interaction.user.display_name,
            "name": self.name.value,
            "age": age,
            "location": location,
            "city": city,
            "country": country,
            "skills": self.skills.value,
            "mission": self.mission.value,
            "looking_for": self.looking_for.value,
            "profile_completed_at": now_iso(),
            "onboarding_stage": "profile_complete",
        })
        log_event("profile_complete", str(interaction.user.id), {"backfill": is_backfill})
        
        embed = discord.Embed(
            title="⊹",
            description=LINES.get("role_selection_prompt", "Select the tags that fit you."),
            color=HOPAMINE_BLUE,
        )
        view = RoleSelectionView(is_backfill=is_backfill)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


class ProfileButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(
        label="Open profile form",
        style=discord.ButtonStyle.primary,
        emoji="⊹",
        custom_id="open_profile_form",
    )
    async def open_form(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ProfileModal())


# ═══════════════════════════════════════════════════════════════
# ROLE SELECTION
# ═══════════════════════════════════════════════════════════════

SKILL_OPTIONS = [
    discord.SelectOption(label="Builder", description="Engineer, developer, maker", emoji="🛠️"),
    discord.SelectOption(label="Creator", description="Designer, artist, filmmaker", emoji="🎨"),
    discord.SelectOption(label="Writer", description="Journalist, copywriter, researcher", emoji="📝"),
    discord.SelectOption(label="Strategist", description="Consultant, analyst, planner", emoji="📊"),
    discord.SelectOption(label="Grower", description="Ag, ecology, biology", emoji="🌱"),
    discord.SelectOption(label="Academic", description="Researcher, professor, student", emoji="🎓"),
    discord.SelectOption(label="Founder", description="Operator, CEO, entrepreneur", emoji="💼"),
    discord.SelectOption(label="Connector", description="Community builder, networker", emoji="🤝"),
]

MISSION_OPTIONS = [
    discord.SelectOption(label="Climate & Ecology", emoji="🌍"),
    discord.SelectOption(label="Regenerative Ag", emoji="🥕"),
    discord.SelectOption(label="Built Environment", emoji="🏗️"),
    discord.SelectOption(label="Bio & Health", emoji="🧬"),
    discord.SelectOption(label="Frontier Tech", emoji="🤖"),
    discord.SelectOption(label="Education", emoji="🎓"),
    discord.SelectOption(label="Arts & Culture", emoji="🎨"),
    discord.SelectOption(label="Energy", emoji="⚡"),
]


class SkillSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="Select your skills (multiple OK)",
            min_values=1,
            max_values=4,
            options=SKILL_OPTIONS,
            custom_id="skill_select",
        )
    
    async def callback(self, interaction: discord.Interaction):
        db_upsert_user(str(interaction.user.id), {"skill_roles": self.values})
        await interaction.response.send_message(
            f"⊹ Skills registered: {', '.join(self.values)}",
            ephemeral=True,
        )


class MissionSelect(discord.ui.Select):
    def __init__(self, is_backfill: bool = False):
        self.is_backfill = is_backfill
        super().__init__(
            placeholder="Select your missions (multiple OK)",
            min_values=1,
            max_values=3,
            options=MISSION_OPTIONS,
            custom_id="mission_select",
        )
    
    async def callback(self, interaction: discord.Interaction):
        db_upsert_user(str(interaction.user.id), {"mission_roles": self.values})
        
        guild = interaction.guild
        member = interaction.user
        
        rules_role = guild.get_role(ROLE_READ_RULES)
        profile_role = guild.get_role(ROLE_PROFILE_COMPLETE)
        
        if rules_role in member.roles:
            await member.remove_roles(rules_role)
        if profile_role not in member.roles:
            await member.add_roles(profile_role)
        
        await interaction.response.send_message(
            f"⊹ Missions registered: {', '.join(self.values)}\n\nGenerating introduction.",
            ephemeral=True,
        )
        
        await post_introduction(member, is_backfill=self.is_backfill)


class RoleSelectionView(discord.ui.View):
    def __init__(self, is_backfill: bool = False):
        super().__init__(timeout=None)
        self.add_item(SkillSelect())
        self.add_item(MissionSelect(is_backfill=is_backfill))


# ═══════════════════════════════════════════════════════════════
# INTRODUCTION POST
# ═══════════════════════════════════════════════════════════════

async def post_introduction(member: discord.Member, is_backfill: bool = False):
    user = db_get_user(str(member.id))
    if not user:
        return
    
    channel = bot.get_channel(INTRO_CHANNEL_ID)
    if not channel:
        return
    
    title = "⊹ A builder has been registered ⊹" if is_backfill else "⊹ A new builder has arrived ⊹"
    
    embed = discord.Embed(title=title, color=HOPAMINE_BLUE)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(
        name=f"{user.get('name', member.display_name)} • {user.get('location', '—')}",
        value="\u200b",
        inline=False,
    )
    embed.add_field(name="Brings", value=user.get("skills", "—"), inline=False)
    embed.add_field(name="Mission", value=user.get("mission", "—"), inline=False)
    embed.add_field(name="Looking for", value=user.get("looking_for", "—"), inline=False)
    embed.set_footer(text="Say hi 👋")
    
    await channel.send(f"{member.mention}", embed=embed)
    
    guild = member.guild
    builder = guild.get_role(ROLE_HOPAMINE_BUILDER)
    profile = guild.get_role(ROLE_PROFILE_COMPLETE)
    
    if profile in member.roles:
        await member.remove_roles(profile)
    if builder not in member.roles:
        await member.add_roles(builder)
    
    stage = "backfilled" if is_backfill else "complete"
    db_update_stage(str(member.id), stage, onboarding_completed_at=now_iso())
    log_event("onboarding_complete", str(member.id), {"backfill": is_backfill})
    
    await safe_dm(member, LINES.get("fully_onboarded", ""))


# ═══════════════════════════════════════════════════════════════
# MATCHING ALGORITHM
# ═══════════════════════════════════════════════════════════════

def calculate_match_score(a: dict, b: dict) -> dict:
    skills_a = set(a.get("skill_roles") or [])
    skills_b = set(b.get("skill_roles") or [])
    if skills_a and skills_b:
        skill_score = len(skills_a & skills_b) / max(len(skills_a), len(skills_b))
    else:
        skill_score = 0.0
    
    missions_a = set(a.get("mission_roles") or [])
    missions_b = set(b.get("mission_roles") or [])
    if missions_a and missions_b:
        mission_score = len(missions_a & missions_b) / max(len(missions_a), len(missions_b))
    else:
        mission_score = 0.0
    
    city_a, country_a = (a.get("city") or "").lower(), (a.get("country") or "").lower()
    city_b, country_b = (b.get("city") or "").lower(), (b.get("country") or "").lower()
    
    if city_a and city_a == city_b:
        location_score = 1.0
    elif country_a and country_a == country_b:
        location_score = 0.5
    else:
        location_score = 0.0
    
    total = (
        skill_score * WEIGHTS["skills"]
        + mission_score * WEIGHTS["mission"]
        + location_score * WEIGHTS["location"]
    )
    
    return {"skills": skill_score, "mission": mission_score, "location": location_score, "total": total}


def find_top_matches(user_id: str, top_n: int = 3) -> list:
    target = db_get_user(user_id)
    if not target:
        return []
    
    all_users = db_get_all_completed()
    scored = []
    for other in all_users:
        if other.get("user_id") == user_id:
            continue
        scores = calculate_match_score(target, other)
        if scores["total"] > 0:
            scored.append((scores, other))
    
    scored.sort(key=lambda x: x[0]["total"], reverse=True)
    return scored[:top_n]


# ═══════════════════════════════════════════════════════════════
# SLASH COMMANDS
# ═══════════════════════════════════════════════════════════════

zima = app_commands.Group(name="zima", description="Summon Zima")


@zima.command(name="call", description="Find 3 builders aligned with your work")
async def zima_call(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    
    user = db_get_user(str(interaction.user.id))
    if not user or user.get("onboarding_stage") not in ("complete", "backfilled"):
        await interaction.followup.send(
            LINES.get("profile_not_complete", "Complete your profile first via /zima onboard."),
            ephemeral=True,
        )
        return
    
    matches = find_top_matches(str(interaction.user.id), top_n=3)
    
    if not matches:
        await interaction.followup.send(LINES.get("no_matches", ""), ephemeral=True)
        return
    
    embed = discord.Embed(
        title="⊹",
        description=LINES.get("match_intro", "Connections detected."),
        color=HOPAMINE_BLUE,
    )
    
    for scores, other in matches:
        match_pct = int(scores["total"] * 100)
        embed.add_field(
            name=f"{other.get('name', 'Unknown')} • {match_pct}% alignment",
            value=(
                f"**Location**: {other.get('location', '—')}\n"
                f"**Skills**: {(other.get('skills') or '—')[:120]}\n"
                f"**Mission**: {(other.get('mission') or '—')[:120]}\n"
                f"<@{other.get('user_id')}>"
            ),
            inline=False,
        )
        log_match(str(interaction.user.id), other["user_id"], scores)
    
    embed.set_footer(text="Reach out. Build.")
    log_event("match_call", str(interaction.user.id), {"matches_returned": len(matches)})
    await interaction.followup.send(embed=embed, ephemeral=True)


@zima.command(name="onboard", description="Existing members: fill in your profile (one-time)")
async def zima_onboard(interaction: discord.Interaction):
    """Backfill command for existing members."""
    user = db_get_user(str(interaction.user.id))
    
    if user and user.get("onboarding_stage") in ("complete", "backfilled"):
        await interaction.response.send_message(
            LINES.get("already_onboarded", "⊹ Your profile is already complete."),
            ephemeral=True,
        )
        return
    
    if not user:
        db_upsert_user(str(interaction.user.id), {
            "discord_username": interaction.user.name,
            "display_name": interaction.user.display_name,
            "is_existing_member": True,
            "onboarding_stage": "arrived",
            "joined_at": now_iso(),
        })
    else:
        db_upsert_user(str(interaction.user.id), {"is_existing_member": True})
    
    await interaction.response.send_modal(ProfileModal())


@zima.command(name="profile", description="View your profile")
async def zima_profile(interaction: discord.Interaction):
    user = db_get_user(str(interaction.user.id))
    if not user or not user.get("name"):
        await interaction.response.send_message(
            LINES.get("profile_not_complete", "⊹ No profile yet. Run /zima onboard."),
            ephemeral=True,
        )
        return
    
    embed = discord.Embed(title=f"⊹ {user.get('name')}", color=HOPAMINE_BLUE)
    embed.add_field(name="Location", value=user.get("location", "—"), inline=True)
    embed.add_field(name="Age", value=user.get("age", "—"), inline=True)
    embed.add_field(name="Skills", value=user.get("skills", "—"), inline=False)
    embed.add_field(name="Mission", value=user.get("mission", "—"), inline=False)
    embed.add_field(name="Looking for", value=user.get("looking_for", "—"), inline=False)
    
    skill_tags = ", ".join(user.get("skill_roles") or []) or "—"
    mission_tags = ", ".join(user.get("mission_roles") or []) or "—"
    embed.add_field(name="Tags", value=f"{skill_tags} | {mission_tags}", inline=False)
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@zima.command(name="search", description="Find builders by keyword")
@app_commands.describe(keyword="Skill or mission keyword")
async def zima_search(interaction: discord.Interaction, keyword: str):
    await interaction.response.defer(ephemeral=True)
    
    keyword_lower = keyword.lower()
    all_users = db_get_all_completed()
    
    matches = []
    for u in all_users:
        if u.get("user_id") == str(interaction.user.id):
            continue
        searchable = " ".join([
            u.get("skills") or "",
            u.get("mission") or "",
            u.get("background") or "",
            " ".join(u.get("skill_roles") or []),
            " ".join(u.get("mission_roles") or []),
        ]).lower()
        if keyword_lower in searchable:
            matches.append(u)
    
    if not matches:
        await interaction.followup.send(
            LINES.get("search_no_results", "⊹ No match in network."),
            ephemeral=True,
        )
        return
    
    embed = discord.Embed(
        title=f"⊹ Builders matching '{keyword}'",
        description=f"Found {len(matches)} in network:",
        color=HOPAMINE_BLUE,
    )
    
    for u in matches[:5]:
        embed.add_field(
            name=f"{u.get('name')} • {u.get('location', '—')}",
            value=f"{(u.get('mission') or '—')[:120]}\n<@{u.get('user_id')}>",
            inline=False,
        )
    
    await interaction.followup.send(embed=embed, ephemeral=True)


@zima.command(name="manifesto", description="Re-read the Hopamine Manifesto")
async def zima_manifesto(interaction: discord.Interaction):
    text = load_content_file("content/manifesto.md")
    chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
    
    await interaction.response.send_message(
        embed=discord.Embed(
            title="⊹ Manifesto",
            description=chunks[0] if chunks else "—",
            color=HOPAMINE_BLUE,
        ),
        ephemeral=True,
    )
    for chunk in chunks[1:]:
        await interaction.followup.send(
            embed=discord.Embed(description=chunk, color=HOPAMINE_BLUE),
            ephemeral=True,
        )


@zima.command(name="help", description="All Zima commands")
async def zima_help(interaction: discord.Interaction):
    embed = discord.Embed(
        title="⊹ Zima",
        description=LINES.get("help_intro", "I help you find builders and navigate the ecosystem."),
        color=HOPAMINE_BLUE,
    )
    embed.add_field(name="/zima call", value="Find 3 aligned builders", inline=False)
    embed.add_field(name="/zima onboard", value="Existing members: fill your profile", inline=False)
    embed.add_field(name="/zima profile", value="View your profile", inline=False)
    embed.add_field(name="/zima search [keyword]", value="Search by skill or mission", inline=False)
    embed.add_field(name="/zima manifesto", value="Re-read the Manifesto", inline=False)
    embed.set_footer(text="Change the world the way you know how to.")
    await interaction.response.send_message(embed=embed, ephemeral=True)


bot.tree.add_command(zima)


# ═══════════════════════════════════════════════════════════════
# ADMIN COMMAND
# ═══════════════════════════════════════════════════════════════

@bot.tree.command(name="zima_admin", description="Admin diagnostics (admin only)")
@app_commands.default_permissions(administrator=True)
async def zima_admin(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    
    try:
        total = supabase.table("users").select("user_id", count="exact").execute()
        completed = supabase.table("users").select("user_id", count="exact").eq("onboarding_stage", "complete").execute()
        backfilled = supabase.table("users").select("user_id", count="exact").eq("onboarding_stage", "backfilled").execute()
        in_progress = supabase.table("users").select("user_id", count="exact").not_.in_("onboarding_stage", ["complete", "backfilled"]).execute()
        
        embed = discord.Embed(title="⊹ Zima Diagnostics", color=HOPAMINE_BLUE)
        embed.add_field(name="Total Members", value=str(total.count or 0), inline=True)
        embed.add_field(name="Fully Onboarded", value=str(completed.count or 0), inline=True)
        embed.add_field(name="Backfilled", value=str(backfilled.count or 0), inline=True)
        embed.add_field(name="In Progress", value=str(in_progress.count or 0), inline=True)
        
        all_users = supabase.table("users").select("city, country").execute()
        from collections import Counter
        cities = Counter([u.get("city") for u in all_users.data if u.get("city")])
        top_cities = cities.most_common(5)
        embed.add_field(
            name="Top Cities",
            value="\n".join([f"{c}: {n}" for c, n in top_cities]) or "—",
            inline=False,
        )
        
        await interaction.followup.send(embed=embed, ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"✗ Error: {e}", ephemeral=True)


# ═══════════════════════════════════════════════════════════════
# RUN
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    missing = []
    if not DISCORD_TOKEN: missing.append("DISCORD_TOKEN")
    if not SUPABASE_URL: missing.append("SUPABASE_URL")
    if not SUPABASE_KEY: missing.append("SUPABASE_KEY")
    
    if missing:
        print(f"✗ Missing env vars: {', '.join(missing)}")
        exit(1)
    
    print("⊹ Starting Zima...")
    bot.run(DISCORD_TOKEN)
