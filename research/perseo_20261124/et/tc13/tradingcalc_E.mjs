const result={};
let paths=(await tools.exec_command({cmd:"ls t13/priv/richieste_E/*.json"})).output.trim().split('\n');
for(let i=0;i<paths.length;i+=5){
 await Promise.all(paths.slice(i,i+5).map(async path=>{
  const id=path.split('/').pop().split('.')[0];
  const args=JSON.parse((await tools.exec_command({cmd:'cat '+path,max_output_tokens:16000})).output);
  const r=await tools.mcp__codex_apps__tradingcalc_workflow_run_portfolio_tearsheet(args);
  let u=r.structuredContent||JSON.parse(r.content[0].text);
  u=u.structuredContent||u;result[id]=u;
  if(u.n!==args.returns.length)text([id,JSON.stringify(u).slice(0,200)]);
 }));
}
let data=JSON.stringify(result);
for(let i=0;i<data.length;i+=15000){
 let cmd="printf %s '"+data.slice(i,i+15000).replaceAll("'","'\\''")+"' "+(i?'>>':'>')+" t13/priv/risposte_E.json";
 let r=await tools.exec_command({cmd});if(r.exit_code!==0)throw Error('scrittura');
}
text([paths.length,Object.keys(result).length]);
