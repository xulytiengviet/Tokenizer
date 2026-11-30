# Public benchmark / RC4

UTS2025 VietIPA is a 50-row public Northern reference (Apache-2.0). Pin revision 049405b810de2c896f71ad378d7d00a1491f5b45 and record metadata SHA-256. Audio is synthetic gTTS; not scored. The raw codepoint disagreement is exploratory: SEA-G2P notation is not identical to IPA. Do not interpret as PER or claim independence from training data. Duplicate source words remain counted as dataset rows.

Run after native preparation:
```sh
SEA_LOCAL_BUILD=1 python s2s/public_benchmark.py local-deps/sea-assets uts-report.json
```
Windows PowerShell: set `$env:SEA_LOCAL_BUILD='1'` before Python. Optional third argument is local metadata JSONL. CI Linux runs this as an exploratory report, with no accuracy pass threshold. Failed network/download or execution is visible in job logs.

Further references:
- https://github.com/DuckyMomo20012/vietnamese-phonetic-transcript — CC BY-NC-SA 4.0, articulatory table, link only.
- https://github.com/open-dict-data/ipa-dict — vi_N, vi_C, vi_S generated from vPhon; correlated baseline, not gold. Verify data-specific rights.
- https://github.com/v-nhandt21/Viphoneme — vPhon-based comparator, link only; inherited license review needed.

Stable requires independently annotated, licensed, held-out corpus and prespecified mapping/thresholds with reviewer approval (s2s/per_gate.py); these four sources do not automatically fulfill that condition. Also require B27 redistribution authorization and independent security review. A comparative benchmark is not a security audit. No Stable tag or claim until all gates are satisfied.
