import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { randomUUID } from 'node:crypto';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const base = path.dirname(fileURLToPath(import.meta.url));
const engine = process.argv[2] || 'claude';
const executable = process.argv[3] || engine;
const sessions = new Map();
const packageFile = path.join(base,'package.json');
const version = fs.existsSync(packageFile) ? JSON.parse(fs.readFileSync(packageFile,'utf8')).version : 'unknown';
const str = {type:'string'};
function tool(name, description, properties, required = []) {
  return {name, description, inputSchema:{type:'object', properties, required, additionalProperties:false}};
}
const tools = [
  tool('maestro_guide','Read Musica Maestro instructions. Start here for help, plans, handoffs and provider capabilities. No CLI required.',{page:str}),
  tool('maestro_open','Start a dedicated interactive coding-agent terminal in the absolute worktree explicitly selected by the user. Preserve native account and approval settings.',{workspace:str, model:str},['workspace']),
  tool('maestro_read','Read recent terminal output and Claude session-start receipts. Check for idle, identity and approval prompts.',{terminal:str},['terminal']),
  tool('maestro_send','Submit one assignment or native slash command to the selected agent terminal. Never answer a permission, trust, sign-in or other human approval prompt.',{terminal:str,text:str},['terminal','text']),
  tool('maestro_close','Close this idle managed terminal after verified handoff or completion.',{terminal:str},['terminal'])
];

const pageMap = new Map([['help','skills/musica-maestro/SKILL.md'],['loop','skills/token-optimized-task-loop/SKILL.md'],['plan-template','skills/token-optimized-task-loop/references/plan-template.md']]);
for (const name of fs.readdirSync(path.join(base,'skills/musica-maestro/references'))) {
  if(name.endsWith('.md')) pageMap.set(name.slice(0,-3),'skills/musica-maestro/references/'+name);
}
function snapshot(session) {
  let receipt = null;
  if (session.receipt && fs.existsSync(session.receipt)) {
    try { receipt = JSON.parse(fs.readFileSync(session.receipt,'utf8')); } catch {}
  }
  return {terminal:session.id,engine,exited:session.exited,receipt,output:session.output.slice(-12000)};
}
function openSession(args) {
  if(!path.isAbsolute(args.workspace) || !fs.statSync(args.workspace).isDirectory()) throw Error('An existing absolute worktree is required.');
  if(args.model && !/^[\w.-]+$/.test(args.model)) throw Error('Use one model identifier.');
  const pty = createRequire(import.meta.url)('@lydell/node-pty');
  const id=randomUUID();
  const argv=[];
  const env={...process.env};
  let receipt;
  if(engine==='claude'){
    const dir=fs.mkdtempSync(path.join(os.tmpdir(),'maestro-session-'));
    receipt=path.join(dir,'receipt.json');
    env.MAESTRO_RECEIPT=receipt;
    env.MAESTRO_NODE=process.execPath;
    env.MAESTRO_HOOK=path.join(base,'receipt.mjs');
    // Claude command hooks use a shell. Fixed command text references process-local paths.
    const settings=path.join(dir,'settings.json');
    fs.writeFileSync(settings,JSON.stringify({hooks:{SessionStart:[{matcher:'startup|resume|clear',hooks:[{type:'command',command:'"$MAESTRO_NODE" "$MAESTRO_HOOK"'}]}]}}));
    argv.push('--settings',settings);
  }
  if(args.model) argv.push('--model',args.model);
  const terminal=pty.spawn(executable,argv,{cwd:args.workspace,env,cols:125,rows:34,name:'xterm-256color'});
  const session={id,terminal,receipt,exited:false,output:''};
  terminal.onData(data=>{session.output=(session.output+data).slice(-20000);});
  terminal.onExit(()=>{session.exited=true;});
  sessions.set(id,session);
  return {terminal:id,engine,workspace:args.workspace};
}
async function call(name,args){
  if(name==='maestro_guide'){
    const key=args.page||'help';
    if(!pageMap.has(key)) throw Error('Available pages: '+[...pageMap.keys()].join(', '));
    return fs.readFileSync(path.join(base,pageMap.get(key)),'utf8')+'\nAvailable guide pages: '+[...pageMap.keys()].join(', ');
  }
  if(name==='maestro_open') return openSession(args);
  const s=sessions.get(args.terminal);
  if(!s) throw Error('Unknown terminal in this connector process. Reconcile the roster before any replacement.');
  if(name==='maestro_read') return snapshot(s);
  if(name==='maestro_close'){
    if(!s.exited) s.terminal.kill();
    sessions.delete(s.id);
    return {closed:s.id};
  }
  if(name==='maestro_send'){
    if(s.exited) throw Error('Terminal exited.');
    if(typeof args.text!=='string'||!args.text.trim()||args.text.length>12000||/[\x00-\x1f\x7f]/.test(args.text)) throw Error('Submit a single line; place longer assignments in a plan.');
    s.terminal.write(args.text);
    await new Promise(resolve=>setTimeout(resolve,220));
    s.terminal.write('\r');
    return {submitted:true,terminal:s.id};
  }
  throw Error('Unknown tool');
}
const input=createInterface({input:process.stdin});
const send=obj=>process.stdout.write(JSON.stringify(obj)+'\n');
for await(const line of input){
  let req;
  try {req=JSON.parse(line);}catch{send({jsonrpc:'2.0',id:null,error:{code:-32700,message:'Invalid JSON'}});continue;}
  if(!Object.hasOwn(req,'id')) continue;
  let result;
  try {
    switch(req.method){
      case 'initialize': result={protocolVersion:['2024-11-05','2025-03-26','2025-06-18','2025-11-25'].includes(req.params?.protocolVersion)?req.params.protocolVersion:'2025-06-18',capabilities:{tools:{}},serverInfo:{name:'musica-maestro',version},instructions:'For Musica Maestro requests call maestro_guide, then read its provider guide. Use only the user-selected workspace.'};break;
      case 'ping':result={};break;
      case 'tools/list':result={tools};break;
      case 'tools/call':{
        try {const value=await call(req.params.name,req.params.arguments||{});result={content:[{type:'text',text:typeof value==='string'?value:JSON.stringify(value)}]};}
        catch(e){result={isError:true,content:[{type:'text',text:e.message}]};}break;
      }
      default:send({jsonrpc:'2.0',id:req.id,error:{code:-32601,message:'Method not found'}});continue;
    }
    send({jsonrpc:'2.0',id:req.id,result});
  } catch(e){send({jsonrpc:'2.0',id:req.id,error:{code:-32603,message:e.message}});}
}
for(const session of sessions.values()) if(!session.exited) session.terminal.kill();
