using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Globalization;
using QuantConnect;
using QuantConnect.Algorithm;
using QuantConnect.Data;
using QuantConnect.Orders;
using QuantConnect.Orders.Fees;
using QuantConnect.Orders.Fills;
using QuantConnect.Orders.Slippage;
using QuantConnect.Securities;

public class EtBar : BaseData {
    public static bool Adjusted;
    public int Id;
    public bool Valid;
    public double Median, Dividend, Distance, Gap, Open, Low, Prev, Confirm;
    public override SubscriptionDataSource GetSource(SubscriptionDataConfig c,DateTime d,bool live)
        => new(Path.Combine(Environment.GetEnvironmentVariable("ET206_DATA"),Environment.GetEnvironmentVariable("W02_DIR"),c.Symbol.Value+".csv"),SubscriptionTransportMedium.LocalFile);
    public override BaseData Reader(SubscriptionDataConfig c,string line,DateTime d,bool live) {
        string[] v=line.Split(',');
        double N(int j)=>double.Parse(v[j],CultureInfo.InvariantCulture);
        int i=6;
        return new EtBar { Symbol=c.Symbol,Time=DateTime.ParseExact(v[0],"yyyy-MM-dd",CultureInfo.InvariantCulture).AddHours(12),
            Id=int.Parse(v[1]),Median=N(2),Dividend=N(3),Distance=N(4),Gap=N(5),
            Open=N(i),Value=(decimal)N(i),Low=N(i+1),Prev=N(i+2),Valid=v[i+3]=="1",Confirm=N(i+4) };
    }
}

// Intraday stop trigger and market order share the session timestamp, after opening orders.
public class EtExecution : ImmediateFillModel, IFeeModel {
    public decimal Price,Ticket,Impact,Threshold;
    public override OrderEvent MarketFill(Security s, MarketOrder o) {
        var e=base.MarketFill(s,o);
        e.FillPrice=Price;
        return e;
    }
    public OrderFee GetOrderFee(OrderFeeParameters p) {
        var q=p.Order.Quantity;
        return new OrderFee(new CashAmount(Ticket+Math.Abs(q)*Price*(Impact+(-q>Threshold?.005m:0m)),(Environment.GetEnvironmentVariable("W02_DIR").StartsWith("USA")?"USD":"EUR")));
    }
}

