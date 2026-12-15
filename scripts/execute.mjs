import vm from 'node:vm';
import {createInterface} from 'node:readline';
const originalLog=console.log; console.log=(...args)=>console.error(...args);
const {note,stack}=await import('@strudel/core'); const {miniAllStrings}=await import('@strudel/mini'); miniAllStrings();
for await (const line of createInterface({input:process.stdin})) {
 try {
  const {code}=JSON.parse(line);
  // Pilot accepts a bounded expression grammar; vm is a timeout guard, not a security sandbox.
  if(code.length>2048 || !/^[\s\w"'().,~\-\[\]]+$/.test(code)) throw Error('Outside pilot grammar');
  const identifiers=code.replace(/"[^"\n]*"|'[^'\n]*'/g,'').match(/[A-Za-z_$][\w$]*/g)||[];
  if(identifiers.some(x=>!['note','stack','s','rev','fast','slow'].includes(x))) throw Error('Unsupported identifier');
  const context=vm.createContext({note,stack},{codeGeneration:{strings:false,wasm:false}});
  const events=vm.runInContext(`(${code}).queryArc(0,1)`,context,{timeout:1000});
  if(events.length>256) throw Error('Event limit');
  const notes=events.map(h=>({start:Number(h.whole.begin),end:Number(h.whole.end),pitch:Number(h.value.note),instrument:h.value.s})).sort((a,b)=>a.start-b.start||a.pitch-b.pitch);
  process.stdout.write(JSON.stringify({ok:true,events:notes})+'\n');
 }catch(e){process.stdout.write(JSON.stringify({ok:false,error:String(e)})+'\n');}
}
