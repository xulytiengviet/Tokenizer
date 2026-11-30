// SPDX-License-Identifier: MIT
import { createHash, timingSafeEqual } from 'node:crypto';
export const ALPHABET=' ABCDEFGHIJKLMNOPQRSTUVWXYZ';
export const B27_ALPHABET='abcdefghijklmnopqrstuvwxyz ';
export const SCHEMA='bila.signal.ir/1.0';
export const UPI_REV='1de2886ca46782ec6a5c9f29d0a2a4a6ed5479e6';
export const B27_REV='f2aa2474dfdd962ccc8841c488ec2a643bc20398';
export const LIMIT=65536;
const fail=(m)=>{throw new Error(m)};
const check=(v,m)=>{if(!v)fail(m)};
const sha=b=>createHash('sha256').update(b).digest();
const bytes=s=>{check(typeof s==='string','string required'); const b=Buffer.from(s,'utf8');check(b.toString('utf8')===s,'invalid Unicode scalar');return b};
const utf8=b=>{const s=Buffer.from(b).toString('utf8');check(Buffer.from(s).equals(Buffer.from(b)),'invalid UTF-8');return s};
const exact=(o,keys)=>{check(o!==null&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).sort().join('|')===keys.slice().sort().join('|'),'invalid fields')};
const str=(s,n=LIMIT,empty=false)=>{check(typeof s==='string'&&s.length<=n,'invalid string length');check(bytes(s).length<=n&&(empty||s.trim().length>0),'invalid string length')};
export function pack27(b){check(b instanceof Uint8Array&&b.length<=LIMIT+41,'byte input/limit');return Array.from(b,x=>ALPHABET[Math.floor(x/27)]+ALPHABET[x%27]).join('')}
export function unpack27(s){check(typeof s==='string'&&s.length%2===0&&s.length<=2*(LIMIT+41),'invalid Base27 length');const out=Buffer.alloc(s.length/2);for(let i=0;i<s.length;i+=2){const a=ALPHABET.indexOf(s[i]),b=ALPHABET.indexOf(s[i+1]);check(a>=0&&b>=0&&27*a+b<=255,'invalid Base27 digit');out[i/2]=27*a+b}return out}
export function toTrits(s){check(typeof s==='string'&&s.length<=2*(LIMIT+41),'symbol limit');return Array.from(s,c=>{const n=ALPHABET.indexOf(c);check(n>=0,'invalid symbol');return [Math.floor(n/9)-1,Math.floor(n/3)%3-1,n%3-1]})}
export function fromTrits(a){check(Array.isArray(a)&&a.length<=2*(LIMIT+41),'trit limit');return Array.from(a,t=>{check(Array.isArray(t)&&t.length===3&&[0,1,2].every(i=>Object.hasOwn(t,i)&&[-1,0,1].includes(t[i])),'invalid trit');return ALPHABET[13+9*t[0]+3*t[1]+t[2]]}).join('')}
export function ring108(p,s){check(Number.isInteger(p)&&p>=0&&p<4&&Number.isInteger(s)&&s>=0&&s<27,'ring domain');return (81*p+28*s)%108}
export function unring108(k){check(Number.isInteger(k)&&k>=0&&k<108,'ring domain');return [k%4,k%27]}
// Explicit ordered fields; no floating point or unversioned metadata on wire.
export function validate(ir){
 exact(ir,['schema','language','source','cqn','cvss','phonemes','engine','transport']);
 check(ir.schema===SCHEMA&&ir.language==='vi','unknown schema/language');
 str(ir.source,8192);str(ir.cqn,8192);str(ir.cvss,16384,true);str(ir.phonemes,32768);
 check(ir.cqn===ir.source.normalize('NFC'),'CQN must be NFC of source');
 exact(ir.engine,['id','version','revision','dialect']);
 check(ir.engine.id==='sea-g2p','unknown phoneme engine');
 str(ir.engine.version,128);check(/^[a-f0-9]{40}$/.test(ir.engine.revision)&&ir.engine.revision===UPI_REV,'unknown UPI revision');
 check(ir.engine.dialect==='unspecified','dialect not established by backend');
 check(ir.transport==='upi-space-az/utf8-byte-pair-v1','unknown transport');
 return ir;
}
export function serialize(ir){validate(ir);const {schema,language,source,cqn,cvss,phonemes,engine,transport}=ir;const {id,version,revision,dialect}=engine;const b=bytes(JSON.stringify({schema,language,source,cqn,cvss,phonemes,engine:{id,version,revision,dialect},transport}));check(b.length<=LIMIT,'IR limit');return b}
export function deserialize(b){check(b instanceof Uint8Array&&b.length<=LIMIT,'IR limit');const ir=JSON.parse(utf8(b));check(serialize(ir).equals(Buffer.from(b)),'noncanonical IR');return ir}
export async function compile(source,{phoneticIR,phonemize,version}={}){
 str(source,8192);check(typeof phoneticIR==='function'&&typeof phonemize==='function','real UPI and G2P adapters required');
 const cqn=source.normalize('NFC');
 let calls=0, phones;
 const verified=async text=>{check(++calls===1&&text===cqn,'G2P input mismatch');phones=await phonemize(text);str(phones,32768);return phones};
 const u=await phoneticIR(cqn,{input:'cqn',phonemize:verified,dialect:'unspecified'});
 check(calls===1&&typeof phones==='string'&&u?.phonemes===phones,'G2P output mismatch');
 check(u?.schema==='bila.upi.v1'&&u.cqn===cqn&&u.language==='vi'&&u.transport==='utf8-byte-pair-v1','invalid UPI');
 check(u.base27===pack27(bytes(u.phonemes)),'UPI phoneme transport mismatch');
 const ir={schema:SCHEMA,language:'vi',source,cqn,cvss:u.cvss,phonemes:u.phonemes,engine:{id:'sea-g2p',version,revision:UPI_REV,dialect:'unspecified'},transport:'upi-space-az/utf8-byte-pair-v1'};
 serialize(ir);return ir;
}
// Wire: S2S1 | u8 codec | u32 payload length | SHA256(header + payload) | payload.
// Codec 0 canonical JSON; codec 1 B27N archive. No implicit decoder or fallback.
function checkArchive(p,raw){check(Buffer.isBuffer(p)&&p.length>=41&&p.length<=LIMIT&&p.subarray(0,4).toString()==='B27N'&&p[4]<=9&&p.readUInt32BE(5)<=LIMIT,'invalid B27N');if(raw!==undefined){check(raw instanceof Uint8Array&&raw.length===p.readUInt32BE(5)&&timingSafeEqual(p.subarray(9,41),sha(raw)),'B27N integrity')}}
export function encodeFrame(ir,{b27}={}){const raw=serialize(ir);const p=b27?b27.compress(Buffer.from(raw)):raw;check(Buffer.isBuffer(p)&&p.length<=LIMIT,'payload limit');if(b27)checkArchive(p,raw);const h=Buffer.alloc(9);h.write('S2S1');h[4]=b27?1:0;h.writeUInt32BE(p.length,5);return Buffer.concat([h,sha(Buffer.concat([h,p])),p])}
export function decodeFrame(b,{b27}={}){check(b instanceof Uint8Array&&b.length>=41&&b.length<=LIMIT+41,'frame limit');b=Buffer.from(b);check(b.subarray(0,4).toString()==='S2S1'&&[0,1].includes(b[4]),'frame header');check(b.readUInt32BE(5)===b.length-41,'frame length');const p=b.subarray(41);check(timingSafeEqual(b.subarray(9,41),sha(Buffer.concat([b.subarray(0,9),p]))),'frame integrity');if(b[4]===1){check(b27,'B27 adapter required');checkArchive(p);const raw=b27.decompress(Buffer.from(p));checkArchive(p,raw);return deserialize(raw)}return deserialize(p)}
export function encodeSymbols(ir,options){return pack27(encodeFrame(ir,options))}
export function decodeSymbols(s,options){return decodeFrame(unpack27(s),options)}
// Aligned reference modem: 24 kHz, 480 samples/symbol, 700+50*n Hz.
// Preamble detects wrong format; it does NOT acquire timing from microphone input.
export const MODEM=Object.freeze({sampleRate:24000,samplesPerSymbol:480,maxSymbols:16384,preamble:' Z Z'});
const basis=Array.from({length:27},(_,k)=>Array.from({length:480},(_,i)=>[Math.sin(2*Math.PI*(700+50*k)*i/24000),Math.cos(2*Math.PI*(700+50*k)*i/24000)]));
export function modulate(s){check(typeof s==='string'&&s.length<=MODEM.maxSymbols,'waveform limit');s=MODEM.preamble+s;const a=new Float32Array(s.length*480);for(let j=0;j<s.length;j++){const k=ALPHABET.indexOf(s[j]);check(k>=0,'invalid symbol');for(let i=0;i<480;i++)a[j*480+i]=0.8*basis[k][i][0]}return a}
export function demodulate(a){check(a instanceof Float32Array&&a.length%480===0&&a.length>=4*480&&a.length<=(MODEM.maxSymbols+4)*480,'sample length');let s='';for(let j=0;j<a.length;j+=480){let energy=0;for(let i=0;i<480;i++){const v=a[j+i];check(Number.isFinite(v),'nonfinite sample');energy+=v*v}check(energy>1e-5,'silence');let best=-1,peak=-1,second=-1;for(let k=0;k<27;k++){let I=0,Q=0;for(let i=0;i<480;i++){const [u,v]=basis[k][i];I+=a[j+i]*u;Q+=a[j+i]*v}const e=I*I+Q*Q;if(e>peak){second=peak;peak=e;best=k}else if(e>second)second=e}check(peak>2*second&&peak/(240*energy)>0.35,'uncertain signal');s+=ALPHABET[best]}check(s.startsWith(MODEM.preamble),'preamble');return s.slice(4)}
export function transmit(ir,options){return modulate(encodeSymbols(ir,options))}
export function receive(a,options){return decodeSymbols(demodulate(a),options)}