public class Perseo206 : QCAlgorithm {
    string tag,model;
    int mask,day=-1,cd,choice,expiry,cooldown;
    bool retry=true;
    double previousFactor=-1,impact,margin,slip,ticket;
    decimal dividends,peak=10000m,drawdown;
    string[] plan;
    StreamWriter ledger,events;
    Dictionary<int,EtBar> bars,prior;
    Dictionary<int,double> previous=new();
    Dictionary<int,(int first,int end,double level)> gates=new();
    Dictionary<Symbol,EtExecution> execution=new();
    bool Bit(int b)=>mask>=0 && (mask&b)!=0;
    decimal Qty(int j)=>Portfolio[bars[j].Symbol].Quantity;
    double Px(int j)=>bars[j].Open;
    public override void Initialize(){
        tag=Environment.GetEnvironmentVariable("ET206_TAG");
        var parts=tag.Split('_');
        model=parts[0]; mask=int.Parse(parts[1]);
        bool Off(string key)=>parts[2]==key||parts[2]=="free";
        ticket=Off("ticket")?0:1; impact=Off("impact")?0:.0015;
        slip=Off("slip")?0:.001; margin=Bit(2)?.05:0;
        EtBar.Adjusted=mask<0;
        SetTimeZone(TimeZones.Utc); SetAccountCurrency((Environment.GetEnvironmentVariable("W02_DIR").StartsWith("USA")?"USD":"EUR"),10000m);
        SetStartDate(2022,4,1); SetEndDate(2026,11,2); SetBenchmark(t=>10000m);
        string dir=Path.Combine(Environment.GetEnvironmentVariable("ET206_DATA"),Environment.GetEnvironmentVariable("W02_DIR"));
        string prefix=model switch {"UNICA" or "UO"=>"U","X"=>"D", _=>model.Split('-')[0]};
        plan=File.ReadAllLines(Path.Combine(dir,prefix+".txt"));
        foreach(var name in File.ReadAllLines(Path.Combine(dir,"isin.txt"))){
            var props=new SymbolProperties(name,(Environment.GetEnvironmentVariable("W02_DIR").StartsWith("USA")?"USD":"EUR"),1m,.000000000001m,Bit(1)?1m:.000000000001m,name,null,1m,1m);
            SymbolPropertiesDatabase.SetEntry(Market.USA,name,SecurityType.Base,props);
            SymbolPropertiesDatabase.SetEntry(Market.USA,name+".EtBar",SecurityType.Base,props);
            var s=AddData<EtBar>(name,Resolution.Daily,TimeZones.Utc,false,1m);
            if(s.QuoteCurrency.Symbol!=(Environment.GetEnvironmentVariable("W02_DIR").StartsWith("USA")?"USD":"EUR")||s.SymbolProperties.LotSize!=props.LotSize)
                throw new Exception($"properties {s.Symbol.ID.Market} {s.Symbol} {s.QuoteCurrency.Symbol} lot={s.SymbolProperties.LotSize}");
            var ex=execution[s.Symbol]=new EtExecution {Ticket=(decimal)ticket,Impact=(decimal)impact};
            s.SetFillModel(ex); s.SetFeeModel(ex);s.SetSlippageModel(new ConstantSlippageModel(0m));
            // The original fractional simultaneous rebalance can buy before it sells.
            // Its budget is checked on completion of each rebalance.
            if(mask<=0) s.SetBuyingPowerModel(new NullBuyingPowerModel());
        }
        var dest=Path.Combine(Environment.GetEnvironmentVariable("ET206_OUT"),tag);
        ledger=new StreamWriter(dest+".csv"){AutoFlush=true};events=new StreamWriter(dest+".fills"){AutoFlush=true};
        ledger.WriteLine("date,nav,cash,dividends");events.WriteLine("day,id,price,quantity,fee,stop,isin");
    }
    void Send(int j,decimal q,double price,bool stop=false) {
        var b=bars[j]; var e=execution[b.Symbol];
        e.Price=(decimal)price;
        e.Threshold=Bit(8)?(decimal)(.05*b.Median+1e-7):decimal.MaxValue;
        var order=MarketOrder(b.Symbol,q,false,stop?"STOP":"REB");
        if(order.Status!=OrderStatus.Filled || order.QuantityFilled!=q)
            throw new Exception($"order {day} {j} {q} {order.Status} {order.QuantityFilled}");
    }
    public override void OnOrderEvent(OrderEvent e){
        if(e.Status!=OrderStatus.Filled)return;
        var j=((EtBar)Securities[e.Symbol].GetLastData()).Id;
        int stop=Transactions.GetOrderById(e.OrderId).Tag=="STOP"?1:0;
        events.WriteLine(FormattableString.Invariant($"{day},{j},{e.FillPrice},{e.FillQuantity},{e.OrderFee.Value.Amount},{stop},{e.Symbol.Value}"));
    }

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
        if(Portfolio.Cash<-.00001m||bars.Keys.Any(j=>Qty(j)<0))throw new Exception("cash or holdings");
        peak=Math.Max(peak,value+dividends);
        drawdown=Math.Max(drawdown,1-(value+dividends)/peak);
        ledger.WriteLine(FormattableString.Invariant($"{p[0]},{value+dividends},{Portfolio.Cash},{dividends}"));
    }
    public override void OnEndOfAlgorithm(){
        ledger.Close();events.Close();
        if(day+1!=plan.Length)throw new Exception("incomplete");
        var last=Portfolio.TotalPortfolioValue+dividends;
        var years=(DateTime.ParseExact(plan[day].Split(',')[0],"yyyy-MM-dd",CultureInfo.InvariantCulture)-StartDate.Date).Days/365.2425;
        var cagr=100*(Math.Pow((double)last/10000,1/years)-1);
        Log(FormattableString.Invariant($"ET206_OK {tag} {day+1} {last} {cagr:R} {100*drawdown}"));
    }
}
