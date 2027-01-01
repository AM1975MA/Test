// Ripetizione facoltativa, solo in ambiente con TradingCalc e dati numerici anonimi autorizzati.
for(const m of ['TR','USA','EU']){
 const req=JSON.parse((await tools.exec_command({cmd:'cat priv/check_'+m+'.json',max_output_tokens:20000})).output)
 if(!req.returns.every(Number.isFinite))throw Error('Serie non valida')
 const res=await tools.mcp__codex_apps__tradingcalc_workflow_run_portfolio_tearsheet({returns:req.returns,periods_per_year:252,mar:0,benchmark_sharpe:0})
 const values=res.structuredContent??JSON.parse(res.content[0].text)
 text([m,values._method.release,values.max_drawdown,values.annualized_return,values.annualized_volatility,values.sharpe_annualized_naive])
}
