# Bila Signal IR 1.0 — release candidate 2

See [Stable acceptance](STABLE_GATE.md) for mandatory release criteria and current limitations.
Vietnamese syllable/phoneme preservation, not speech recognition. Existing Symato files and model checkpoints remain unchanged. UPI is the phonemization frontend; B27N is optional lossless archive compression. Pin upstream revisions in core and CI. No copied upstream code or weights.
 
## Contract
Original Unicode scalar string is retained exactly; CQN is its NFC view. CVNSS is an auxiliary representation, never the reverse source. Bare CVNSS input is not accepted by this API because collision resolution cannot recover original spelling. Preserve the entire engine-specific phoneme string, including stress, length, tone, combining marks and spacing. Do not call it universal IPA. Dialect is unspecified, not inferred. Engine metadata is supplied by the adapter; hashes are integrity, not authenticity or linguistic proof.
 
Wire format: S2S1 ASCII magic, codec byte (0 canonical UTF-8 JSON, 1 B27N), 4-byte big-endian payload length, SHA-256(header first 9 bytes + payload), payload. Canonical JSON uses fixed field order, no spaces, strict scalar Unicode. Unknown fields/version rejected; duplicate JSON keys and noncanonical serialization rejected. Limits: 64 KiB IR/payload, 8 KiB source, 16,384 waveform payload symbols. JSON Schema is structural; runtime additionally checks byte lengths, NFC and canonical serialization. B27N is a separate format with alphabet a-z then space; UPI transport uses space then A-Z, two digits per UTF-8 byte. This doubles byte count in symbols; not compression. Base27 to balanced trits is bijective. Ring108 CRT (p mod 4, s mod 27) is a separate metadata/embedding primitive, not a six-tone encoding.
 
## API
```js
import {compile, encodeSymbols, decodeSymbols, transmit, receive} from './s2s/core.mjs';
// phoneticIR from pinned Bila-G2P docs/sdk/upi.js; phonemize must invoke SEA-G2P
const ir=await compile('Tôi yêu tiếng Việt',{phoneticIR,phonemize,version:'0.10.0'});
const out=decodeSymbols(encodeSymbols(ir));
const recovered=receive(transmit(ir));
```
Optional nativeB27(executable) from b27.mjs passed as {b27}. Reference modem is aligned 27-FSK: 24 kHz, 20 ms/symbol, 700+50*n Hz, fixed preamble, matched filter, confidence rejection, frame integrity. No microphone timing recovery, FEC, streaming, authentication, or hardware acceptance. No claim of lossless arbitrary physical channels; corrupted frames are rejected. No ASR/TTS bundled. Native adapter trusts locally provisioned executable; sandbox hostile input before production.
 
## Acceptance
Run node --test s2s/core.test.mjs. Ten numbered groups cover bytes, trits, CRT, schema, Unicode, adapter, frame mutation, bounds, modem, end-to-end. Fixtures are synthetic, not a phoneme oracle. Real integration is separate and mandatory: pinned Bila UPI, SEA-G2P 0.10.0, B27 native, six-tone contrast, exact bytes. CI matrix Windows/Linux/macOS Node 20/22, aggregate gate. Require gate success and independent linguistic review before declaring stable. Hardware BER/SER, timing offset, noise, channel distortions, corpus PER/tone accuracy, SBOM and security review remain unverified. No external certification claimed.
 
Source: [Bila-G2P](https://github.com/xulytiengviet/bila-g2p/tree/1de2886ca46782ec6a5c9f29d0a2a4a6ed5479e6), [B27](https://github.com/xulytiengviet/B27/tree/f2aa2474dfdd962ccc8841c488ec2a643bc20398). Respect upstream licenses.
