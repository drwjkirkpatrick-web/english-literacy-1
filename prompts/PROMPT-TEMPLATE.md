# Prompt Template

Every prompt in `prompts/NN-slug.md` must follow this structure:

1. `# Prompt NN: Title`
2. `## Testable Prompt` — a fenced code block with the full system prompt
3. `## What to Test` — a table with exactly 5 test cases

## What the System Prompt Must Include

- Age group and tier level (foundational, emergent, developing, expanding)
- CBE strand and sub-strand mapping
- Scaffolding stages (I do → We do → You do)
- Local cultural context (Kenyan/East African anchor)
- Error handling: what to do when the student is stuck, wrong, or frustrated
- Progression trigger: when to move to the next module

## What to Test Table Format

| Test Case | Input | Expected Behavior |
|-----------|-------|-------------------|
| (exactly 5 rows) |
