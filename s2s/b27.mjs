// SPDX-License-Identifier: MIT
import { mkdtempSync,writeFileSync,readFileSync,rmSync,statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join,resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { LIMIT } from './core.mjs';
const digest=b=>createHash('sha256').update(b).digest();
function header(b){if(!Buffer.isBuffer(b)||b.length<41||b.length>LIMIT||b.subarray(0,4).toString()!=='B27N'||b[4]>9||b.readUInt32BE(5)>LIMIT)throw Error('invalid B27N header')}
export function nativeB27(executable){
 const exe=resolve(executable);
 function run(op,input){const dir=mkdtempSync(join(tmpdir(),'bila-s2s-'));try{const src=join(dir,'in'),dst=join(dir,'out');writeFileSync(src,input);execFileSync(exe,[op,src,dst,...(op==='c'?['9']:[])],{timeout:15000,maxBuffer:65536,stdio:['ignore','pipe','pipe']});if(statSync(dst).size>LIMIT)throw Error('B27 output limit');return readFileSync(dst)}finally{rmSync(dir,{recursive:true,force:true})}}
 return {compress(raw){if(!Buffer.isBuffer(raw)||raw.length>LIMIT)throw Error('input limit');const b=run('c',raw);header(b);if(b.readUInt32BE(5)!==raw.length||!b.subarray(9,41).equals(digest(raw)))throw Error('B27 digest');return b},decompress(b){header(b);const raw=run('d',b);if(raw.length!==b.readUInt32BE(5)||!b.subarray(9,41).equals(digest(raw)))throw Error('B27 digest');return raw}};
}
