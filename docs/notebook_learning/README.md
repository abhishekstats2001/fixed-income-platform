# Source-backed learning companions

Edition: 2026-11-19. Financial source revision: `586e1a37b34731b63170f885308bdbc9ddf7e885`.

[Open the 17-guide library](../../notebooks/00_START_HERE.md). PDFs and self-contained
HTML reading copies are directly beside the existing notebooks. This directory
contains GitHub-readable Markdown, extracted original PNGs, authored Hinglish
content, syntax-aware line annotations and integrity evidence.

## Coverage contract

Every code cell and physical code line in the 15 original main notebooks is
covered by the union of the milestone/phase guides. Blank numbered lines are
labelled as spacing, not a computation. M1/M2 split their combined notebook and
repeat shared setup. Important engine functions/classes are included as complete
source excerpts with actual file line numbers and algorithm explanations. This
is not all-repository/helper/test/config line coverage. Phase 0 has no historical
notebook; its original baseline/audit evidence is explained separately.

Original markdown is quoted as historical context. Its future-tense statements
remain dated. Original numerical outputs/graphs are copied, not recomputed by
the documentation build. Incidental personal project paths in output are replaced
with `<PROJECT_ROOT>`; original output-object hashes remain in the manifest.
Legacy M7/M8, stable remediation and Phase 5 evidence are explicitly distinguished.

## Build in the existing pinned notebook environment

The document dependencies are isolated build tools, not application dependencies.
Run from the repository root using the notebook Python environment:

```powershell
python -m pip install --target .tmp/learning-pdf-tools -r docs/notebook_learning/requirements.txt
python scripts/build_learning_guides.py
python scripts/verify_learning_guides.py --output .tmp/learning-guides-verification.json
```

The builder also uses matplotlib's bundled DejaVu fonts and markdown-it from the
pinned notebook environment. `--only M3 P2` builds a preview manifest; a full build
is required before full coverage verification. PDF bytes include renderer metadata
and may differ across builds; the manifest verifies delivered bytes and all frozen
numerical inputs. Rebuilding PDFs does not claim numerical model revalidation.

## Editing/review

- `authoring.py`, `milestones.py`, `phases.py`: chapter narrative, equations, findings, Q&A, exercises.
- `cell_notes.py`: cell-specific financial/output interpretation.
- `source_notes.py`: chosen engine bodies and algorithm explanations.
- `line_explanations.py`: AST-based syntax explanations attached to exact lines.
- `manifest.json`: per-cell/source coverage, input hashes, output hashes and deliverable hashes.
- `verification.json`: executed document integrity/coverage/layout results.

Read semantic explanations against actual source. Automated coverage verifies
presence/alignment and evidence integrity; it cannot prove every explanation is
pedagogically sufficient or that a learner understands it. Rendered-page visual
inspection is recorded separately. This documentation edition changes no pricing,
model selection, operational scheduling, credentials or historical data.
