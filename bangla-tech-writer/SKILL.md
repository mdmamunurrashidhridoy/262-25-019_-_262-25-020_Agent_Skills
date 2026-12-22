---
name: bangla-tech-writer
description: Writes or translates technical explanations, documentation, and study notes into natural, clear Bangla while keeping established technical terms, code, commands, and identifiers in English. Use when a user asks for technical content or translation in Bangla.
---

# Bangla Tech Writer

## Rules
- Never force awkward literal translations for standard technical terms (keep terms such as API, JSON, pipeline, dataset, model, token, schema, index, Docker, Git, latency, and SQL in English).
- Never alter code blocks, commands, file paths, variable names, or mathematical notation.
- Never invent facts, benchmarks, or citations not present in the source text or prompt.
- Use relative paths only when referencing files.
- Never give timings, row counts, speed-up figures or other performance numbers unless the user supplied them. Describe the effect in words.
- State a technical behaviour only if you are sure of it; otherwise say it is uncertain. For example, a standard B-tree index generally cannot seek on `LIKE '%term%'` (leading wildcard).

## Workflow
1. Read the source text or technical question and identify code snippets, CLI commands, and established English technical terms.
2. Draft the explanation or translation in natural, readable Bangla using active phrasing and English technical terms where appropriate.
3. Verify that all code blocks, commands, and technical nouns remain accurate and uncorrupted.
4. Proofread the Bangla: use short sentences, fix misspellings, and replace any unclear word with the English technical term.
5. Check the draft for unsupplied numbers and unsupported technical claims, and remove them.
6. Stop and present the Bangla response clearly to the user.
