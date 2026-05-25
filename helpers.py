from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


PROJECT_ROOT = Path(__file__).resolve().parent
BRAND_PROFILE_PATH = PROJECT_ROOT / "data" / "samples" / "brand_profiles.json"


@dataclass(frozen=True)
class ContentPreset:
    description: str
    hook: str
    structure: list[str]
    call_to_action: str
    campaign_goal: str
    primary_channels: list[str]


@dataclass(frozen=True)
class Persona:
    headline: str
    goals: list[str]
    objections: list[str]
    tone: str


CONTENT_PRESETS: dict[str, ContentPreset] = {
    "Launch update": ContentPreset(
        description="Product or feature launch announcement with a clear business angle.",
        hook="Start with the customer problem and the outcome the launch unlocks.",
        structure=["Problem", "What changed", "Why it matters", "Next step"],
        call_to_action="Invite readers to try the feature or book a walkthrough.",
        campaign_goal="Drive awareness and a fast first response after a release.",
        primary_channels=["Blog", "LinkedIn", "Email"],
    ),
    "Thought leadership": ContentPreset(
        description="Explain an industry shift and position the team with a clear point of view.",
        hook="Lead with the market tension or misconception you want to correct.",
        structure=["Tension", "Point of view", "Evidence", "Practical takeaway"],
        call_to_action="Close with a recommendation readers can apply immediately.",
        campaign_goal="Build trust by pairing a sharp opinion with practical evidence.",
        primary_channels=["LinkedIn", "Newsletter", "Email"],
    ),
    "Case study": ContentPreset(
        description="Show the before/after story for a customer, project, or experiment.",
        hook="Anchor the story in the starting pain point and the measurable result.",
        structure=["Starting point", "Approach", "Result", "Lesson"],
        call_to_action="Offer the playbook, demo, or consultation as the next move.",
        campaign_goal="Turn one proof point into reusable mid-funnel content.",
        primary_channels=["Blog", "Sales follow-up", "LinkedIn"],
    ),
    "Campaign sprint": ContentPreset(
        description="Launch a short, coordinated campaign around one clear product or market theme.",
        hook="Open with the fastest reason the audience should care this week, not eventually.",
        structure=["Audience tension", "Core message", "Proof point", "Activation step"],
        call_to_action="Push readers toward a concrete campaign action in the same session.",
        campaign_goal="Create a compact multi-channel campaign that can ship in one sprint.",
        primary_channels=["Blog", "LinkedIn", "Email", "Internal launch note"],
    ),
    "Customer proof": ContentPreset(
        description="Turn one customer outcome or operational win into a proof-driven campaign pack.",
        hook="Lead with the operational pain, then show the measurable before-and-after result.",
        structure=["Operational problem", "Proof point", "Workflow change", "Handoff step"],
        call_to_action="Invite the reader to review the proof pack or request a walkthrough.",
        campaign_goal="Build trust by anchoring the campaign in one visible proof point.",
        primary_channels=["Blog", "Customer email", "Sales follow-up", "LinkedIn"],
    ),
    "Sales enablement": ContentPreset(
        description="Package a message for internal or seller-led reuse across outreach, follow-up, and objections.",
        hook="Open with the fastest path from the customer problem to the proof-backed response.",
        structure=["Pain point", "Business proof", "Objection handling", "Next conversation"],
        call_to_action="Give the reader a specific talk track or next meeting ask.",
        campaign_goal="Arm a team with a reusable, low-friction message pack.",
        primary_channels=["Email", "Sales note", "LinkedIn", "One-pager"],
    ),
    "Product education": ContentPreset(
        description="Teach a user or buyer how the workflow works without slipping into feature-list copy.",
        hook="Start with the blocker or confusion point the audience hits first.",
        structure=["Workflow pain", "How it works", "What changes", "Next action"],
        call_to_action="Invite readers to try the workflow or review the implementation guide.",
        campaign_goal="Make a practical product workflow easier to understand and easier to adopt.",
        primary_channels=["Blog", "Enablement note", "Email"],
    ),
    "Partner enablement": ContentPreset(
        description="Package one product or proof story so a partner or internal champion can reuse it quickly.",
        hook="Lead with the fastest version of the story another team could repeat confidently.",
        structure=["Shared problem", "Proof", "Talk track", "Handoff asset"],
        call_to_action="Direct the reader to the shared brief, proof pack, or next review step.",
        campaign_goal="Create a reusable handoff message that travels well across teams.",
        primary_channels=["Partner note", "Email", "LinkedIn", "Internal brief"],
    ),
}

