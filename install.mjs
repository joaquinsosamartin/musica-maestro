#!/usr/bin/env node
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { randomUUID } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import { parseArgs } from 'node:util';
import { createInterface } from 'node:readline/promises';

const src=path.dirname(fileURLToPath(import.meta.url));
const require=createRequire(import.meta.url);
const {values,positionals}=parseArgs({allowPositionals:true,options:{'desktop-config':{type:'string'},'engine-path':{type:'string'},python:{type:'string'},'install-python':{type:'boolean'},help:{type:'boolean'}}});
const target=positionals[0];
const targets=['codex','codex-desktop','claude-code','claude-desktop','copilot','all'];
if(values.help||!target||positionals.length!==1||!targets.includes(target)){
  console.log('musica-maestro-install <'+targets.join('|')+'> [--engine-path ABSOLUTE_NATIVE_EXECUTABLE] [--desktop-config ABSOLUTE_JSON_FILE] [--python PYTHON_EXECUTABLE] [--install-python]');
  process.exit(values.help?0:2);
}
const home=os.homedir();
const state=path.join(home,'.musica-maestro');
const runtime=path.join(state,'runtime');
const backup=path.join(state,'backups',randomUUID());
// Paths under skills/ that earlier releases shipped and this one does not: backed up, then removed,
// so a stale protocol file is neither loaded by an agent nor offered as a guide page.
const OBSOLETE=['musica-maestro/references/supervision.md'];
let changed=0;
function keep(file,existing){
  const copy=path.join(backup,String(changed),path.basename(file));
  fs.mkdirSync(path.dirname(copy),{recursive:true,mode:0o700});
  fs.writeFileSync(copy,existing,{mode:0o600});
  fs.appendFileSync(path.join(backup,'paths.jsonl'),JSON.stringify({copy,file})+'\n',{mode:0o600});
}
function write(file,bytes){
  const existing=fs.existsSync(file)?fs.readFileSync(file):null;
  if(existing?.equals(bytes)) return;
  if(existing) keep(file,existing);
  fs.mkdirSync(path.dirname(file),{recursive:true});
  const tmp=file+'.'+randomUUID()+'.tmp';
  try{fs.writeFileSync(tmp,bytes,{mode:0o600});fs.renameSync(tmp,file);}finally{fs.rmSync(tmp,{force:true});}
  changed++;
}
function copyTree(from,to){
  for(const e of fs.readdirSync(from,{withFileTypes:true})){
    const source=path.join(from,e.name), dest=path.join(to,e.name);
    if(e.isDirectory()) copyTree(source,dest);
    else if(e.isFile()) write(dest,fs.readFileSync(source));
  }
}
// scripts/maestro.py needs Python 3.11+ (datetime.UTC). The resolved absolute interpreter is written beside it,
// so Claude, Codex and Copilot sessions run the same Python whatever their PATH holds.
const PYTHON_MIN=[3,11];
function probePython(command,args=[]){
  const run=spawnSync(command,[...args,'-c','import sys;print(*sys.version_info[:3]);print(sys.executable)'],{encoding:'utf8',timeout:20000,windowsHide:true});
  if(run.status!==0||typeof run.stdout!=='string') return null;
  const [versionLine,executable]=run.stdout.trim().split(/\r?\n/);
  const version=(versionLine||'').split(' ').map(Number);
  if(version.length!==3||version.some(Number.isNaN)||!executable) return null;
  const recent=version[0]>PYTHON_MIN[0]||(version[0]===PYTHON_MIN[0]&&version[1]>=PYTHON_MIN[1]);
  if(!recent) return null;
  // Store Python lives in a versioned WindowsApps folder that changes on update; keep the command that launched it.
  const resolved=executable.trim();
  return {executable:/[\\/]WindowsApps[\\/]/i.test(resolved)?[command,...args].join(' '):resolved,version:version.join('.')};
}
function windowsUserPythons(){
  const programs=path.join(process.env.LOCALAPPDATA||path.join(home,'AppData','Local'),'Programs','Python');
  if(!fs.existsSync(programs)) return [];
  return fs.readdirSync(programs).filter(n=>/^Python3\d+$/i.test(n)).sort().reverse().map(n=>[path.join(programs,n,'python.exe')]);
}
function findPython(){
  if(values.python) return probePython(values.python);
  const candidates=process.platform==='win32'?[['py','-3'],['python'],['python3'],...windowsUserPythons()]:[['python3'],['python']];
  for(const [command,...args] of candidates){
    const found=probePython(command,args);
    if(found) return found;
  }
  return null;
}
function pythonInstaller(){
  if(process.env.MUSICA_MAESTRO_PYTHON_INSTALL) return JSON.parse(process.env.MUSICA_MAESTRO_PYTHON_INSTALL);
  if(process.platform==='win32') return ['winget','install','--exact','--id','Python.Python.3.13','--scope','user','--source','winget','--accept-package-agreements','--accept-source-agreements'];
  if(process.platform==='darwin'&&spawnSync('brew',['--version'],{stdio:'ignore'}).status===0) return ['brew','install','python@3.13'];
  return null;
}
async function ensurePython(){
  let python=findPython();
  if(python) return python;
  const installer=pythonInstaller();
  const shown=installer?installer.join(' '):null;
  console.log('Musica Maestro requires Python '+PYTHON_MIN.join('.')+'+ (skills/musica-maestro/scripts/maestro.py) and none was found.');
  let consent=Boolean(values['install-python']);
  if(!consent&&installer&&process.stdin.isTTY&&process.stdout.isTTY){
    const prompt=createInterface({input:process.stdin,output:process.stdout});
    consent=/^(y|yes|s|si|sí)$/i.test((await prompt.question('Install it now with "'+shown+'"? [y/N] ')).trim());
    prompt.close();
  }
  if(consent&&installer){
    const run=spawnSync(installer[0],installer.slice(1),{stdio:'inherit'});
    if(run.status!==0) console.log('Python installation did not complete (exit '+(run.status??run.error?.code)+').');
    python=findPython();
  }
  if(!python){
    console.log(installer
      ?'Install it with: '+shown+'  (or re-run this installer with --install-python), then re-run, or pass --python ABSOLUTE_PYTHON.'
      :'Install Python '+PYTHON_MIN.join('.')+'+ from https://www.python.org/downloads/ or your package manager, then re-run, or pass --python ABSOLUTE_PYTHON.');
  }
  return python;
}
const python=await ensurePython();
function installSkills(to){
  copyTree(path.join(src,'skills'),to);
  if(python) write(path.join(to,'musica-maestro','scripts','python.txt'),Buffer.from(python.executable+'\n'));
  for(const relative of OBSOLETE){
    const file=path.join(to,...relative.split('/'));
    if(!fs.existsSync(file)) continue;
    keep(file,fs.readFileSync(file));
    fs.rmSync(file);
    changed++;
  }
}
function packageRoot(name){
  let dir=path.dirname(require.resolve(name));
  while(!fs.existsSync(path.join(dir,'package.json')) || JSON.parse(fs.readFileSync(path.join(dir,'package.json'))).name!==name){
    const parent=path.dirname(dir);
    if(parent===dir) throw Error('Cannot locate '+name);
    dir=parent;
  }
  return dir;
}
function installRuntime(){
  const platformPackage='@lydell/node-pty-'+process.platform+'-'+process.arch;
  for(const name of ['@lydell/node-pty',platformPackage]){
    const source=packageRoot(name), dest=path.join(runtime,'node_modules',name);
    copyTree(source,dest);
    if(process.platform!=='win32'){
      // PTY spawn helpers must keep their executable bit.
      for(const entry of fs.readdirSync(source,{recursive:true})){
        const from=path.join(source,entry);
        if(fs.statSync(from).isFile() && (fs.statSync(from).mode & 0o111)) fs.chmodSync(path.join(dest,entry),0o700);
      }
    }
  }
  for(const name of ['bridge.mjs','receipt.mjs','package.json']) write(path.join(runtime,name),fs.readFileSync(path.join(src,name)));
  installSkills(path.join(runtime,'skills'));
}
function enginePath(engine){
  if(values['engine-path']){
    const explicit=values['engine-path'];
    if(!path.isAbsolute(explicit)||!fs.statSync(explicit).isFile()) throw Error('Invalid --engine-path');
    return explicit;
  }
  const bin=engine+(process.platform==='win32'?'.exe':'');
  const dirs=[...(process.env.PATH||'').split(path.delimiter),path.join(home,'.local','bin')].filter(Boolean);
  for(const dir of dirs){
    const candidate=path.resolve(dir,bin);
    if(fs.existsSync(candidate)&&fs.statSync(candidate).isFile()) return candidate;
  }
  if(engine!=='claude') return bin;
  const prefix=path.join(state,'claude-code');
  const pkg=path.join(prefix,'node_modules','@anthropic-ai','claude-code');
  if(!fs.existsSync(path.join(pkg,'package.json'))){
    console.log('Installing the local Claude Code engine for this Claude client...');
    const npm=process.env.npm_execpath;
    const args=['install','--prefix',prefix,'--no-audit','--no-fund','@anthropic-ai/claude-code@2.1.332'];
    let run;
    if(npm && /npm-cli\.js$|npx-cli\.js$/.test(npm)){
      run=spawnSync(process.execPath,[path.join(path.dirname(npm),'npm-cli.js'),...args],{stdio:'inherit'});
    }else if(process.platform==='win32'){
      const cli=path.join(path.dirname(process.execPath),'node_modules/npm/bin/npm-cli.js');
      run=spawnSync(process.execPath,[cli,...args],{stdio:'inherit'});
    }else run=spawnSync('npm',args,{stdio:'inherit'});
    if(run.status!==0) throw Error('Claude Code installation failed. Install Claude Code or pass --engine-path.');
  }
  const entry=JSON.parse(fs.readFileSync(path.join(pkg,'package.json'))).bin;
  const exe=path.resolve(pkg,typeof entry==='string'?entry:entry.claude);
  if(!fs.existsSync(exe)) throw Error('Claude Code executable missing: '+exe);
  console.log('Claude Code engine (sign in on first use): '+exe);
  return exe;
}
function register(config,engine, copilot=false){
  const data=fs.existsSync(config)?JSON.parse(fs.readFileSync(config,'utf8').replace(/^\uFEFF/,'')):{};
  if(!data||typeof data!=='object'||Array.isArray(data)) throw Error('Invalid config: '+config);
  data.mcpServers??={};
  if(typeof data.mcpServers!=='object'||Array.isArray(data.mcpServers)) throw Error('Invalid mcpServers: '+config);
  const entry={command:process.execPath,args:[path.join(runtime,'bridge.mjs'),engine,enginePath(engine)]};
  if(copilot) Object.assign(entry,{type:'local',tools:['*']});
  const old=data.mcpServers['musica-maestro'];
  if(old && old.args?.[0]!==entry.args[0]) throw Error('Another connector already owns musica-maestro in '+config);
  data.mcpServers['musica-maestro']=entry;
  write(config,Buffer.from(JSON.stringify(data,null,2)+'\n'));
}
function desktopConfig(){
  if(values['desktop-config']) return path.resolve(values['desktop-config']);
  if(process.platform==='darwin') return path.join(home,'Library/Application Support/Claude/claude_desktop_config.json');
  if(process.platform!=='win32') throw Error('On this OS supply the actual --desktop-config path or install claude-code.');
  const standard=path.join(process.env.APPDATA||path.join(home,'AppData/Roaming'),'Claude','claude_desktop_config.json');
  if(fs.existsSync(standard))return standard;
  const packages=path.join(process.env.LOCALAPPDATA||path.join(home,'AppData/Local'),'Packages');
  if(fs.existsSync(packages)){
    for(const name of fs.readdirSync(packages).filter(n=>/^Claude_/i.test(n))){
      const dir=path.join(packages,name,'LocalCache','Roaming','Claude');
      if(fs.existsSync(dir))return path.join(dir,'claude_desktop_config.json');
    }
  }
  return standard;
}
const selected=new Set(target==='all'?targets.filter(n=>n!=='all'&&(n!=='claude-desktop'||process.platform!=='linux'||values['desktop-config'])):[target]);
if(target==='all' && values['engine-path']) throw Error('Use --engine-path with one selected client.');
if(selected.has('codex')||selected.has('codex-desktop'))installSkills(path.join(home,'.agents','skills'));
if(selected.has('claude-code')||selected.has('claude-desktop')){
  const settings=process.env.CLAUDE_CONFIG_DIR||path.join(home,'.claude');
  installSkills(path.join(settings,'skills'));
  copyTree(path.join(src,'agents'),path.join(settings,'agents'));
  installRuntime();
  // Child Claude Code sessions also need the terminal bridge to supervise their own Musicians.
  register(process.env.CLAUDE_CONFIG_DIR?path.join(settings,'.claude.json'):path.join(home,'.claude.json'),'claude');
  if(selected.has('claude-desktop')) register(desktopConfig(),'claude');
}
if(selected.has('copilot')){
  const configDir=process.env.COPILOT_HOME||path.join(home,'.copilot');
  installSkills(path.join(configDir,'skills'));
  installRuntime();
  register(path.join(configDir,'mcp-config.json'),'copilot',true);
}
console.log('Installed: '+[...selected].join(', ')+'. Changed files: '+changed+'. Python: '+(python?python.version+' ('+python.executable+')':'MISSING, state helper unavailable until installed')+'. Restart the selected clients.');
if(fs.existsSync(backup)) console.log('Previous versions: '+backup);
