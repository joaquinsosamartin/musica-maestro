import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root=fileURLToPath(new URL('../',import.meta.url));
function node(args,env,input){
  const run=spawnSync(process.execPath,args,{cwd:root,env,input,encoding:'utf8',timeout:30000});
  assert.equal(run.status,0,run.error?.message||run.stderr);
  return run.stdout;
}
function testProfile(t){
  const home=fs.mkdtempSync(path.join(os.tmpdir(),'maestro test '));
  t.after(()=>fs.rmSync(home,{recursive:true,force:true}));
  const env={...process.env,HOME:home,USERPROFILE:home,CLAUDE_CONFIG_DIR:path.join(home,'.claude'),COPILOT_HOME:path.join(home,'.copilot'),APPDATA:path.join(home,'appdata'),LOCALAPPDATA:path.join(home,'local')};
  return {home,env};
}
for(const target of ['codex','codex-desktop','claude-code','claude-desktop','copilot']){
  test(target+' isolated install and repeat',t=>{
    const {home,env}=testProfile(t);
    const config=path.join(home,'Desktop','claude_desktop_config.json');
    fs.mkdirSync(path.dirname(config));
    fs.writeFileSync(config,JSON.stringify({mcpServers:{existing:{command:'keep-me'}}}));
    const args=['install.mjs',target,'--engine-path',process.execPath,'--desktop-config',config];
    const dir=target.startsWith('codex')?'.agents':target.startsWith('claude')?'.claude':'.copilot';
    const stale=path.join(home,dir,'skills','musica-maestro','references','supervision.md');
    fs.mkdirSync(path.dirname(stale),{recursive:true});
    fs.writeFileSync(stale,'stale protocol from an earlier release');
    const first=node(args,env);
    assert.ok(!fs.existsSync(stale),'obsolete reference survived the update');
    const backupDir=first.match(/Previous versions: (.+)/)[1].trim();
    assert.match(fs.readFileSync(path.join(backupDir,'paths.jsonl'),'utf8'),/supervision\.md/);
    assert.match(node(args,env),/Changed files: 0/);
    for(const skill of ['musica-maestro','token-optimized-task-loop']){
      assert.ok(fs.existsSync(path.join(home,dir,'skills',skill,'SKILL.md')));
      if(skill==='musica-maestro'){
        const installed=path.join(home,dir,'skills',skill);
        const guide=fs.readFileSync(path.join(installed,'SKILL.md'),'utf8');
        assert.match(guide,/metadata:/);
        assert.match(guide,/references\/providers\.md/);
        assert.match(guide,/rehearsal here/);
        assert.match(guide,/\*Director\* only orchestrates/);
        assert.match(guide,/Sonnet 5\.5 with medium effort/);
        const rehearsal=fs.readFileSync(path.join(installed,'references','rehearsal.md'),'utf8');
        assert.match(rehearsal,/current-thread/);
        assert.match(rehearsal,/managed-terminal/);
        assert.match(rehearsal,/no Director, managed CLI, external controller/);
        assert.ok(fs.existsSync(path.join(installed,'scripts','maestro.py')));
        assert.ok(fs.existsSync(path.join(installed,'references','rehearsal-managed.md')));
        assert.ok(fs.existsSync(path.join(installed,'references','commands.md')));
        assert.ok(fs.existsSync(path.join(installed,'references','director.md')));
      }
    }
    if(target!=='claude-desktop')return;
    assert.ok(!fs.existsSync(path.join(home,'.agents')));
    const settings=JSON.parse(fs.readFileSync(config));
    assert.equal(settings.mcpServers.existing.command,'keep-me');
    const bridge=settings.mcpServers['musica-maestro'];
    assert.equal(bridge.args[1],'claude');
    const requests=[
      {id:1,method:'initialize',params:{protocolVersion:'2025-06-18'}},
      {id:2,method:'tools/list'},
      {id:3,method:'tools/call',params:{name:'maestro_guide',arguments:{page:'providers'}}},
      {id:4,method:'tools/call',params:{name:'maestro_guide',arguments:{page:'../../etc/passwd'}}},
      {id:5,method:'tools/call',params:{name:'maestro_guide',arguments:{page:'rehearsal'}}},
      {id:6,method:'tools/call',params:{name:'maestro_guide',arguments:{page:'commands'}}},
      {id:7,method:'tools/call',params:{name:'maestro_guide',arguments:{page:'director'}}},
      {id:8,method:'tools/call',params:{name:'maestro_guide',arguments:{page:'supervision'}}}
    ].map(x=>JSON.stringify({jsonrpc:'2.0',...x})).join('\n')+'\n';
    const replies=node(bridge.args,env,requests).trim().split('\n').map(JSON.parse);
    assert.equal(replies[0].result.serverInfo.name,'musica-maestro');
    assert.equal(replies[0].result.serverInfo.version,JSON.parse(fs.readFileSync(path.join(root,'package.json'))).version);
    assert.equal(replies[1].result.tools.length,5);
    assert.match(replies[2].result.content[0].text,/Claude-only/);
    assert.equal(replies[3].result.isError,true);
    assert.match(replies[4].result.content[0].text,/current-thread/);
    assert.match(replies[5].result.content[0].text,/ensayo/);
    assert.match(replies[6].result.content[0].text,/orchestration only/);
    assert.equal(replies[7].result.isError,true);
    const receipt=path.join(home,'receipt.json');
    for(const [source,session_id] of [['startup','one'],['clear','two']]){
      node(['receipt.mjs'],{...env,MAESTRO_RECEIPT:receipt},JSON.stringify({source,session_id,hook_event_name:'SessionStart'}));
      assert.equal(JSON.parse(fs.readFileSync(receipt)).session,session_id);
    }
  });
}