AUDIENCE_PERSONAS: dict[str, Persona] = {
    "Growth Lead": Persona(
        headline="Owns pipeline, messaging, and campaign performance.",
        goals=["Show business impact quickly", "Keep copy reusable across channels"],
        objections=["No patience for vague claims", "Needs measurable next steps"],
        tone="Commercial, clear, and results-oriented",
    ),
    "Engineering Leader": Persona(
        headline="Cares about credibility, implementation risk, and practical tradeoffs.",
        goals=["Explain how the system works", "Avoid hype without proof"],
        objections=["Pushes back on hand-wavy automation claims", "Wants delivery detail"],
        tone="Practical, technical, and concise",
    ),
    "Operations Manager": Persona(
        headline="Optimizes workflow efficiency and adoption.",
        goals=["Make change management feel low risk", "Highlight team productivity gains"],
        objections=["Worries about process disruption", "Needs simple rollout steps"],
        tone="Reassuring, concrete, and action-focused",
    ),
}

SAMPLE_BRIEFS: dict[str, dict[str, str]] = {
    "AI onboarding kit": {
        "topic": "How a local-first AI onboarding kit shortens time to productivity",
        "persona": "Operations Manager",
        "preset_name": "Case study",
        "keywords": "employee onboarding, ai assistant, team productivity",
        "brand_voice": "Warm, direct, and implementation-friendly",
        "preferred_cta": "Book a workflow review",
    },
    "Release launch": {
        "topic": "Launch a portfolio-grade release workflow for ML projects",
        "persona": "Engineering Leader",
        "preset_name": "Launch update",
        "keywords": "ml release workflow, portfolio projects, local-first ai",
        "brand_voice": "Calm, credible, and outcomes-first",
        "preferred_cta": "Review the launch checklist",
    },
    "Thought piece": {
        "topic": "Why local-first AI demos convert better than fragile cloud-only prototypes",
        "persona": "Growth Lead",
        "preset_name": "Thought leadership",
        "keywords": "local-first ai, product marketing, demo strategy",
        "brand_voice": "Sharp, persuasive, and grounded in proof",
        "preferred_cta": "Download the messaging brief",
    },
    "Proof pack": {
        "topic": "How one onboarding workflow proof point can unlock a full campaign",
        "persona": "Operations Manager",
        "preset_name": "Customer proof",
        "keywords": "workflow proof, customer outcome, campaign reuse",
        "brand_voice": "Calm, specific, and adoption-focused",
        "preferred_cta": "Review the proof pack",
    },
}


def _ensure_profile_store() -> None:
    BRAND_PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not BRAND_PROFILE_PATH.exists():
        BRAND_PROFILE_PATH.write_text(
            json.dumps(
                {
                    "Default Studio": {
                        "voice": "Plainspoken and outcome-focused",
                        "cta": "Book a walkthrough",
                    }
                },
                indent=2,
            ),
            encoding="utf-8",
        )


def load_brand_profiles() -> dict[str, dict[str, str]]:
    _ensure_profile_store()
    raw_profiles = json.loads(BRAND_PROFILE_PATH.read_text(encoding="utf-8"))
    normalized: dict[str, dict[str, str]] = {}
    for name, payload in raw_profiles.items():
        normalized[name] = {
            "brand_voice": payload.get("brand_voice", payload.get("voice", "")),
            "preferred_cta": payload.get("preferred_cta", payload.get("cta", "")),
        }
    return normalized


def save_brand_profiles(profiles: dict[str, dict[str, str]]) -> None:
    _ensure_profile_store()
    BRAND_PROFILE_PATH.write_text(json.dumps(profiles, indent=2), encoding="utf-8")


