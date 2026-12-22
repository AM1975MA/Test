// ET196 da ET193. Ordini interi in sequenza e modalità di verifica D2. Unità contabili interne in decimillesimi.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <vector>

namespace {
constexpr double initial=10000., tol=1e-12;
// Stessa disposizione di _QUOTE in broker.py. Una lettura per titolo/seduta
// raccoglie i dati per valorizzazione, eseguibilità e stop.
struct Quote {
    double open, low, pc;
    uint8_t observed;
};
static_assert(sizeof(Quote)==32);
struct Market {
    int days, n;
    const Quote *quotes;
    const double *gap, *confirmation, *ud1, *uneg;
    const uint8_t *mode, *cooldown, *recovery;
};
struct Fill {
    int day, id;
    double price, quantity, fee;
    int stop;
};
struct Gate {
    int first=0, deadline=0;
    double level=0;
    bool pending=false;

    // Valuta solo al bisogno, includendo i segnali passati fuori dalla coppia.
    bool locked(int k, int lag, const Market& m, int id) {
        if (k>=deadline) return false;
        while (first<=k) {
            int h=first++-1-lag;
            if (h>=2 && m.confirmation[h*m.n+id]>=level) {
                deadline=0;
                return false;
            }
        }
        return true;
    }
    void stop(int k, double raw, double ref, bool fast) {
        bool deep=fast && raw<=.92*ref;
        first=k+(fast && !deep ? 2 : 4);
        deadline=k+(deep ? 7 : 4);
        level=.5*(ref+raw);
        pending=true;
    }
};

// Due titoli in ordine di indice, poi la cassa del piano (distinta dalla difensiva).
struct Pair {
    int id[2];
    double x[2], cash;
    double weight(int j) const {
        return j==id[0] ? x[0] : j==id[1] ? x[1] : 0.;
    }
    bool changed(const Pair& prev) const {
        if (std::abs(cash-prev.cash)>tol) return true;
        if (id[0]==prev.id[0] && id[1]==prev.id[1])
            return std::abs(x[0]-prev.x[0])>tol || std::abs(x[1]-prev.x[1])>tol;
        for (int i=0;i<2;++i)
            if (std::abs(x[i]-prev.weight(id[i]))>tol ||
                std::abs(prev.x[i]-weight(prev.id[i]))>tol) return true;
        return false;
    }
};

struct Trade { int id; double old, target; };
struct Budget {
    double ticket;
    Trade t[4];
    int n=0;
    double eps, impact;
    double charge(double eq) const {
        int count=0;
        double total=0;
        for (int i=0;i<n;++i) {
            double diff=std::abs(eq*t[i].target-t[i].old);
            if (diff>eps) { total+=diff; ++count; }
        }
        return count*ticket+impact*total;
    }
    double solve(double val) const {
        if (charge(val)==0.) return val;
        if (n*ticket>=val) return -1.;
        // Su un tratto a segni costanti il costo è affine. Individua l'ultimo
        // double ammissibile come in solve_budget, anche in caso di arrotondamento.
        double slope=0., offset=0.;
        for (int i=0;i<n;++i) {
            double sign=val*t[i].target>t[i].old ? 1. : -1.;
            slope+=sign*t[i].target;
            offset+=sign*t[i].old;
        }
        double eq=(val-n*ticket+impact*offset)/(1.+impact*slope);
        for (int i=0;i<5 && eq>0. && eq<=val;++i) {
            double fee=charge(eq);
            if (eq+fee>val) eq=std::nextafter(eq,0.);
            else {
                double next=std::nextafter(eq,val);
                if (next+charge(next)>val && std::abs(val-eq-fee)<=std::max(1e-8,val*1e-10))
                    return val-fee;
                eq=next;
            }
        }
        // Cambio di segno o ticket al limite di attivazione.
        double lo=0., hi=val;
        for (int i=0;i<65;++i) {
            double mid=(lo+hi)*.5;
            if (mid==lo || mid==hi) break;
            if (mid+charge(mid)>val) hi=mid; else lo=mid;
        }
        double fee=charge(lo);
        if(std::abs(val-lo-fee)<=std::max(1e-8,val*1e-10))return val-fee;
        // A una soglia di ticket la funzione discontinua può rendere inesatto
        // il solo bisezionamento. Risolvere la stessa equazione per iterazione,
        // partendo dal lato che addebita tutti i ticket. Mai ridurre le tariffe.
        double net=val-n*ticket;
        for(int iter=0;iter<50;++iter){
            double next=val-charge(net);
            if(next>0. && std::abs(next-net)<1e-14 && std::abs(val-next-charge(next))<1e-13){
                std::fprintf(stderr,"budget_fixed_point %.16g %.16g %.16g %.16g\n",val,lo,fee,next);
                return next;
            }
            net=next;
        }
        std::fprintf(stderr,"budget_failed %.16g %.16g %.16g\n",val,lo,fee);
        return -1.;
    }
};

struct Output {
    double *nav, *fees, *turnover, *exposure;
    int *orders, *stops, *reentry;
    Fill *fills;
    int count=0;
    void trade(int k, int id, double px, double notional, double cost, bool stop) {
        ++orders[k];
        stops[k]+=stop;
        fees[k]+=cost;
        turnover[k]+=std::abs(notional)/nav[k];
        if (fills) fills[count++]={k,id,px,notional/px,cost,stop};
    }
};
} // namespace

