import fs from 'node:fs';
let data='';
for await(const chunk of process.stdin) data+=chunk;
const event=JSON.parse(data);
if(event.hook_event_name==='SessionStart' && ['startup','resume','clear'].includes(event.source) && /^[a-z0-9-]+$/i.test(event.session_id)){
  const target=process.env.MAESTRO_RECEIPT;
  fs.writeFileSync(target+'.new',JSON.stringify({source:event.source,session:event.session_id,at:new Date().toISOString()}),{mode:0o600});
  fs.renameSync(target+'.new',target);
}
