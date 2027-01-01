const result={};
for(const m of ['TR','USA','EU']){
 await Promise.all(['A','B','C','CF','CA','CB','F','CFB'].map(async k=>{
 let id=m+'_'+k;let f=await tools.exec_command({cmd:'cat p10/'+id+'.json',max_output_tokens:16000});
 let args=JSON.parse(f.output);
 let r=await tools.mcp__codex_apps__tradingcalc_workflow_run_portfolio_tearsheet(args);
 let value=r.structuredContent||JSON.parse(r.content[0].text);result[id]=value;
 text([id,value.max_drawdown,value.sharpe_annualized_naive]);
 }));
}
let data=JSON.stringify(result);
for(let i=0;i<data.length;i+=20000){
 let cmd="printf %s '"+data.slice(i,i+20000).replaceAll("'","'\\''")+"' "+(i?'>>':'>')+" p10/risposte.json";
 let r=await tools.exec_command({cmd});if(r.exit_code!==0)throw Error('scrittura');
}
