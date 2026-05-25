from helpers import build_campaign_pack, campaign_export_archive, campaign_export_bundle_contents, campaign_pack_to_markdown, load_brand_profiles


def test_build_campaign_pack_returns_full_asset_set():
    pack = build_campaign_pack(
        topic="Local-first AI launch workflows",
        persona_name="Engineering Leader",
        preset_name="Launch update",
        brand_voice="Calm and precise",
        preferred_cta="Review the launch plan",
        keywords="ai launch, portfolio workflow, release quality",
        profile_name="Default Studio",
    )

    assert pack["brief"]["topic"] == "Local-first AI launch workflows"
    assert pack["blog_draft"]
    assert pack["linkedin_post"]
    assert len(pack["ctas"]) >= 2
    assert len(pack["quality_checklist"]) >= 3
    assert pack["campaign_summary"]
    assert pack["brand_kit"]["brand_voice"]
    assert len(pack["audience_variants"]) >= 3
    assert len(pack["channel_plan"]) >= 3
    assert len(pack["consistency_checks"]) >= 3
    assert len(pack["publishing_checklist"]) >= 3
    assert pack["campaign_consistency_score"] > 0
    assert len(pack["editorial_signals"]) >= 4
    assert len(pack["quality_signal_summary"]) >= 4
    assert len(pack["reuse_plan"]) >= 3
    assert len(pack["asset_dependencies"]) >= 3
    assert len(pack["team_handoffs"]) >= 3
    assert pack["campaign_handoff_memo"]
    assert len(pack["export_manifest"]) >= 3
    assert pack["workflow_readiness_score"] > 0
    assert pack["packaged_bundle_name"].endswith(".zip")


def test_campaign_markdown_contains_export_sections():
    pack = build_campaign_pack(
        topic="Portfolio-ready marketing systems",
        persona_name="Growth Lead",
        preset_name="Thought leadership",
        brand_voice="Direct and commercially grounded",
        preferred_cta="Download the messaging brief",
        keywords="marketing systems, ai portfolio, campaign design",
        profile_name="Default Studio",
    )
    markdown = campaign_pack_to_markdown(pack)
    assert "# Campaign Pack" in markdown
    assert "## LinkedIn Post" in markdown
    assert "## Quality Checklist" in markdown
    assert "## Brand Kit" in markdown
    assert "## Publishing Checklist" in markdown
    assert "## Editorial Signals" in markdown
    assert "## Quality Signal Summary" in markdown
    assert "## Channel Delivery Plan" in markdown
    assert "## Asset Dependencies" in markdown
    assert "## Team Handoffs" in markdown
    assert "## Campaign Handoff Memo" in markdown
    assert "## Export Manifest" in markdown


def test_brand_profiles_store_is_available():
    profiles = load_brand_profiles()
    assert "Default Studio" in profiles


def test_campaign_export_bundle_and_archive_are_available():
    pack = build_campaign_pack(
        topic="Reusable campaign bundles",
        persona_name="Growth Lead",
        preset_name="Campaign sprint",
        brand_voice="Direct and useful",
        preferred_cta="Review the campaign pack",
        keywords="campaign workflow, export bundle, reusable content",
        profile_name="Default Studio",
    )
    bundle = campaign_export_bundle_contents(pack)
    archive = campaign_export_archive(pack)
    assert "campaign-pack.md" in bundle
    assert "manifest.json" in bundle
    assert archive[:2] == b"PK"
