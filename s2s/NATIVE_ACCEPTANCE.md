# Native acceptance RC3 — not yet Stable

Use actual upstream SEA-G2P v0.11.0 C ABI from pnnbao97/sea-g2p (Apache-2.0). The native library and dictionary are locked to publisher asset SHA-256; no fallback to fake phonemes. The annotated release tag resolves to the pinned source commit. Three supported OS/architecture pairs: Linux x86_64, Windows x86_64, macOS arm64. Other platforms fail closed. Only original source and opaque engine output are claimed lossless; no inference of dialect. Engine.version = 0.11.0+capi1 identifies this backend; S2S1 remains unchanged and engine.revision continues to identify the UPI revision. See upstream.lock.json for actual SEA revision and hashes. No native binary redistributed here.

## Run
Python 3.11+ (CI 3.12), Node 22, Rust 1.85.1 candidate toolchain. Provision verified native release assets:
```sh
python s2s/sea_native.py provision sea-assets
python s2s/native_gate_test.py
```
Set SEA_ASSETS, UPI_DIR (pinned upstream checkout), B27_EXE (absolute or relative path to pinned native build), then node s2s/integration.mjs. Source inputs are UTF-8 over stdin, not shell arguments. Reject NUL at C ABI boundary. Version query loads and verifies the real library. Each test includes exact engine output, raw and native B27 transport, six-tone distinction, and one aligned waveform. No human accuracy assertion from these tests.

## Dependency lock / SBOM / security
SEA release asset hash lock is committed; SEA source has upstream Cargo.lock. B27 has no upstream Cargo.lock and no LICENSE file located at pinned tree. CI generates a candidate B27.Cargo.lock as evidence, then tests/builds locked. Review and commit the actual candidate to s2s/locks/B27.Cargo.lock before Stable; do not silently regenerate for release. CI generates CycloneDX 1.5 source inventory and queries OSV for resolved registry crates; findings/network errors block the CI gate. This is not a binary SBOM, not a Python transitive dependency lock, and not an independent security audit. Pin all release build dependencies, verify upstream data/redistribution rights and artifact provenance, review OSV findings and conduct separate security review. GitHub Actions pinned to inspected commit SHAs and read-only contents permissions.

## Independent linguistic review
No independent corpus was supplied. The evaluator accepts externally annotated JSONL rows with id,text,reference,dialect (north/central/south),reviewer,license,source. Reference must be produced independently and use the same documented notation, not output of SEA-G2P. Run python s2s/linguistic_eval.py corpus.jsonl sea-assets report.json. Report exact match, Unicode codepoint error and whitespace-token error by dialect. Neither is PER; a reviewed phoneme inventory, segmentation, PER, tone confusion and independent sign-off are still required. No fake labels or auto-generated ground truth. Proposed review: at least 1000 licensed held-out utterances across three regions, include six-tone contrast, consonants, vowels, codas, code switching, orthographic variants and numbers. Reviewers set target thresholds before scoring.

## Release condition
Native integration + schema CI is an engineering gate only. Require actual successful runs on all three platforms, reviewed dependency lock, full SBOM/security report, license review and independent linguistic sign-off before tagging Stable. Reference modem remains aligned synthetic PCM only; physical channel acceptance is separate. No external certification claimed.

## Evidence update
See [RC3 verified evidence](RC3_EVIDENCE.md). B27 now uses the exact committed CI-generated lock, with no regeneration fallback. Review and license gates remain.