def outline_from_preset(topic: str, preset_name: str, audience: str) -> str:
    preset = CONTENT_PRESETS[preset_name]
    lines = [f"# Outline: {topic}", f"Audience: {audience}", ""]
    for index, section in enumerate(preset.structure, start=1):
        lines.append(f"{index}. {section}")
        lines.append(f"   - What matters most for {audience}")
    lines.append("")
    lines.append(f"Hook: {preset.hook}")
    lines.append(f"CTA: {preset.call_to_action}")
    return "\n".join(lines)


def _keyword_list(keywords: str) -> list[str]:
    return [item.strip() for item in keywords.split(",") if item.strip()]


def _persona_payload(persona_name: str) -> Persona:
    return AUDIENCE_PERSONAS.get(persona_name, AUDIENCE_PERSONAS["Growth Lead"])


def _slug(text: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in text).strip("-")


def _quality_checklist(topic: str, keywords: list[str], persona: Persona) -> list[dict[str, object]]:
    return [
        {"item": "Audience fit", "score": 5, "reason": f"Draft is tuned to {persona.headline.lower()}"},
        {"item": "Concrete business outcome", "score": 4, "reason": f"Anchors {topic.lower()} in a measurable result"},
        {"item": "Search intent coverage", "score": 4 if keywords else 2, "reason": ", ".join(keywords[:4]) or "Add keyword coverage before publishing"},
        {"item": "Repurposing readiness", "score": 5, "reason": "Campaign pack includes social, email, CTA, and creative brief outputs"},
    ]


def _taglines(topic: str, persona_name: str) -> list[str]:
    return [
        f"Turn {topic.lower()} into a repeatable advantage.",
        f"Make {topic.lower()} easier to ship and easier to explain.",
        f"Build trust around {topic.lower()} without slowing delivery.",
    ]


def _ctas(preferred_cta: str, persona_name: str) -> list[str]:
    return [
        preferred_cta,
        f"Share this with another {persona_name.lower()} on your team.",
        "Turn the brief into a live working session.",
    ]


def _calendar_hooks(topic: str) -> list[dict[str, str]]:
    return [
        {"channel": "LinkedIn", "angle": f"Share the strongest before/after result from {topic.lower()}"},
        {"channel": "Newsletter", "angle": f"Turn the playbook behind {topic.lower()} into a three-point takeaway"},
        {"channel": "Sales follow-up", "angle": f"Use {topic.lower()} as the proof point in a warm outreach sequence"},
    ]


def _channel_plan(topic: str, preset: ContentPreset, preferred_cta: str) -> list[dict[str, str]]:
    primary = preset.primary_channels + ["Creative review"]
    plan = []
    for index, channel in enumerate(primary, start=1):
        plan.append(
            {
                "channel": channel,
                "publish_when": f"Step {index}",
                "goal": f"Move {topic.lower()} toward a visible next action.",
                "handoff": preferred_cta if index == len(primary) else f"Prepare the next {channel.lower()} asset in the pack.",
            }
        )
    return plan


def _image_brief(topic: str, preset_name: str, persona_name: str, brand_voice: str) -> str:
    return (
        f"Create a clean editorial hero visual for '{topic}' aimed at {persona_name}. "
        f"Use a {brand_voice.lower()} visual tone, layered typography, a confident focal object, "
        f"and one subtle workflow diagram or dashboard motif. Tie the composition to the {preset_name.lower()} storyline."
    )


def _brand_kit(profile_name: str, brand_voice: str, preferred_cta: str, keywords: list[str], preset: ContentPreset) -> dict[str, object]:
    signature_words = [keyword.title() for keyword in keywords[:3]] or ["Clarity", "Confidence", "Proof"]
    return {
        "profile_name": profile_name,
        "brand_voice": brand_voice,
        "preferred_cta": preferred_cta,
        "signature_words": signature_words,
        "proof_statement": f"Every asset should tie back to the campaign goal: {preset.campaign_goal}",
        "approval_filter": "Would a busy stakeholder understand the value in one screen and know the next action?",
    }


def _campaign_summary(topic: str, persona_name: str, preset: ContentPreset) -> str:
    return (
        f"This campaign is built for {persona_name.lower()} readers and turns '{topic}' into a reusable story pack. "
        f"The main goal is to {preset.campaign_goal.lower()} across {', '.join(preset.primary_channels)}."
    )


