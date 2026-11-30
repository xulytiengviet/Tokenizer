# RC3 verified evidence (2026-11-30)

Linux run 46349285865 job 141618817741: native B27 test/build and SEA-G2P C ABI + UPI + B27N integration succeeded. 14 cases, six distinct tone outputs. Schema gate passed. OSV blocked the job: 52 crate queries, crossbeam-epoch 0.9.18 (RUSTSEC-2026-0204, patched >=0.9.20), memmap2 0.9.10 (RUSTSEC-2026-0186, patched >=0.9.11, unsoundness advisory). Both found in SEA source graph; actual reachability not assessed. No ignore or waiver. Do not deploy original binary to production before reviewed rebuild and rescan.

Artifact 15346005098 SHA-256 845c9b2ada440571ed859a49599fba895e0d3f5026d429e9064ea1b3957e7eb7; B27 lock SHA-256 72247c5fe0b98ffa598b5771640f836d74f10f5735be5361d702302c49a4d781. The exact generated lock is now committed for cross-platform locked builds. 55 CycloneDX components in source inventory; independent binary SBOM and review remain pending. GitHub macOS 14 retired 2026-11-02; runner moved to macOS 15.

Evidence: https://github.com/xulytiengviet/Tokenizer/actions/runs/46349285865/artifacts/15346005098

Security remediation: build the pinned upstream SEA source with the fixed transitive versions, retain the new Cargo.lock and artifact digests, compare the phoneme outputs against baseline and independently annotated corpus, and rerun OSV. No claim that patched code already passed.

Cross-platform baseline (run 46349404970): native SEA smoke, native B27 tests/build, 14-case integrated transport passed on Linux, Windows and macOS 15 ARM64; each security scan failed and the aggregate gate failed. New patched-source CI builds exact upstream revision with crossbeam-epoch 0.9.20 and memmap2 0.9.11, stores candidate lock and artifact hashes, reruns all tests and OSV. The local build manifest only attests consistency within the trusted CI workspace, not signed provenance. Original upstream release path retained for research comparison only; do not use in production until cleared. New patched source lock requires review and freeze. No security exception.
