---
name: sigma-rule-writer
description: Drafts and validates Sigma detection rules. Use when asked to write or check a Sigma rule.
---
# Sigma rule writer

1. Describe the behavior in one sentence and name the log source (product, service).
2. Draft the rule as YAML: title, id (UUID), status: experimental, description,
   logsource (e.g. product: linux, service: auth), detection (selection + condition),
   falsepositives, level, tags.
3. Save it to rules/<slug>.yml.
4. Validate: uv run --with pyyaml python .claude/skills/sigma-rule-writer/scripts/validate_sigma.py rules/<slug>.yml
5. Fix every reported problem and re-run until it prints OK.

Rules:
- Detection logic must come from observed evidence in the logs.
- List realistic false positives. Never claim coverage you have not tested.