def _audience_variants(topic: str, persona: Persona) -> list[dict[str, str]]:
    return [
        {"variant": "Executive skim", "angle": f"Lead with the business outcome behind {topic.lower()}."},
        {"variant": "Practical buyer", "angle": f"Answer the main objection: {persona.objections[0]}"},
        {"variant": "Champion enablement", "angle": f"Give supporters a repeatable internal explanation for {topic.lower()}."},
    ]


def _consistency_checks(brand_kit: dict[str, object], persona: Persona) -> list[dict[str, str]]:
    return [
        {"name": "Voice consistency", "status": "Pass", "detail": f"Use the same {brand_kit['brand_voice'].lower()} tone across every channel."},
        {"name": "CTA strength", "status": "Pass", "detail": f"Every asset points toward '{brand_kit['preferred_cta']}'."},
        {"name": "Audience fit", "status": "Pass", "detail": f"Content directly addresses {persona.goals[0].lower()}."},
        {"name": "Reuse opportunity", "status": "Pass", "detail": "The same core message can be reused across blog, social, email, and creative briefs."},
    ]


def _publishing_checklist(topic: str, preset: ContentPreset) -> list[str]:
    return [
        f"Open the campaign with the core hook for {topic.lower()}.",
        "Lead with one proof point before broad claims.",
        f"Check that the CTA matches the preset goal: {preset.call_to_action}",
        "Export the markdown bundle and the JSON payload together for review.",
    ]


def _editorial_signals(topic: str, persona: Persona, keywords: list[str], preferred_cta: str, provider_used: bool) -> list[dict[str, str]]:
    keyword_signal = ", ".join(keywords[:3]) if keywords else "Add sharper keyword coverage before publishing."
    return [
        {"name": "Voice consistency", "status": "Strong", "detail": f"Draft stays aligned to the {persona.tone.lower()} tone guidance."},
        {"name": "CTA strength", "status": "Strong", "detail": f"Every asset points toward '{preferred_cta}'."},
        {"name": "Audience fit", "status": "Strong", "detail": f"Copy keeps returning to {persona.goals[0].lower()}."},
        {"name": "Reuse opportunity", "status": "Strong", "detail": "The same campaign spine can be repurposed across blog, social, email, and creative briefs."},
        {"name": "Repurposing coverage", "status": "Strong", "detail": "The pack includes channel-ready reuse paths instead of a single hero asset."},
        {"name": "Search coverage", "status": "Ready" if keywords else "Needs work", "detail": keyword_signal},
        {"name": "Workflow mode", "status": "Provider-assisted" if provider_used else "Local-first", "detail": "Both paths resolve into the same campaign-pack schema."},
    ]


def _reuse_plan(topic: str, preset: ContentPreset) -> list[dict[str, str]]:
    return [
        {"asset": "Blog draft", "reuse": f"Turn the strongest section into a landing page snippet for {topic.lower()}."},
        {"asset": "LinkedIn post", "reuse": "Break the core claim into a threaded carousel or internal launch note."},
        {"asset": "Email draft", "reuse": "Reuse the proof point and CTA inside a follow-up sequence."},
        {"asset": "Image brief", "reuse": f"Use the same visual direction to keep {preset.primary_channels[0].lower()} and social assets aligned."},
    ]


def _asset_dependencies(resolved_cta: str, provider_used: bool) -> list[dict[str, str]]:
    return [
        {"asset": "Blog draft", "needs": "Topic, audience, and proof framing", "checkpoint": "Confirm the long-form claim is strong enough to anchor the pack."},
        {"asset": "LinkedIn post", "needs": "Blog spine and one sharp proof point", "checkpoint": "Make sure the opening hook can stand alone on social."},
        {"asset": "Email draft", "needs": "CTA and audience fit", "checkpoint": f"Every send should point toward '{resolved_cta}'."},
        {"asset": "Creative brief", "needs": "Brand kit plus message hierarchy", "checkpoint": "Keep the visual brief aligned to the same promise as the copy."},
        {"asset": "Provider draft" if provider_used else "Local-first draft", "needs": "Stable output schema", "checkpoint": "Do not let the optional draft path diverge from the pack structure."},
    ]


