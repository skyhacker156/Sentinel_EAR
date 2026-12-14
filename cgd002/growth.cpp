// CGD-002. C++17, deterministic finite-state probability propagation.
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;

constexpr int N=1000;
struct Mass { double w=0,l=0; double sum() const {return w+l;} };
struct Law {
    double ww,lw,wl,ll;
    Law(double p,double rho) {
        lw=p*(1-rho); ww=lw+rho; wl=1-ww; ll=1-lw;
    }
    Mass step(Mass left,Mass same) const {
        return {left.w*ww+left.l*lw,same.w*wl+same.l*ll};
    }
};
void check(bool ok) { if(!ok) throw runtime_error("numerical check failed"); }
bool horizon(int t) {return t==100 || t==250 || t==N;}

// Live win counts form an interval. Remove mass only at monitored barriers.
struct Walk {
    vector<Mass> v=vector<Mass>(N+2);
    int low=0,high=0;
    double down=0,up=0;
    Walk(double p) {v[0]={p,1-p};}
    void advance(Law law,int lower,int upper) {
        if(low>high) return;
        ++high;
        for(int k=high;k>=low;--k)
            v[k]=law.step(k==low ? Mass{} : v[k-1],v[k]);
        while(low<=high && low<=lower) {down+=v[low].sum(); v[low++]={};}
        while(low<=high && high>=upper) {up+=v[high].sum(); v[high--]={};}
    }
    double live() const {
        double s=0;
        for(int k=low;k<=high;k++) s+=v[k].sum();
        check(abs(s+up+down-1)<2e-11);
        return s;
    }
};

void run(double p,double b,double f,double c,double rho) {
    Law law(p,rho);
    double u=log1p(f*(b-c)),d=log1p(-f*(1+c)),g=p*u+(1-p)*d;
    Walk full(p),floorOnly(p),a(p),z(p),pairA(p),pairZ(p);
    Mass mean{100*p,100*(1-p)};
    for(int t=1;t<=N;t++) {
        // k wins at time t gives log wealth relative to start t*d+k*(u-d).
        int lo=floor((log(.75+1e-11)-t*d)/(u-d));
        int hi=ceil((log(1.5-1e-11)-t*d)/(u-d));
        int top=ceil((log(2.-1e-11)-t*d)/(u-d));
        full.advance(law,-1,N+1);
        floorOnly.advance(law,lo,N+1);
        a.advance(law,-1,hi);
        z.advance(law,-1,top);
        pairA.advance(law,lo,hi);
        pairZ.advance(law,lo,top);
        mean=law.step(mean,mean);
        mean.w*=exp(u); mean.l*=exp(d);
        if(!horizon(t)) continue;
        full.live(); floorOnly.live(); a.live(); z.live();
        double cdf=0,med=0,avg=0,lg=0;
        for(int k=0;k<=t;k++) {
            double m=full.v[k].sum(),x=k*u+(t-k)*d,w=100*exp(x);
            cdf+=m; avg+=w*m; lg+=x*m;
            if(!med && cdf>=.5) med=w;
        }
        check(abs(avg/mean.sum()-1)<2e-10 && abs(lg-t*g)<1e-9);
        if(!rho) check(abs(avg/(100*pow(1+f*(p*(1+b)-1-c),t))-1)<1e-9);
        check(a.up+1e-12>=z.up && floorOnly.down+1e-12>=pairZ.down);
        check(pairZ.down+1e-12>=pairA.down && pairA.up<=a.up+1e-12 && pairZ.up<=z.up+1e-12);
        if(b==1.5 && f==.05 && !rho && !c && t==100 && (p==.45 || p==.5)) {
            check(abs(pairA.up-(p==.45?.600616:.828255))<.00000051);
            check(abs(pairA.down-(p==.45?.363214:.158971))<.00000051);
        }
        cout<<p<<','<<b<<','<<f<<','<<c<<','<<rho<<','<<t<<','<<g<<','<<t*g<<','
            <<-d/(u-d)<<','<<med<<','<<mean.sum()<<','<<floorOnly.down<<','<<a.up<<','<<z.up
            <<','<<pairA.up<<','<<pairA.down<<','<<pairA.live()
            <<','<<pairZ.up<<','<<pairZ.down<<','<<pairZ.live()<<'\n';
    }
}
int main() {
    cout<<setprecision(12)<<"p,b,f,c,rho,n,g,ng,p_zero,median,mean,hit75,hit150,hit200,"
        "first150,floor150,open150,first200,floor200,open200\n";
    for(double p:{.35,.40,.45,.50,.55,.60,.65})
    for(double b:{.5,1.,1.5,2.,3.})
    for(double f:{.0025,.005,.01,.02,.05,.10})
    for(double c:{0.,.1,.25,.5})
    for(double rho:{0.,.2}) run(p,b,f,c,rho);
}
