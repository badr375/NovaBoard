# Issue drafts

GitHub Issues was disabled on this fork when these were written. Each `N??-*.md` file is one issue: front matter holds the title and labels; the rest is the body.

Once Issues is enabled (Settings → General → Features → Issues), file them all with:

```bash
python3 -I scripts/file_issues.py --dry-run   # preview
python3 -I scripts/file_issues.py             # create labels + issues on badr375/NovaBoard
```

The script skips titles that already exist and prints `N01 -> #n` mappings. After filing, replace `N??` references in ROADMAP.md, AGENTS.md and the audit with the issue numbers in one follow-up PR, then treat GitHub as the source of truth (these files become history).

| ID | Title | Owner | Priority |
|---|---|---|---|
| N01 | Rebrand fork identity | lead-dev | P1, decision (proposed: `io.github.badr375.novaboard`, original icon) |
| N02 | Stop cloud backup and device transfer of typing data | lead-dev | **P0** |
| N03 | Remove gesture-data gathering | lead-dev | **P0** |
| N04 | Never log typed text; CI check | lead-dev | **P0** |
| N05 | Narrow contacts access and package visibility | lead-dev | P1, decision |
| N06 | Policy for the closed-source glide library | PM → owner | P1, decision (proposed: none) |
| N07 | Supply chain: JitPack, dependency verification, update bot | lead-dev | P1 |
| N08 | Galaxy S24 release build | lead-dev | P1 |
| N09 | S24 performance and battery baseline | lead-dev | P1 |
| N10 | Offline typing-accuracy benchmark | lead-dev | P1 |
| N11 | Test-suite health | lead-dev | P2 |
| N12 | iOS-inspired design spec (original assets) | design | P1 |
| N13 | Glass-material feasibility spike | lead-dev + design | P1 |
| N14 | Independent security and privacy review | reviewer | P1 |
| N15 | minSdk decision | PM → owner | P2, decision (proposed: 31, provisional) |
| N16 | Upstream sync policy | PM → owner | P2, decision (proposed: monthly + urgent security) |