// The first local Python 3.11+ command, as the installer would accept it through --python.
function localPython(){
  for(const command of ['python3','python']){
    const run=spawnSync(command,['-c','import sys;print(sys.version_info>=(3,11));print(sys.executable)'],{encoding:'utf8'});
    const [recent,executable]=(run.stdout||'').trim().split(/\r?\n/);
    if(run.status===0&&recent==='True') return {command,expected:/[\\/]WindowsApps[\\/]/i.test(executable)?command:executable.trim()};
  }
  return null;
}
const skillsDir={'codex':'.agents','claude-code':'.claude'};
for(const target of Object.keys(skillsDir)){
  const pythonFile=home=>path.join(home,skillsDir[target],'skills','musica-maestro','scripts','python.txt');
  const python=localPython();
  test(target+' records the Python interpreter for the state helper',{skip:!python&&'no local Python 3.11+'},t=>{
    const {home,env}=testProfile(t);
    const out=node(['install.mjs',target,'--engine-path',process.execPath,'--python',python.command],env);
    assert.match(out,/Python: 3\.\d+\.\d+/);
    assert.equal(fs.readFileSync(pythonFile(home),'utf8').trim(),python.expected);
  });
  test(target+' without Python still installs and names the requirement and install command',t=>{
    const {home,env}=testProfile(t);
    const installer=[process.execPath,'-e','0'];
    const out=node(['install.mjs',target,'--engine-path',process.execPath,'--python',path.join(home,'no-python')],{...env,MUSICA_MAESTRO_PYTHON_INSTALL:JSON.stringify(installer)});
    assert.match(out,/requires Python 3\.11\+/);
    assert.ok(out.includes('Install it with: '+installer.join(' ')));
    assert.match(out,/Python: MISSING/);
    assert.ok(fs.existsSync(path.join(home,skillsDir[target],'skills','musica-maestro','SKILL.md')));
    assert.ok(!fs.existsSync(pythonFile(home)));
  });
  test(target+' --install-python runs the platform installer',t=>{
    const {home,env}=testProfile(t);
    const marker=path.join(home,'installer-ran');
    const installer=[process.execPath,'-e',"require('fs').writeFileSync(process.argv[1],'ran')",marker];
    const out=node(['install.mjs',target,'--engine-path',process.execPath,'--python',path.join(home,'no-python'),'--install-python'],{...env,MUSICA_MAESTRO_PYTHON_INSTALL:JSON.stringify(installer)});
    assert.equal(fs.readFileSync(marker,'utf8'),'ran');
    assert.match(out,/Python: MISSING/);
  });
}