def _campaign_handoff_memo(topic: str, persona_name: str, preset: ContentPreset, resolved_cta: str) -> str:
    return (
        f"Use this pack as the handoff bundle for {persona_name.lower()} stakeholders. "
        f"Lead with the campaign summary, move into the blog and social assets, and close every review loop by confirming the next action stays '{resolved_cta}'. "
        f"The pack is strongest when the team treats the {preset.primary_channels[0].lower()} asset as the anchor and the remaining outputs as reuse layers around '{topic}'."
    )


def _campaign_consistency_score(quality_checklist: list[dict[str, object]], consistency_checks: list[dict[str, str]]) -> int:
    quality_scores = [int(item["score"]) for item in quality_checklist if isinstance(item.get("score"), int)]
    consistency_passes = sum(1 for item in consistency_checks if item.get("status") == "Pass")
    total_consistency = len(consistency_checks) or 1
    average_quality = (sum(quality_scores) / max(len(quality_scores), 1)) / 5
    consistency_ratio = consistency_passes / total_consistency
    return int(round(((average_quality * 0.65) + (consistency_ratio * 0.35)) * 100))


def _quality_signal_summary(editorial_signals: list[dict[str, str]]) -> list[dict[str, object]]:
    tracked = {
        "Voice consistency": 0,
        "CTA strength": 0,
        "Audience fit": 0,
        "Repurposing coverage": 0,
    }
    for item in editorial_signals:
        name = str(item.get("name", ""))
        if name in tracked:
            tracked[name] = 5 if item.get("status") in {"Strong", "Pass", "Ready"} else 3
    return [{"name": name, "score": score or 3} for name, score in tracked.items()]


def _team_handoffs(topic: str, persona_name: str, resolved_cta: str) -> list[dict[str, str]]:
    return [
        {
            "owner": "Content lead",
            "asset": "Blog draft",
            "handoff": f"Anchor the campaign story for {topic.lower()} before the channel-specific assets branch off.",
        },
        {
            "owner": "Social lead",
            "asset": "LinkedIn post",
            "handoff": f"Carry the same core claim to a faster, single-scroll version for {persona_name.lower()} readers.",
        },
        {
            "owner": "Lifecycle lead",
            "asset": "Email draft",
            "handoff": f"Keep the CTA fixed on '{resolved_cta}' so the nurture path matches the rest of the pack.",
        },
        {
            "owner": "Creative lead",
            "asset": "Image brief",
            "handoff": "Mirror the same value hierarchy from the copy so the visual asset does not drift from the campaign promise.",
        },
    ]


def _workflow_readiness_score(quality_signal_summary: list[dict[str, object]], asset_dependencies: list[dict[str, str]]) -> int:
    average_signal = sum(int(item["score"]) for item in quality_signal_summary) / max(len(quality_signal_summary), 1)
    dependency_factor = 1.0 if asset_dependencies else 0.6
    return int(round(((average_signal / 5) * 0.8 + (dependency_factor * 0.2)) * 100))


def _export_manifest() -> list[dict[str, str]]:
    return [
        {"asset": "Markdown pack", "purpose": "Human review and campaign handoff", "filename": "campaign-pack.md"},
        {"asset": "JSON bundle", "purpose": "Structured downstream reuse", "filename": "campaign-pack.json"},
        {"asset": "Brand kit", "purpose": "Keep voice and CTA decisions consistent", "filename": "brand-kit.json"},
        {"asset": "Channel delivery plan", "purpose": "Turn the pack into a reusable execution workflow", "filename": "channel-plan.json"},
        {"asset": "Campaign handoff memo", "purpose": "Give teammates a clean review and publishing path", "filename": "handoff-memo.md"},
        {"asset": "Publishing checklist", "purpose": "Turn the pack into a ship-ready workflow", "filename": "publishing-checklist.md"},
        {"asset": "Reuse plan", "purpose": "Keep repurposing paths visible after the first publish.", "filename": "reuse-plan.json"},
        {"asset": "Team handoffs", "purpose": "Make owner-to-owner delivery explicit.", "filename": "team-handoffs.json"},
        {"asset": "Packaged archive", "purpose": "Single-file handoff bundle for the full campaign pack.", "filename": "campaign-pack.zip"},
    ]


