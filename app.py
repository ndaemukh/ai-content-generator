from __future__ import annotations

import base64
import json
import sys
from pathlib import Path
from urllib.parse import quote

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_ROOT.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from common.html_ui import (  # noqa: E402
    article_card,
    bullet_list,
    details_block,
    form_input,
    hero,
    inline_pills,
    key_value_list,
    markdownish,
    message,
    metric_grid,
    panel,
    raw_html,
    code_block,
    render_table,
    section,
    select_input,
    serve_app,
    submit_button,
)
from helpers import (  # noqa: E402
    AUDIENCE_PERSONAS,
    CONTENT_PRESETS,
    SAMPLE_BRIEFS,
    build_campaign_pack,
    campaign_export_archive,
    campaign_export_bundle_contents,
    campaign_pack_to_markdown,
    fallback_content,
    load_brand_profiles,
    outline_from_preset,
    profile_payload,
    sample_brief,
    save_brand_profiles,
)


def _sample_values(name: str) -> dict[str, str]:
    sample = sample_brief(name)
    return {
        "topic": sample["topic"],
        "persona_name": sample["persona"],
        "preset_name": sample["preset_name"],
        "keywords": sample["keywords"],
        "brand_voice": sample["brand_voice"],
        "preferred_cta": sample["preferred_cta"],
    }


