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
        => new(Path.Combine(Environment.GetEnvironmentVariable("ET206_DATA"),"et206",c.Symbol.Value+".csv"),SubscriptionTransportMedium.LocalFile);
    public override BaseData Reader(SubscriptionDataConfig c,string line,DateTime d,bool live) {
        string[] v=line.Split(',');
        double N(int j)=>double.Parse(v[j],CultureInfo.InvariantCulture);
        int i=Adjusted?6:11;
        return new EtBar { Symbol=c.Symbol,Time=DateTime.ParseExact(v[0],"yyyy-MM-dd",CultureInfo.InvariantCulture).AddHours(12),
            Id=int.Parse(v[1]),Median=N(2),Dividend=Adjusted?0:N(3),Distance=N(4),Gap=N(5),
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
        return new OrderFee(new CashAmount(Ticket+Math.Abs(q)*Price*(Impact+(-q>Threshold?.005m:0m)),(Environment.GetEnvironmentVariable("AREA")=="USA"?"USD":"EUR")));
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
        SetTimeZone(TimeZones.Utc); SetAccountCurrency((Environment.GetEnvironmentVariable("AREA")=="USA"?"USD":"EUR"),10000m);
        if(tag.EndsWith("Cpost")) SetStartDate(2020,1,2); else SetStartDate(2022,4,1); SetEndDate(2026,11,2); SetBenchmark(t=>10000m);
        string dir=Path.Combine(Environment.GetEnvironmentVariable("ET206_DATA"),"et206");
        string prefix=model switch {"UNICA" or "UO"=>"U","X"=>"D", _=>model.Split('-')[0]};
        plan=File.ReadAllLines(Path.Combine(dir,prefix+".txt")).Where(row=>String.CompareOrdinal(row.Substring(0,10),StartDate.ToString("yyyy-MM-dd"))>=0).ToArray();
        foreach(var name in File.ReadAllLines(Path.Combine(dir,"isin.txt"))){
            var props=new SymbolProperties(name,(Environment.GetEnvironmentVariable("AREA")=="USA"?"USD":"EUR"),1m,.000000000001m,Bit(1)?1m:.000000000001m,name,null,1m,1m);
            SymbolPropertiesDatabase.SetEntry(Market.USA,name,SecurityType.Base,props);
            SymbolPropertiesDatabase.SetEntry(Market.USA,name+".EtBar",SecurityType.Base,props);
            var s=AddData<EtBar>(name,Resolution.Daily,TimeZones.Utc,false,1m);
            if(s.QuoteCurrency.Symbol!=(Environment.GetEnvironmentVariable("AREA")=="USA"?"USD":"EUR")||s.SymbolProperties.LotSize!=props.LotSize)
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
    void Rebalance(Dictionary<int,double> target,double factor,double value) {
        var ids=bars.Keys.Where(j=>Qty(j)>0||target.GetValueOrDefault(j)*factor>0).OrderBy(j=>j).ToArray();
        if(ids.Any(j=>!bars[j].Valid))return;
        double eps=Math.Max(1e-8,value*1e-10);
        double Amount(int j,double net)=>net*factor*target.GetValueOrDefault(j)-(double)Qty(j)*Px(j);
        double Charge(double net)=>ids.Select(j=>Math.Abs(Amount(j,net))).Where(x=>x>eps).Sum(x=>ticket+x*impact);
        double lo=0,hi=value;
        for(int i=0;i<60;i++){
            var mid=(lo+hi)/2;
            if(mid+Charge(mid)>value)hi=mid;else lo=mid;
        }
        double net=value-Charge(lo);
        if(Math.Abs(value-net-Charge(net))>1e-5)throw new Exception("budget");
        decimal Units(double x)=>Bit(1)?(decimal)Math.Floor(x):Math.Round((decimal)x,12);
        var delta=ids.ToDictionary(j=>j,j=>Units(net*factor*target.GetValueOrDefault(j)/Px(j))-Qty(j));
        bool Trade(int j)=>Math.Abs((double)delta[j]*Px(j))>eps;
        if(mask<=0){
            foreach(int j in ids.Where(Trade))Send(j,delta[j],Px(j));
        }else{
            foreach(int j in ids.Where(j=>delta[j]<0&&Trade(j)))Send(j,delta[j],Px(j));
            var buys=ids.Where(j=>delta[j]>0&&Trade(j)).ToArray();
            // The input has at most two target assets. Keep ascending id for a tie.
            if(buys.Length>2)throw new Exception("too many assets");
            double tol=tag.EndsWith("_stable")?1e-7:0;
            if(buys.Length==2 && (double)delta[buys[1]]*Px(buys[1])>(double)delta[buys[0]]*Px(buys[0])+tol)
                Array.Reverse(buys);
            foreach(int j in buys){
                var available=Units(Math.Max(0,((double)Portfolio.Cash-ticket)/(Px(j)*(1+margin+impact))));
                if(!Bit(1)){
                    var limit=(Portfolio.Cash-(decimal)ticket-.00000001m)/(bars[j].Value*(1m+(decimal)impact+(decimal)margin));
                    available=Math.Max(0m,Math.Floor(limit*1e12m)/1e12m);
                }
                var qty=Math.Min(delta[j],available);
                if(Bit(4))qty=Math.Min(qty,Units(.01*bars[j].Median));
                if((double)qty*Px(j)>eps)Send(j,qty,Px(j));
            }
        }
        previous=target;previousFactor=factor;retry=false;
    }
    public override void OnData(Slice data){
        if(!data.Get<EtBar>().Any())return;
        prior=bars;bars=data.Get<EtBar>().Values.ToDictionary(x=>x.Id);
        var p=plan[++day].Split(',');
        if(bars.Count!=execution.Count||Time.ToString("yyyy-MM-dd")!=p[0])throw new Exception($"calendar {Time} {bars.Count}");
        double N(int i)=>double.Parse(p[i],CultureInfo.InvariantCulture);
        int I(int i)=>int.Parse(p[i]);
        var invested=bars.Keys.Where(j=>Qty(j)>0).ToArray();
        dividends+=invested.Sum(j=>Qty(j)*(decimal)bars[j].Dividend);
        decimal value=Portfolio.TotalPortfolioValue;
        if(day<plan.Length-1){
            var target=new Dictionary<int,double>();
            for(int i=1;i<=2;i++)
                if(I(i)<1848 && N(i+2)>0)target[I(i)]=target.GetValueOrDefault(I(i))+N(i+2);
            double cash=Math.Max(0,1-target.Values.Sum());
            bool systemic=false;
            if(day>0&&model!="PARI"){
                var last=plan[day-1].Split(',');
                double gap=target.Sum(x=>x.Value*prior[x.Key].Gap);
                systemic=(gap<=-.032&&double.Parse(last[9],CultureInfo.InvariantCulture)>=.70)||
                         (gap<=-.044&&double.Parse(last[10],CultureInfo.InvariantCulture)>=.75);
                foreach(var (id,g) in gates.ToArray())
                    if(day>=g.end || day>=g.first && prior[id].Confirm>=g.level)gates.Remove(id);
            }
            double f=1;
            if(I(11)==1&&!systemic&&I(12)>0)cd=0;
            if(systemic){f=.25;cd=3;}
            else if(cd>0){f=I(11)==2?(4-cd)*.25:.25;cd--;}
            if(model!="PARI")f=Math.Min(f,N(8));
            bool excluded=false;
            foreach(int j in gates.Keys)excluded|=target.Remove(j);
            if(excluded){
                double mass=cash+target.Values.Sum();
                if(mass>0)foreach(int j in target.Keys)target[j]/=mass;
                f*=mass;
            }
            if(model=="X"||model.EndsWith("O")){
                if(I(7)>0||day>=expiry)choice=0;
                int a=choice!=0?choice:day>=cooldown?I(6):0;
                double total=target.Values.Sum();
                bool apply=false;
                if(a<0&&total*f>1e-12){f*=.5;apply=true;}
                if(a>0&&!excluded&&target.Count==2&&target.ContainsKey(a-1)&&f>1e-12&&target[a-1]<total*2/3-1e-12){
                    target[a-1]=total*2/3;target[target.Keys.Single(j=>j!=a-1)]=total-target[a-1];apply=true;
                }
                if(apply&&choice==0){choice=a;expiry=day+5;cooldown=day+20;}
            }
            if(model=="PARI"&&I(7)>0)retry=true;
            if(retry||Math.Abs(f-previousFactor)>1e-12||target.Keys.Union(previous.Keys).Any(j=>Math.Abs(target.GetValueOrDefault(j)-previous.GetValueOrDefault(j))>1e-12))
                Rebalance(target,f,(double)value);
            foreach(int j in bars.Keys.Where(j=>Qty(j)>0).OrderBy(j=>j)){
                var b=bars[j];
                if(!b.Valid)continue;
                double barrier=b.Prev*(1-(model=="PARI"?1:(model=="X"||model.Contains("-A")?b.Distance:.055)));
                if(b.Open<=barrier || b.Low>0&&b.Low<=barrier){
                    double raw=Math.Min(b.Open,barrier);
                    Send(j,-Qty(j),raw*(1-slip),true);
                    bool deep=raw<=.92*b.Prev;
                    gates[j]=(day+(deep?4:2),day+(deep?7:4),(b.Prev+raw)/2);
                    if(I(5)==0)cd=3;
                    retry=true;
                }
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