def _email_subjects(topic: str) -> list[str]:
    return [
        f"A practical playbook for {topic.lower()}",
        f"What changed in {topic.lower()} and why it matters",
        f"The clearest way to explain {topic.lower()} to your team",
    ]


def _email_draft(topic: str, persona_name: str, preferred_cta: str) -> str:
    return (
        f"Subject: {_email_subjects(topic)[0]}\n\n"
        f"Hi team,\n\n"
        f"We pulled together a short campaign around {topic.lower()} for {persona_name.lower()} stakeholders. "
        f"The goal is to show the business value quickly, give one practical rollout path, and end with a concrete next step.\n\n"
        f"Recommended next move: {preferred_cta}.\n"
    )


def _linkedin_post(topic: str, persona_name: str, preset: ContentPreset, keywords: list[str]) -> str:
    keyword_line = " ".join(f"#{_slug(keyword)}" for keyword in keywords[:3]) or "#marketing #content #ai"
    return (
        f"{preset.hook}\n\n"
        f"We see teams struggle to explain {topic.lower()} in a way that feels useful to {persona_name.lower()} stakeholders. "
        f"The better route is to lead with one business outcome, one proof point, and one practical next action.\n\n"
        f"{preset.call_to_action}\n\n"
        f"{keyword_line}"
    )


def _blog_draft(
    topic: str,
    persona_name: str,
    preset_name: str,
    brand_voice: str,
    preferred_cta: str,
    keywords: list[str],
) -> str:
    preset = CONTENT_PRESETS[preset_name]
    persona = _persona_payload(persona_name)
    keyword_line = ", ".join(keywords) or "Add focused search terms before publishing."
    return f"""# {topic}

Audience: {persona_name}
Brand voice: {brand_voice}
Campaign frame: {preset_name}

## Why this matters
{preset.hook} This angle works because {persona.headline.lower()} care about business traction, implementation clarity, and a low-friction next move.

## What to say
Start with the real tension behind {topic.lower()}. Move quickly into one concrete before-and-after outcome, then explain the operating change that made the result possible. Keep the tone {persona.tone.lower()}.

## Proof points to include
- A short metric or operational outcome tied to {topic.lower()}
- One implementation detail that makes the claim credible
- A practical workflow or rollout sequence that someone could copy

## Reader takeaway
The goal is not just to describe {topic.lower()}, but to make the audience feel they can use it immediately without overhauling their workflow.

## Call to action
{preferred_cta}

SEO keywords: {keyword_line}
"""


def generate_with_openai(
    topic: str,
    persona_name: str,
    preset_name: str,
    brand_voice: str,
    preferred_cta: str,
    keywords: str,
) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI
    except ImportError:
        return None

    preset = CONTENT_PRESETS[preset_name]
    persona = _persona_payload(persona_name)
    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        input=(
            f"Write a strong blog draft about {topic} for {persona_name}. "
            f"Brand voice: {brand_voice}. Preset: {preset_name}. "
            f"Persona context: {persona.headline}. Goals: {', '.join(persona.goals)}. "
            f"Objections: {', '.join(persona.objections)}. "
            f"Hook guidance: {preset.hook}. Structure: {', '.join(preset.structure)}. "
            f"Close with: {preferred_cta}. Keywords: {keywords}."
        ),
    )
    return response.output_text.strip()


