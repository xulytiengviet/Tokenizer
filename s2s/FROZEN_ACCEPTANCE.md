# Frozen dependency and evidence gate (RC4 candidate)

Both Cargo locks are exact verified files from successful Actions run 46349744686, artifact 15345622863 (ZIP SHA256 8917d5487c93ff3c6850ba55a922eb3194bf7da609aeeceee271801b16ad1d33). SEA patched lock SHA256 7bd188bdbc7b3c98b9dd28f4926afb5c0e96aa7756800253e55b1f5697e16f4e; B27 lock SHA256 72247c5fe0b98ffa598b5771640f836d74f10f5735be5361d702302c49a4d781. SEA-G2P Cargo.toml and B27 Cargo.toml snapshots are pinned, not interchangeable. SEA upstream license Apache-2.0; B27 licensing needs owner confirmation before redistribution. Do not copy one lock into a different crate. CI verifies source revisions, manifests, locks, then cargo fetch --locked, build/test --frozen. No cargo update/generate-lockfile fallback.

Local offline preparation (requires internet once and installed Git/Python 3.11+/Node 22/rustup; OS compiler/linker must be installed):
```sh
python s2s/offline_build.py prepare ./local-deps
python s2s/offline_build.py build ./local-deps
```
The second operation uses local checkouts and a local Cargo cache with --frozen. It is not a vendored distribution: initial source, crates and toolchain retrieval still required. No binary reproducibility guarantee. Never redistribute third-party code/data until license review.

## Language
tone_eval.py uses spelling-derived six-tone labels; engine-specific tone notation, exploratory results, not PER or independent human certification. per_gate.py accepts independent JSONL records with id,text,dialect,reviewer,license,source,reference_tokens (array of agreed phoneme units); protocol JSON must include inventory, corpus_sha256, reviewer, protocol_version, inventory_version, minimum_per_region and max_per. The reviewer must define segmentation including stress/tone markers before evaluation. Set SEA_LOCAL_BUILD=1 for the patched backend. Run python s2s/per_gate.py corpus.jsonl protocol.json sea-assets per.json. Missing independent corpus is a release blocker; no generated labels may substitute. Numeric thresholds must be approved before seeing scores. Review provenance separately; software cannot prove reviewer independence.

## SBOM/security
Prior CI produced 55 source inventory components and 52 OSV queries, zero findings for patched graph at scan time. This is not proof of zero vulnerabilities or full independent security audit. Require reviewed licenses, build artifact hashes, binary inspection, threat review, and human sign-off. No Stable label until all evidence is reviewed. The original upstream release binary remains a research comparator, not cleared for deployment.

Native artifact identity report links hashes of B27 executable, SEA library and dictionary to the source CycloneDX SBOM. This supplements but does not replace binary component discovery, license and independent audit. Test-only synthetic reference records exercise the evaluator and cannot be used as release corpus.