// Esito negativo: -(10 * giorno + codice). Nessuno stato condiviso tra conti.
extern "C" int run_et196(const Market* market, const int64_t* ids, const double* weights,
                      const void* dist, int64_t row_stride, int64_t col_stride,
                      int compact, int single, const double* g, int scenario, int fast, int shock,
                      double* data, int* counts, Fill* fills, const int* alert, const uint8_t* plan, int* action, int start, double capital, int whole, double ticketEUR, double margin, double impact, double friction, double* diag, const double* limits,const double* threshold, const double* intensity, double* factors, int monthly) {
    const Market& m=*market;
    const int D=m.days, N=m.n, cash=N-2, lag=scenario>>1;
    const double ticket=ticketEUR/initial;
    Output out{data,data+D,data+2*D,data+3*D,counts,counts+D,counts+2*D,fills};
    std::vector<Gate> gates(N);
    Pair held{{cash,cash},{0.,0.},0.}, executed=held;
    double executed_f=-1., free=0., defensive=0.;
    bool active=false; double lambda=1.;
    int cd=0, cooldown=0, choice=0, expiry=0;
    for (int k=start;k<D;++k) {
        const int row=k*N, h=k-lag;
        const Quote* quotes=m.quotes+row;
        double old[2]={held.x[0]*quotes[held.id[0]].open,held.x[1]*quotes[held.id[1]].open};
        double main=old[0]+old[1]+held.cash;
        double val=k==start ? capital/initial : main+free+defensive+defensive;
        if (!(val>0. && std::isfinite(val))) return -10*k-1;
        out.nav[k]=val*initial;
        if (k==D-1) break; // Ultima apertura di sola valorizzazione.

        if(h<0){free=val;continue;} // Prima seduta con ritardo, nessun segnale disponibile.
        Pair tar{{cash,cash},{0.,0.},1.};
        double cap=1.;
        if (h>=0) {
            cap=g[h];
            if (!(cap>=0. && cap<=1.)) return -10*k-2;
            for (int i=0;i<2;++i) {
                int64_t j=ids[2*h+i];
                double w=weights[2*h+i];
                if (j<0 || j>=N || !(w>=0. && w<=1.+tol)) return -10*k-3;
                if (j<cash && w>0.) {
                    if (i && j==tar.id[0]) tar.x[0]+=w;
                    else { tar.id[i]=int(j); tar.x[i]=w; }
                }
            }
            if (tar.id[0]>tar.id[1]) {
                std::swap(tar.id[0],tar.id[1]);
                std::swap(tar.x[0],tar.x[1]);
            }
            tar.cash=1.-(tar.x[0]+tar.x[1]);
            if (tar.cash < -1e-10) return -10*k-3;
            tar.cash=std::max(0.,tar.cash);
        }
        // PREVIOUS applicato dopo flussi.delayed. Il calendario degli eventi
        // non forza ribilanciamenti nella policy IMMEDIATE con selection_hook.
        bool systemic=false;
        if (shock && h>0 && (m.ud1[h-1]>=.70 || m.uneg[h-1]>=.75)) {
            const double* gap=m.gap+(h-1)*N;
            double pg=tar.x[0]*gap[tar.id[0]]+tar.x[1]*gap[tar.id[1]];
            systemic=(pg<=-.032 && m.ud1[h-1]>=.70) || (pg<=-.044 && m.uneg[h-1]>=.75);
        }
        int rule=h<0 ? 0 : m.cooldown[h];
        if (rule==1 && cd && !systemic && m.recovery[h]) cd=0;
        double f=1.;
        if (systemic) { f=.25; cd=3; }
        else if (cd) { f=rule==2 ? (4-cd)*.25 : .25; --cd; }
        f=std::min(f,cap);
        // EQ10. Solo il taglio aggregato. La barriera del singolo resta indipendente.
        if(f<1.){
            if(!active)lambda=intensity?intensity[h]:1.;
            active=true;
        }else {active=false;lambda=1.;}
        factors[3*k]=f;factors[3*k+1]=lambda;
        if(intensity)f=1.-lambda*(1.-f);
        factors[3*k+2]=f;
        bool excluded=false;
        for (int i=0;i<2;++i) {
            int j=tar.id[i];
            if (tar.x[i]>0. && gates[j].locked(k,lag,m,j)) {
                tar.x[i]=0.;
                excluded=true;
            }
        }
        if (excluded) {
            double mass=tar.x[0]+tar.x[1]+tar.cash;
            if (mass>0.) {
                tar.x[0]/=mass; tar.x[1]/=mass; tar.cash/=mass;
            }
            f*=mass;
        }
        // ET186. Il calendario da solo non genera ordini. Protezioni e blocchi hanno precedenza.
        if (h>=0) {
            if (plan[h] || h>=expiry) choice=0;
            const int cand=(h>=cooldown) ? alert[h] : 0;
            const int what=choice?choice:cand;
            bool apply=false;
            if (what<0 && (tar.x[0]+tar.x[1])*f>tol) {
                f*=.5; apply=true;
            } else if (what>0 && !excluded && tar.x[0]>tol && tar.x[1]>tol && f>tol) {
                const int ix=(tar.id[0]==what-1) ? 0 : (tar.id[1]==what-1 ? 1 : -1);
                const double mass=tar.x[0]+tar.x[1];
                if (ix>=0 && tar.x[ix]<mass*(2./3.)-tol) {
                    tar.x[ix]=mass*(2./3.);tar.x[1-ix]=mass-tar.x[ix];
                    apply=true;
                }
            }
            if (apply && !choice) {
                choice=what; expiry=h+5; cooldown=h+20;
                action[k]=what;
            }
        }
        bool reb=(monthly && plan[h]) || free>1e-14 || std::abs(executed_f-f)>tol || tar.changed(executed);
        if(monthly && plan[h])executed_f=-1.;
        if (reb) {
            for (int i=0;i<2;++i)
                if ((held.x[i]>0. && !quotes[held.id[i]].observed) ||
                    (tar.x[i]*f>0. && !quotes[tar.id[i]].observed)) reb=false;
            if(!reb){diag[13*k+2]=1;if(k==start)free=val;}
        }
        if (reb) {
            Budget b;b.ticket=ticket;
            b.eps=std::max(tol,val*1e-10);
            b.impact=impact;
            // Unione ordinata delle coppie, senza ticket sui due cash.
            int a=0, c=0;
            while (a<2 || c<2) {
                int j=std::min(a<2 ? held.id[a] : cash, c<2 ? tar.id[c] : cash);
                if (j==cash) break;
                double before=0., after=0.;
                if (a<2 && held.id[a]==j) before=old[a++];
                if (c<2 && tar.id[c]==j) after=tar.x[c++]*f;
                if (before>0. || after>0.) b.t[b.n++]={j,before,after};
            }
            double net=b.solve(val);
            if (!(net>0.)) return -10*k-4;
            if (whole) {
                // In euro. Stima iniziale del netto coi pesi teorici, poi cassa esatta.
                double money=val*initial, units[4]={},wanted[4]={},px[4]={};
                for(int i=0;i<b.n;++i){
                    px[i]=quotes[b.t[i].id].open;
                    if(!(px[i]>0.))return -10*k-5;
                    units[i]=std::round(b.t[i].old*initial/px[i]);
                    wanted[i]=std::floor(net*b.t[i].target*initial/px[i]);
                    money-=units[i]*px[i];
                }
                auto trade=[&](int i,double qty){
                    double amount=qty*px[i];
                    double fee=ticket*initial+impact*std::abs(amount);
                    if(threshold && -qty>threshold[row+b.t[i].id]+1.e-7)fee+=.005*std::abs(amount);
                    out.trade(k,b.t[i].id,px[i],amount,fee,false);
                    money-=amount+fee;units[i]+=qty;
                };
                for(int i=0;i<b.n;++i)
                    if(wanted[i]<units[i])trade(i,wanted[i]-units[i]);
                for(int r=0;r<2;++r){
                    int best=-1; double amount=0;
                    for(int i=0;i<b.n;++i){
                        double a=(wanted[i]-units[i])*px[i];
                        if(a>amount){amount=a;best=i;}
                    }
                    if(best<0)break;
                    const int i=best;
                    double req=wanted[i]-units[i];
                    double possible=std::max(0.,std::floor((money-ticket*initial)/(px[i]*(1.+impact+margin))));
                    double qty=std::min(possible,req);
                    if (limits){
                        double limit=limits[row+b.t[i].id];
                        if(qty>limit){
     diag[13*k+1]+=1;
     double *t=diag+13*k+3+r*5;
     t[0]=1+b.t[i].id;t[1]=units[i];t[2]=qty;t[3]=px[i];t[4]=limit;
    }
                        qty=std::min(qty,limit);
                    }
                    if(qty<req)diag[13*k]+=1;
                    if(qty>0)trade(i,qty);
                    wanted[i]=units[i];
                }
                if(money < -1e-6)return -10*k-7;
                held.cash=std::max(0.,money)/initial;
                main=held.cash;
                for(int i=0;i<2;++i){
                    int j=tar.id[i];held.id[i]=j;held.x[i]=0;
                    for(int r=0;r<b.n;++r)if(b.t[r].id==j)held.x[i]=units[r]/initial;
                    if(gates[j].pending && held.x[i]>0){
                        gates[j].pending=false;++out.reentry[k];
                    }
                    if(!limits && tar.x[i]*f>tol && held.x[i]==0)diag[13*k+1]+=1;
                    main+=held.x[i]*quotes[j].open;
                }
                defensive=0.;
            } else {
            for (int i=0;i<b.n;++i) {
                const auto& t=b.t[i];
                double diff=net*t.target-t.old;
                if (std::abs(diff)>b.eps)
                    out.trade(k,t.id,quotes[t.id].open,diff*initial,ticketEUR+impact*std::abs(diff)*initial,false);
            }
            main=0.;
            for (int i=0;i<2;++i) {
                int j=tar.id[i];
                double px=quotes[j].open;
                if (!(px>0. && std::isfinite(px))) return -10*k-5;
                double units=tar.x[i]*f*net/px;
                if (gates[j].pending && units>1e-14) {
                    gates[j].pending=false;
                    ++out.reentry[k];
                }
                held.id[i]=j;
                held.x[i]=units;
                main+=units*px;
            }
            held.cash=tar.cash*f*net;
            main+=held.cash;
            defensive=.5*(1.-f)*net;
            }
            free=0.;
            executed=tar;
            executed_f=f;
        }
        out.exposure[k]=main/(main+(defensive+defensive)+free);
        for (int i=0;i<2;++i) {
            int j=held.id[i];
            const auto& q=quotes[j];
            if (!held.x[i] || !q.observed) continue;
            double ref=q.pc, low=q.low;
            if (!(ref>0. && std::isfinite(ref))) return -10*k-5;
            int col=j;
            if (compact) {
                // In caso di cambio bloccato può restare un titolo fuori coppia.
                col=ids[2*h]==j ? 0 : ids[2*h+1]==j ? 1 : -1;
            }
            double d=.055;
            if (col>=0) {
                int64_t offset=h*row_stride+col*col_stride;
                d=single ? static_cast<const float*>(dist)[offset]
                         : static_cast<const double*>(dist)[offset];
            }
            if (!(d>=0. && d<=1.)) return -10*k-6;
            double barrier=ref*(1.-d);
            if (!(q.open<=barrier || (low>0. && low<=barrier))) continue;
            double raw=std::min(q.open,barrier), px=raw*(1.-friction);
            double proceeds=held.x[i]*px, fee=ticket+proceeds*impact;
            if(threshold && held.x[i]*initial>threshold[row+j]+1.e-7)fee+=.005*proceeds;
            out.trade(k,j,px,-proceeds*initial,fee*initial,true);
            free+=proceeds-fee;
            held.x[i]=0.;
            if (m.mode[h]==0) cd=3;
            gates[j].stop(k,raw,ref,fast);
        }
    }
    return out.count;
}