def render_request(context) -> str:
    selected_sample = context.value("sample_name", next(iter(SAMPLE_BRIEFS), "Launch week"))
    defaults = _sample_values(selected_sample)
    profiles = load_brand_profiles()
    topic = context.value("topic", defaults["topic"])
    persona_name = context.value("persona_name", defaults["persona_name"])
    preset_name = context.value("preset_name", defaults["preset_name"])
    keywords = context.value("keywords", defaults["keywords"])
    brand_voice = context.value("brand_voice", defaults["brand_voice"])
    preferred_cta = context.value("preferred_cta", defaults["preferred_cta"])
    profile_name = context.value("profile_name", "Default Studio")
    action = context.value("action", "generate")

    if context.method == "POST" and action == "save_profile":
        profiles.update(profile_payload(profile_name, brand_voice, preferred_cta))
        save_brand_profiles(profiles)
        profiles = load_brand_profiles()

    outline = outline_from_preset(topic, preset_name, persona_name)
    pack = build_campaign_pack(
        topic=topic,
        persona_name=persona_name,
        preset_name=preset_name,
        brand_voice=brand_voice,
        preferred_cta=preferred_cta,
        keywords=keywords,
        profile_name=profile_name,
    )
    markdown_bundle = campaign_pack_to_markdown(pack)
    export_json = json.dumps(pack, indent=2)
    bundle_contents = campaign_export_bundle_contents(pack)
    archive_data = base64.b64encode(campaign_export_archive(pack)).decode("ascii")
    archive_href = f"data:application/zip;base64,{archive_data}"

    form_html = raw_html(
        f"""
        <form method="post">
          {select_input("sample_name", "Best demo path", list(SAMPLE_BRIEFS), selected_sample)}
          {form_input("topic", "Topic", topic)}
          {select_input("persona_name", "Audience persona", list(AUDIENCE_PERSONAS), persona_name)}
          {select_input("preset_name", "Campaign preset", list(CONTENT_PRESETS), preset_name)}
          {form_input("keywords", "SEO keywords", keywords)}
          {select_input("profile_name", "Brand profile", ["Default Studio", *[name for name in profiles if name != "Default Studio"]], profile_name)}
          {form_input("brand_voice", "Brand voice", brand_voice)}
          {form_input("preferred_cta", "Preferred CTA", preferred_cta)}
          <div class="button-row">
            <button type="submit" name="action" value="generate">Generate campaign pack</button>
            <button type="submit" name="action" value="save_profile" class="secondary">Save brand kit</button>
          </div>
        </form>
        """
    )
    pack_body = metric_grid(
        [
            ("Workflow assets", 10, "Blog, social, email, CTA, taglines, image brief, channel plan, handoff, hooks, ownership"),
            ("Keyword count", len(pack["brief"]["keywords"]), "From the current brief"),
            ("Consistency score", f"{pack['campaign_consistency_score']}/100", "Workflow quality"),
            ("Workflow readiness", f"{pack['workflow_readiness_score']}/100", "Handoff quality"),
            ("Provider draft", "Yes" if pack["provider_used"] else "No", "OpenAI remains optional"),
            ("Export assets", len(pack["export_manifest"]), "Packaged outputs"),
        ]
    )
    pack_body += (
        '<div class="button-row">'
        f'<a class="button-link secondary" download="campaign-pack.md" href="data:text/markdown;charset=utf-8,{quote(markdown_bundle)}">Download markdown pack</a>'
        f'<a class="button-link secondary" download="campaign-pack.json" href="data:application/json;charset=utf-8,{quote(export_json)}">Download JSON pack</a>'
        f'<a class="button-link secondary" download="{quote(str(pack["packaged_bundle_name"]))}" href="{archive_href}">Download packaged handoff zip</a>'
        "</div>"
    )
    pack_body += raw_html('<div class="article-grid">')
    pack_body += article_card("Campaign summary", markdownish(pack["campaign_summary"]), eyebrow="Campaign spine")
    pack_body += article_card("Campaign handoff memo", markdownish(pack["campaign_handoff_memo"]), eyebrow="Team handoff")
    pack_body += article_card("Outline", markdownish(outline), eyebrow="Narrative spine")
    pack_body += article_card("Blog draft", markdownish(pack["blog_draft"]), eyebrow="Long-form draft")
    pack_body += raw_html("</div>")

    outputs_body = raw_html('<div class="article-grid">')
    outputs_body += article_card("LinkedIn post", markdownish(pack["linkedin_post"]), eyebrow="Channel-ready copy")
    outputs_body += article_card("Email draft", markdownish(pack["email_draft"]), eyebrow="Lifecycle send")
    outputs_body += article_card("CTA options", inline_pills(list(pack["ctas"])), eyebrow="Response paths")
    outputs_body += article_card("Taglines", inline_pills(list(pack["taglines"])), eyebrow="Campaign hooks")
    outputs_body += article_card("Image brief", markdownish(pack["image_brief"]), eyebrow="Creative direction")
    outputs_body += article_card(
        "Content calendar hooks",
        bullet_list([f"{item['channel']}: {item['angle']}" for item in pack["calendar_hooks"]]),
        eyebrow="Repurposing plan",
    )
    outputs_body += article_card(
        "Audience variants",
        bullet_list([f"{item['variant']}: {item['angle']}" for item in pack["audience_variants"]]),
        eyebrow="Audience-specific variants",
    )
    outputs_body += article_card(
        "Reuse planning",
        bullet_list([f"{item['asset']}: {item['reuse']}" for item in pack["reuse_plan"]]),
        eyebrow="Workflow reuse",
    )
    outputs_body += article_card(
        "Team handoffs",
        bullet_list([f"{item['owner']} / {item['asset']}: {item['handoff']}" for item in pack["team_handoffs"]]),
        eyebrow="Delivery ownership",
    )
    outputs_body += raw_html("</div>")
    qa_body = key_value_list(
        [
            ("Topic", pack["brief"]["topic"]),
            ("Persona", pack["brief"]["persona"]),
            ("Preset", pack["brief"]["preset"]),
            ("Brand profile", pack["brief"]["profile_name"]),
            ("Keywords", ", ".join(pack["brief"]["keywords"])),
        ]
    )
    qa_body += article_card(
        "Brand kit",
        key_value_list(
            [
                ("Brand voice", pack["brand_kit"]["brand_voice"]),
                ("Preferred CTA", pack["brand_kit"]["preferred_cta"]),
                ("Signature words", ", ".join(pack["brand_kit"]["signature_words"])),
                ("Proof statement", pack["brand_kit"]["proof_statement"]),
            ]
        ),
        eyebrow="Reusable brand system",
    )
    qa_body += article_card(
        "Quality checklist",
        bullet_list([f"{item['item']}: {item['score']}/5 - {item['reason']}" for item in pack["quality_checklist"]]),
        eyebrow="Built-in QA pass",
    )
    qa_body += article_card(
        "Consistency checks",
        bullet_list([f"{item['name']}: {item['status']} - {item['detail']}" for item in pack["consistency_checks"]]),
        eyebrow="Editorial guardrails",
    )
    qa_body += article_card(
        "Editorial signals",
        bullet_list([f"{item['name']}: {item['status']} - {item['detail']}" for item in pack["editorial_signals"]]),
        eyebrow="Quality signals",
        note=pack["provider_alignment_note"],
    )
    qa_body += article_card(
        "Quality scorecard",
        key_value_list([(item["name"], f"{item['score']}/5") for item in pack["quality_signal_summary"]]),
        eyebrow="Portfolio-facing signals",
        note="These scores make the campaign pack feel like a repeatable workflow review, not just a pile of generated copy.",
    )
    qa_body += article_card(
        "Channel delivery plan",
        bullet_list([f"{item['publish_when']} / {item['channel']}: {item['goal']} ({item['handoff']})" for item in pack["channel_plan"]]),
        eyebrow="Reusable workflow",
    )
    qa_body += article_card(
        "Asset dependencies",
        bullet_list([f"{item['asset']}: needs {item['needs']} | checkpoint: {item['checkpoint']}" for item in pack["asset_dependencies"]]),
        eyebrow="Handoff safety",
    )
    qa_body += article_card(
        "Publishing checklist",
        bullet_list(pack["publishing_checklist"]),
        eyebrow="Go-live checklist",
    )
    qa_body += article_card(
        "Export manifest",
        bullet_list([f"{item['asset']}: {item['purpose']} [{item.get('filename', 'n/a')}]" for item in pack["export_manifest"]]),
        eyebrow="Bundle packaging",
    )
    qa_body += article_card(
        "Packaged bundle contents",
        bullet_list([f"{filename}: {len(content)} chars" for filename, content in bundle_contents.items()]),
        eyebrow="Archive preview",
        note="The packaged handoff zip uses the same schema and assets as the local-first browser view.",
    )
    qa_body += article_card(
        "Standalone local draft",
        markdownish(
            fallback_content(
                topic=topic,
                audience=persona_name,
                format_name="Blog post",
                tone=brand_voice,
                keywords=keywords,
                preset_name=preset_name,
            )
        ),
        eyebrow="Local-first fallback",
    )
    qa_body += details_block("Raw payloads", code_block(markdown_bundle) + code_block(export_json))
    sample_gallery = raw_html('<div class="article-grid">')
    for name in list(SAMPLE_BRIEFS)[:4]:
        sample = sample_brief(name)
        sample_gallery += article_card(
            name,
            f"<p><strong>Topic:</strong> {sample['topic']}</p><p><strong>Persona:</strong> {sample['persona']}</p><p><strong>Preset:</strong> {sample['preset_name']}</p>",
            eyebrow="Bundled campaign brief",
        )
    sample_gallery += raw_html("</div>")
    profiles_body = render_table(
        pd.DataFrame(
            [
                {"profile_name": name, "brand_voice": payload.get("brand_voice", ""), "preferred_cta": payload.get("preferred_cta", "")}
                for name, payload in profiles.items()
            ]
        )
    )

    return "".join(
        [
            hero(
                "Generative AI",
                "AI Content Generator",
                "Local-first campaign workflow that turns one brief into a reusable handoff pack across blog, social, email, CTA, taglines, creative direction, and publishing prep.",
                badges=["Campaign builder", "Bundled sample briefs", "Brand kits", "OpenAI optional"],
                note="The default path is intentionally useful without API keys: load a sample brief, generate the pack, review the quality signals and channel plan, then export the full campaign bundle as Markdown or JSON.",
            ),
            raw_html('<div class="split">'),
            panel("Campaign builder", form_html + message("info", f"{CONTENT_PRESETS[preset_name].description} Goal: {CONTENT_PRESETS[preset_name].campaign_goal}")),
            panel("Campaign pack", pack_body),
            raw_html("</div>"),
            section("Sample brief gallery", sample_gallery),
            raw_html('<div class="split">'),
            section("Multi-asset outputs", outputs_body),
            section("Quality + export", qa_body + profiles_body),
            raw_html("</div>"),
        ]
    )


def main() -> None:
    serve_app(title="AI Content Generator", render=render_request, allowed_roots=[ROOT_DIR], default_port=8615)


if __name__ == "__main__":
    main()
