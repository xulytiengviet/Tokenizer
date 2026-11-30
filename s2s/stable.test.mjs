import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import * as c from './core.mjs';
const hash=b=>createHash('sha256').update(b).digest();
const source='ma má mà mả mã mạ';
const ir={schema:c.SCHEMA,language:'vi',source,cqn:source,cvss:'fixture',phonemes:'m1 m2 m3 m4 m5 m6',engine:{id:'sea-g2p',version:'fixture',revision:c.UPI_REV,dialect:'unspecified'},transport:'upi-space-az/utf8-byte-pair-v1'};
const upi=(cqn,phonemes)=>({schema:'bila.upi.v1',language:'vi',cqn,cvss:'fixture',phonemes,transport:'utf8-byte-pair-v1',base27:c.pack27(Buffer.from(phonemes))});
// B27N mode 0 store fixture: independent format vector, not native compressor evidence.
function archive(raw){const h=Buffer.alloc(41);h.write('B27N');h.writeUInt32BE(raw.length,5);hash(raw).copy(h,9);return Buffer.concat([h,raw])}
const store={compress:archive,decompress:b=>b.subarray(41)};
test('S01 frozen S2S1 golden frame',()=>assert.equal(hash(c.encodeFrame(ir)).toString('hex'),'9d2271d04b1ed8359e333855aea47d52386a49b75e633672e03748d85c420fad'));
test('S02 reject sparse trits',()=>{assert.throws(()=>c.fromTrits(Array(1)));const a=[0,,0];a.x=0;assert.throws(()=>c.fromTrits([a]))});
test('S03 reject skipped G2P',async()=>assert.rejects(c.compile(source,{version:'fixture',phonemize:async()=>ir.phonemes,phoneticIR:async s=>upi(s,ir.phonemes)}),/G2P output/));
test('S04 reject changed G2P input/output',async()=>{const phonemize=async()=>ir.phonemes;await assert.rejects(c.compile(source,{version:'fixture',phonemize,phoneticIR:async(s,o)=>upi(s,await o.phonemize('wrong'))}));await assert.rejects(c.compile(source,{version:'fixture',phonemize,phoneticIR:async(s,o)=>{await o.phonemize(s);return upi(s,'changed')}}))});
test('S05 valid store B27N interoperability',()=>assert.deepEqual(c.decodeFrame(c.encodeFrame(ir,{b27:store}),{b27:store}),ir));
test('S06 reject lying or mutating compressor',()=>{assert.throws(()=>c.encodeFrame(ir,{b27:{compress:()=>Buffer.from('bad')}}));assert.throws(()=>c.encodeFrame(ir,{b27:{compress:b=>{b[0]^=1;return archive(b)}}}))});
test('S07 reject lying or mutating decompressor',()=>{const f=c.encodeFrame(ir,{b27:store});assert.throws(()=>c.decodeFrame(f,{b27:{decompress:()=>c.serialize({...ir,phonemes:'changed'})}}));assert.throws(()=>c.decodeFrame(f,{b27:{decompress:b=>{b[9]^=1;return b.subarray(41,-1)}}}))});
test('S08 Unicode and tone data fuzz 1000 deterministic cases',()=>{let seed=20261130;const chars=Array.from('aăâáàảãạêôơưđŋɯˈː2ɜ😀\r\n\u0301\uFEFF');for(let i=0;i<1000;i++){let s='a';for(let j=0;j<20;j++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;s+=chars[seed%chars.length]}const x={...ir,source:s,cqn:s.normalize('NFC'),phonemes:s};assert.deepEqual(c.decodeSymbols(c.encodeSymbols(x)),x)}});
test('S09 canonical parser rejects duplicate fields and bad scalar UTF-8',()=>{const b=c.serialize(ir);assert.throws(()=>c.deserialize(Buffer.from(b.toString().replace('"language":"vi"','"language":"vi","language":"vi"'))));assert.throws(()=>c.deserialize(Buffer.from([0xff])));assert.throws(()=>c.serialize({...ir,source:'a'.repeat(8193)}))});
test('S10 six distinct tone payloads remain distinct, no inference',()=>{const data=['ma','má','mà','mả','mã','mạ'].map((s,i)=>({...ir,source:s,cqn:s,phonemes:'fixture-tone-'+i}));const restored=data.map(x=>c.decodeSymbols(c.encodeSymbols(x)));assert.deepEqual(restored,data);assert.equal(new Set(restored.map(x=>x.phonemes)).size,6)});