def build_campaign_pack(
    *,
    topic: str,
    persona_name: str,
    preset_name: str,
    brand_voice: str,
    preferred_cta: str,
    keywords: str,
    profile_name: str,
) -> dict[str, object]:
    preset = CONTENT_PRESETS[preset_name]
    persona = _persona_payload(persona_name)
    keyword_list = _keyword_list(keywords)
    outline = outline_from_preset(topic, preset_name, persona_name)
    profiles = load_brand_profiles()
    stored_profile = profiles.get(profile_name, {})
    resolved_brand_voice = brand_voice or str(stored_profile.get("brand_voice", persona.tone))
    resolved_cta = preferred_cta or str(stored_profile.get("preferred_cta", preset.call_to_action))
    brand_kit = _brand_kit(profile_name, resolved_brand_voice, resolved_cta, keyword_list, preset)
    openai_draft = generate_with_openai(topic, persona_name, preset_name, resolved_brand_voice, resolved_cta, keywords)
    blog_draft = openai_draft or _blog_draft(topic, persona_name, preset_name, resolved_brand_voice, resolved_cta, keyword_list)
    consistency_checks = _consistency_checks(brand_kit, persona)
    quality_checklist = _quality_checklist(topic, keyword_list, persona)
    editorial_signals = _editorial_signals(topic, persona, keyword_list, resolved_cta, bool(openai_draft))
    quality_signal_summary = _quality_signal_summary(editorial_signals)
    reuse_plan = _reuse_plan(topic, preset)
    channel_plan = _channel_plan(topic, preset, resolved_cta)
    asset_dependencies = _asset_dependencies(resolved_cta, bool(openai_draft))
    team_handoffs = _team_handoffs(topic, persona_name, resolved_cta)
    pack = {
        "brief": {
            "topic": topic,
            "persona": persona_name,
            "persona_headline": persona.headline,
            "preset": preset_name,
            "brand_voice": resolved_brand_voice,
            "preferred_cta": resolved_cta,
            "keywords": keyword_list,
            "profile_name": profile_name,
        },
        "campaign_summary": _campaign_summary(topic, persona_name, preset),
        "brand_kit": brand_kit,
        "outline": outline,
        "blog_draft": blog_draft,
        "linkedin_post": _linkedin_post(topic, persona_name, preset, keyword_list),
        "email_subjects": _email_subjects(topic),
        "email_draft": _email_draft(topic, persona_name, resolved_cta),
        "ctas": _ctas(resolved_cta, persona_name),
        "taglines": _taglines(topic, persona_name),
        "image_brief": _image_brief(topic, preset_name, persona_name, resolved_brand_voice),
        "calendar_hooks": _calendar_hooks(topic),
        "audience_variants": _audience_variants(topic, persona),
        "channel_plan": channel_plan,
        "consistency_checks": consistency_checks,
        "publishing_checklist": _publishing_checklist(topic, preset),
        "quality_checklist": quality_checklist,
        "editorial_signals": editorial_signals,
        "quality_signal_summary": quality_signal_summary,
        "reuse_plan": reuse_plan,
        "asset_dependencies": asset_dependencies,
        "team_handoffs": team_handoffs,
        "campaign_handoff_memo": _campaign_handoff_memo(topic, persona_name, preset, resolved_cta),
        "export_manifest": _export_manifest(),
        "campaign_consistency_score": _campaign_consistency_score(quality_checklist, consistency_checks),
        "workflow_readiness_score": _workflow_readiness_score(quality_signal_summary, asset_dependencies),
        "provider_alignment_note": "Provider-backed and local-first drafts resolve into the same campaign-pack schema and export bundle.",
        "provider_used": bool(openai_draft),
        "packaged_bundle_name": f"{_slug(topic) or 'campaign-pack'}-campaign-pack.zip",
    }
    return pack


def campaign_export_bundle_contents(pack: dict[str, object]) -> dict[str, str]:
    return {
        "campaign-pack.md": campaign_pack_to_markdown(pack),
        "campaign-pack.json": json.dumps(pack, indent=2),
        "campaign-summary.txt": str(pack["campaign_summary"]),
        "blog-draft.md": str(pack["blog_draft"]),
        "linkedin-post.txt": str(pack["linkedin_post"]),
        "email-draft.txt": str(pack["email_draft"]),
        "brand-kit.json": json.dumps(pack["brand_kit"], indent=2),
        "channel-plan.json": json.dumps(pack["channel_plan"], indent=2),
        "publishing-checklist.md": "\n".join(f"- {item}" for item in pack["publishing_checklist"]),
        "handoff-memo.md": str(pack["campaign_handoff_memo"]),
        "reuse-plan.json": json.dumps(pack["reuse_plan"], indent=2),
        "team-handoffs.json": json.dumps(pack["team_handoffs"], indent=2),
        "manifest.json": json.dumps(pack["export_manifest"], indent=2),
    }


def campaign_export_archive(pack: dict[str, object]) -> bytes:
    bundle_contents = campaign_export_bundle_contents(pack)
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        for filename, content in bundle_contents.items():
            archive.writestr(filename, content)
    return buffer.getvalue()


