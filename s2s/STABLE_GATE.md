# Stable acceptance — Bila Signal IR 1.0 RC2

Status: release candidate. Scope: software IR and aligned reference modem, not a certified physical communication system. No stable tag until required checks pass and independent review is recorded.

## Normative preservation
S2S1 wire remains unchanged. Source Unicode scalar string, NFC CQN, CVNSS auxiliary form and exact engine phoneme sequence remain distinct. A received phoneme sequence is not inferred from canonical CVNSS. Homophones are not reversible without original source. Transport integrity is not origin authentication, linguistic correctness or protection against an adversary able to recompute SHA-256.

New guards: reject sparse trits, preflight string length, require one G2P callback on the exact CQN and compare the returned phoneme string, validate B27N header and inner digest independently of adapter, isolate adapter inputs by copying. Adapters are trusted executable code, not a security sandbox. Engine metadata is not cryptographic attestation. The reference modem requires aligned samples; no acquisition, error correction or hardware certification.

## Release gates
1. Twenty Node tests: 10 original and 10 hardening checks, including 1,000 seeded Unicode round trips.
2. Independent Python Draft 2020-12 schema validation and identical SHA-256 wire vector. Schema is structural; runtime adds byte limits, NFC and canonical JSON.
3. Real upstream integration: pinned UPI and B27 revisions, SEA-G2P 0.10.0, six-tone contrast, native compression and reference waveform. Fixtures are not an independent linguistic oracle.
4. Linux, Windows and macOS Node 20/22 matrix; aggregate gate must pass.
5. Independent linguistic review on licensed held-out multi-dialect corpus, report PER and tone confusion; separate physical channel tests (SER, BER, synchronization, noise, clipping).
6. Dependency lock and security review, SBOM and attribution before a stable release. B27 pinned source lacks Cargo.lock: CI generates a lock then builds locked; this fixes the missing-lock build precondition but does not establish cross-run reproducibility. Freeze and audit lock before stable.

Local checks:
```sh
node --test s2s/core.test.mjs s2s/stable.test.mjs
python -m pip install jsonschema==4.23.0
python s2s/schema_gate.py
```

Golden frame SHA-256: 9d2271d04b1ed8359e333855aea47d52386a49b75e633672e03748d85c420fad. Fixture is synthetic and cannot demonstrate pronunciation accuracy.

Prior CI runs 46347485867 and 46347559331 reported failure with no jobs returned; root cause not established. Do not treat this revision as certified or merge solely on local checks.

## RC3 native integration and open release blockers
See [Native acceptance RC3](NATIVE_ACCEPTANCE.md). This supersedes the RC2 native integration setup; earlier evidence applies only to earlier commits.
