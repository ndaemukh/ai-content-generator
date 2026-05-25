# AI Content Generator

## Problem

Turn one content brief into a reusable local-first campaign pack that is useful before any provider-backed copy generation is enabled.

## Data

- A topic, audience persona, brand voice, CTA, and keywords.
- A reusable preset such as launch update, thought leadership, case study, customer proof, or sales enablement.
- Optional saved brand kits and bundled sample briefs.

## Run

```powershell
pip install -r requirements.txt
python projects/ai-content-generator/app.py
```

Set `OPENAI_API_KEY` for provider-backed drafts. The default local mode builds structured content without external services.

## Results

- Ships reusable prompt presets for common content workflows, including campaign-sprint, customer-proof, sales-enablement, product-education, and partner-enablement paths.
- Saves reusable brand profiles and bundled sample briefs for zero-empty-state demos.
- Generates a full campaign pack: campaign summary, handoff memo, outline, blog draft, LinkedIn post, email draft, CTA options, taglines, audience variants, channel delivery plan, image brief, consistency checks, and publishing checklist.
- Adds editorial signals, quality scorecards, reuse planning, asset dependencies, team handoffs, and an explicit export manifest so the workflow feels reusable instead of one-off.
- The best default demo path is to load a bundled sample brief, generate the pack, review the handoff memo plus channel plan, and then export the packaged handoff zip.
- Exports Markdown, a structured JSON bundle, and a packaged zip manifest that keeps the local-first structure aligned to the provider-backed output schema.

## Limitations

- The local path is template-based rather than model-generated prose.
- The saved profile store is intentionally lightweight and file-based.
- Publishing integrations are not included, so the pack stops at a ship-ready handoff bundle rather than direct publishing.

## Demo Asset

![AI Content Generator demo asset](data/research/demo-card.svg)