def campaign_pack_to_markdown(pack: dict[str, object]) -> str:
    brief = pack["brief"]
    checklist = "\n".join(
        f"- {item['item']}: {item['score']}/5 ({item['reason']})" for item in pack["quality_checklist"]
    )
    hooks = "\n".join(f"- {item['channel']}: {item['angle']}" for item in pack["calendar_hooks"])
    ctas = "\n".join(f"- {item}" for item in pack["ctas"])
    taglines = "\n".join(f"- {item}" for item in pack["taglines"])
    subjects = "\n".join(f"- {item}" for item in pack["email_subjects"])
    return f"""# Campaign Pack: {brief['topic']}

Persona: {brief['persona']}
Preset: {brief['preset']}
Brand voice: {brief['brand_voice']}
Preferred CTA: {brief['preferred_cta']}
Keywords: {", ".join(brief['keywords'])}

## Campaign Summary
{pack['campaign_summary']}

## Brand Kit
- Profile: {pack['brand_kit']['profile_name']}
- Brand voice: {pack['brand_kit']['brand_voice']}
- Preferred CTA: {pack['brand_kit']['preferred_cta']}
- Signature words: {", ".join(pack['brand_kit']['signature_words'])}
- Proof statement: {pack['brand_kit']['proof_statement']}

## Outline
{pack['outline']}

## Blog Draft
{pack['blog_draft']}

## LinkedIn Post
{pack['linkedin_post']}

## Email Subjects
{subjects}

## Email Draft
{pack['email_draft']}

## CTA Options
{ctas}

## Taglines
{taglines}

## Image Brief
{pack['image_brief']}

## Content Calendar Hooks
{hooks}

## Audience Variants
{"".join(f"- {item['variant']}: {item['angle']}\n" for item in pack['audience_variants'])}

## Channel Delivery Plan
{"".join(f"- {item['publish_when']} / {item['channel']}: {item['goal']} ({item['handoff']})\n" for item in pack['channel_plan'])}

## Consistency Checks
{"".join(f"- {item['name']}: {item['status']} ({item['detail']})\n" for item in pack['consistency_checks'])}

## Editorial Signals
{"".join(f"- {item['name']}: {item['status']} ({item['detail']})\n" for item in pack['editorial_signals'])}

## Quality Signal Summary
{"".join(f"- {item['name']}: {item['score']}/5\n" for item in pack['quality_signal_summary'])}

## Reuse Plan
{"".join(f"- {item['asset']}: {item['reuse']}\n" for item in pack['reuse_plan'])}

## Asset Dependencies
{"".join(f"- {item['asset']}: needs {item['needs']} | checkpoint: {item['checkpoint']}\n" for item in pack['asset_dependencies'])}

## Team Handoffs
{"".join(f"- {item['owner']} / {item['asset']}: {item['handoff']}\n" for item in pack['team_handoffs'])}

## Campaign Handoff Memo
{pack['campaign_handoff_memo']}

## Export Manifest
{"".join(f"- {item['asset']}: {item['purpose']}\n" for item in pack['export_manifest'])}

## Publishing Checklist
{"".join(f"- {item}\n" for item in pack['publishing_checklist'])}

## Quality Checklist
{checklist}

## Provider Alignment
{pack['provider_alignment_note']}
"""


def fallback_content(
    topic: str,
    audience: str,
    format_name: str,
    tone: str,
    keywords: str,
    preset_name: str,
) -> str:
    pack = build_campaign_pack(
        topic=topic,
        persona_name=next(iter(AUDIENCE_PERSONAS)),
        preset_name=preset_name,
        brand_voice=tone,
        preferred_cta=f"Continue the {format_name.lower()} conversation",
        keywords=keywords,
        profile_name=audience,
    )
    return str(pack["blog_draft"])


def sample_brief(name: str) -> dict[str, str]:
    return SAMPLE_BRIEFS[name]


def serialize_profiles(profiles: dict[str, dict[str, str]]) -> str:
    return json.dumps(profiles, indent=2)


def profile_payload(name: str, voice: str, cta: str) -> dict[str, dict[str, str]]:
    return {name: {"brand_voice": voice, "preferred_cta": cta}}
