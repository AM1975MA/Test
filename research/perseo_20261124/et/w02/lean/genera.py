from pathlib import Path
src=Path('lean206/src/Perseo206.cs').read_text()
s=src[:src.index('    void Rebalance(')].replace('int i=Adjusted?6:11;','int i=6;').replace('Adjusted?0:N(3)','N(3)').replace('"et206"','Environment.GetEnvironmentVariable("W02_DIR")').replace('SetStartDate(2020,1,2)','SetStartDate(2022,4,1)').replace('"EUR"', '(Environment.GetEnvironmentVariable("W02_DIR").StartsWith("USA")?"USD":"EUR")')
s+=r"""
    public override void OnData(Slice data){
        if(!data.Get<EtBar>().Any())return;
        bars=data.Get<EtBar>().Values.ToDictionary(x=>x.Id);
        var p=plan[++day].Split(',');
        if(bars.Count!=execution.Count||Time.ToString("yyyy-MM-dd")!=p[0])throw new Exception($"calendar {Time}");
        var held=bars.Keys.Where(j=>Qty(j)>0).ToArray();
        dividends+=held.Sum(j=>Qty(j)*(decimal)bars[j].Dividend);
        decimal value=Portfolio.TotalPortfolioValue;
        int a=int.Parse(p[1]), b=int.Parse(p[2]);
        decimal Units(double x)=>Bit(1)?(decimal)Math.Floor(x):(decimal)Math.Round(x,10);
        if(a>=0){
            double prev=(double)Portfolio.Cash+held.Sum(j=>(double)Qty(j)*bars[j].Prev);
            var target=new[]{a,b}.ToDictionary(j=>j,j=>bars[j].Confirm>0?Units(.5*prev/bars[j].Prev):Qty(j));
            var delta=held.Union(target.Keys).ToDictionary(j=>j,j=>target.GetValueOrDefault(j)-Qty(j));
            foreach(var j in delta.Keys.OrderBy(j=>Math.Min(0,(double)delta[j])*bars[j].Prev).ThenBy(j=>j)){
                var u=delta[j];var px=Px(j);
                if(!bars[j].Valid)continue;
                if(u<0&&(double)Portfolio.Cash-(double)u*px*(1-impact)<1)continue;
                if(u>0)u=Math.Min(u,Units(Math.Max(0,((double)Portfolio.Cash-1-1e-8)/(px*(1+impact+margin)))));
                if(Math.Abs(u)>=.00000001m)Send(j,u,px);
            }
        }
""" +src[src.index('        if(Portfolio.Cash<'):]
Path('W02/lean/src/Perseo206.cs').write_text(s)
