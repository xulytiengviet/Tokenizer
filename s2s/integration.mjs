import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {compile,encodeSymbols,decodeSymbols,transmit,receive} from './core.mjs';
import {nativeB27} from './b27.mjs';
const {phoneticIR}=await import(pathToFileURL(resolve(process.env.UPI_DIR,'docs/sdk/upi.js')).href);
const b27=nativeB27(process.env.B27_EXE);
const phonemize=async text=>execFileSync(process.env.PYTHON||'python',['-c','import sys; from sea_g2p import SEAPipeline; sys.stdout.buffer.write(SEAPipeline(lang="vi").run(sys.argv[1]).encode("utf-8"))',text],{encoding:'utf8',timeout:30000});
const version=execFileSync(process.env.PYTHON||'python',['-c','import importlib.metadata as m; print(m.version("sea-g2p"))'],{encoding:'utf8'}).trim();
assert.equal(version,'0.10.0');
const tones=[];
for(const source of ['ma','má','mà','mả','mã','mạ','hoà','hòa','kỹ','kĩ','Tôi yêu tiếng Việt','Giá 3,5 triệu đồng']){
 const ir=await compile(source,{phoneticIR,phonemize,version});
 assert.equal(ir.phonemes,await phonemize(source.normalize('NFC')));
 assert.deepEqual(decodeSymbols(encodeSymbols(ir,{b27}),{b27}),ir);
 assert.throws(()=>decodeSymbols(encodeSymbols(ir,{b27})));
 if(source==='Tôi yêu tiếng Việt')assert.deepEqual(receive(transmit(ir,{b27}),{b27}),ir);
 if(tones.length<6)tones.push(ir.phonemes);
}
assert.equal(new Set(tones).size,6,'six-way tone distinction in selected backend');
console.log('Real SEA-G2P + pinned Bila UPI + B27N integration PASS');
