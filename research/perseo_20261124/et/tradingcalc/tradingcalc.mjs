// Eseguire nel runtime JavaScript di Work con TradingCalc collegato, dalla radice della replica.
// Cambiare la fase solo dopo la verifica e il deposito della precedente.
const n = "tc01";
const allowed = {tc01:"dsr",tc02:"event_study",tc03:"portfolio_tearsheet",tc04:"evt_tail_risk",tc05:"garch",tc06:"risk_parity"};
async function read(path) {
  if (!/^private\/tc0[1-6]_(map|[0-9]+)\.json$/.test(path)) throw Error("Percorso non ammesso");
  const x = await tools.exec_command({cmd:"cat "+path,max_output_tokens:180000});
  if (x.exit_code!==0) throw Error(path);
  return JSON.parse(x.output);
}
const list = await read("private/"+n+"_map.json"), records = {};
const keys=Object.keys(list);
for(let i=0;i<keys.length;i+=3) {
  const part=keys.slice(i,i+3);
  const calls=await Promise.all(part.map(k=>read(list[k])));
  if(calls.some(t=>t.name!=="workflow.run_"+allowed[n]))throw Error("Calcolatore inatteso");
  const response=await tools.mcp__codex_apps__tradingcalc_system_batch({calls});
  let batch;
  try {batch=JSON.parse(response.content[0].text).results} catch {}
  for(const [j,key] of part.entries()){
    if(batch?.[j]?.ok) records[key]=JSON.parse(batch[j].content[0].text);
    else {
      const r=await tools["mcp__codex_apps__tradingcalc_workflow_run_"+allowed[n]](calls[j].arguments);
      try {records[key]=JSON.parse(r.content[0].text)} catch {records[key]={error:r.content[0].text.slice(0,320)}}
    }
  }
}
const data=JSON.stringify(records);
for(let i=0;i<data.length;i+=24000) {
  const segment=data.slice(i,i+24000).replaceAll("'","'\\''");
  const out=await tools.exec_command({cmd:"printf %s '"+segment+"' "+(i?">>":">")+"private/"+n+"_out.json"});
  if(out.exit_code!==0)throw Error("Scrittura incompleta");
}
text({n,calcoli:keys.length,errori:keys.filter(k=>records[k].error)});
