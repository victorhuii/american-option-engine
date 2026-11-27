#include <algorithm>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

using Vec=std::vector<double>;
void require(bool ok,const std::string& error){if(!ok)throw std::runtime_error(error);}
struct Inputs {double spot=100,strike=100,rate=.05,yield=0,volatility=.2,tenor=1,upper=400,tolerance=1e-10,omega=1.2;int space=400,time=400,max_iterations=10000;std::string style="american",solver="policy";bool grid=false;};
struct Tri {Vec lower,diagonal,upper;};
Vec multiply(const Tri& a,const Vec& x){Vec result(x.size());for(size_t i=0;i<x.size();++i){result[i]=a.diagonal[i]*x[i];if(i)result[i]+=a.lower[i]*x[i-1];if(i+1<x.size())result[i]+=a.upper[i]*x[i+1];}return result;}
Vec thomas(const Tri& a,Vec rhs){Vec d=a.diagonal;for(size_t i=1;i<d.size();++i){require(std::abs(d[i-1])>1e-15,"singular tridiagonal pivot");double m=a.lower[i]/d[i-1];d[i]-=m*a.upper[i-1];rhs[i]-=m*rhs[i-1];}require(std::abs(d.back())>1e-15,"singular final pivot");rhs.back()/=d.back();for(size_t i=d.size()-1;i>0;--i){require(std::abs(d[i-1])>1e-15,"singular reverse pivot");rhs[i-1]=(rhs[i-1]-a.upper[i-1]*rhs[i])/d[i-1];}return rhs;}
double residual(const Tri& a,const Vec& x,const Vec& rhs,const Vec& payoff,bool american){auto ax=multiply(a,x);double maximum=0;for(size_t i=0;i<x.size();++i){double r=american?std::min(ax[i]-rhs[i],x[i]-payoff[i]):ax[i]-rhs[i];require(std::isfinite(r),"nonfinite solver residual");maximum=std::max(maximum,std::abs(r));}return maximum;}
struct Diagnostics {uint64_t work=0,iterations=0;int maximum_iterations=0;double maximum_residual=0;};
void budget(Diagnostics& d,size_t n){d.work+=n;require(d.work<=200000000ULL,"numerical work limit exceeded");}
Vec lcp(const Tri& a,const Vec& rhs,const Vec& payoff,Vec x,const Inputs& p,Diagnostics& diagnostics){
    double tolerance=p.tolerance*p.strike;
    for(int iteration=0;iteration<=p.max_iterations;++iteration){
        budget(diagnostics,x.size());double r=residual(a,x,rhs,payoff,true);
        if(r<=tolerance){diagnostics.maximum_residual=std::max(diagnostics.maximum_residual,r);diagnostics.maximum_iterations=std::max(diagnostics.maximum_iterations,iteration);diagnostics.iterations+=static_cast<uint64_t>(iteration);return x;}
        require(iteration<p.max_iterations,"LCP failed to reach residual tolerance");
        if(p.solver=="policy"){
            auto ax=multiply(a,x);Tri selected=a;Vec right=rhs;
            for(size_t i=0;i<x.size();++i){if(ax[i]-rhs[i]>x[i]-payoff[i]){selected.lower[i]=0;selected.upper[i]=0;selected.diagonal[i]=1;right[i]=payoff[i];}}
            x=thomas(selected,right);
        }else{
            for(size_t i=0;i<x.size();++i){double off=0;if(i)off+=a.lower[i]*x[i-1];if(i+1<x.size())off+=a.upper[i]*x[i+1];double proposed=x[i]+p.omega*((rhs[i]-off)/a.diagonal[i]-x[i]);x[i]=std::max(payoff[i],proposed);}
        }
    }
    throw std::runtime_error("unreachable LCP termination");
}
void validate(const Inputs& p){
    for(double v:{p.spot,p.strike,p.rate,p.yield,p.volatility,p.tenor,p.upper,p.tolerance,p.omega})require(std::isfinite(v),"nonfinite numeric input");
    require(p.spot>0 && p.spot<=1e6 && p.strike>0 && p.strike<=1e6,"positive spot/strike <=1e6 required");require(p.rate>=0 && p.rate<=.3 && p.yield>=0 && p.yield<=.3,"rate/yield must be in [0,.3]");require(p.volatility>=.01 && p.volatility<=2 && p.tenor>=1e-4 && p.tenor<=10,"volatility or tenor outside supported range");require(p.upper>=1.5*std::max(p.spot,p.strike) && p.upper<=1e8,"upper domain must cover spot/strike with margin");require(p.space>=40 && p.space<=4000 && p.time>=4 && p.time<=10000 && uint64_t(p.space)*uint64_t(p.time)<=5000000,"grid exceeds supported bounds");require(p.tolerance>=1e-13 && p.tolerance<=1e-5 && p.omega>0 && p.omega<2,"invalid tolerance or relaxation");require(p.strike/(p.upper/p.space)>=10 && p.spot/(p.upper/p.space)>=1,"spatial grid does not resolve strike/spot");require(p.max_iterations>=1 && p.max_iterations<=20000,"invalid iteration bound");require(p.style=="american"||p.style=="european","style must be american or european");require(p.solver=="policy"||p.solver=="psor","solver must be policy or psor");
}
struct Result {Vec values,boundary_time,boundary_spot;Diagnostics diagnostics;double value=0,delta=0,gamma=0,elapsed=0;int upwind_nodes=0;};
Result price(const Inputs& p){
    validate(p);auto started=std::chrono::steady_clock::now();Result result;size_t n=static_cast<size_t>(p.space-1);double ds=p.upper/p.space,dt=p.tenor/p.time;bool american=p.style=="american";Vec payoff(n),v(n),left(n),right(n),center(n);
    for(size_t j=0;j<n;++j){double i=static_cast<double>(j+1);payoff[j]=std::max(p.strike-i*ds,0.);v[j]=payoff[j];double diffusion=.5*p.volatility*p.volatility*i*i,drift=(p.rate-p.yield)*i;
        if(diffusion>=.5*std::abs(drift)){left[j]=diffusion-.5*drift;right[j]=diffusion+.5*drift;}else{left[j]=diffusion+std::max(-drift,0.);right[j]=diffusion+std::max(drift,0.);++result.upwind_nodes;}
        center[j]=-left[j]-right[j]-p.rate;
    }
    double elapsed_time=0;
    auto advance=[&](double step,double theta){
        double old_lower=american?p.strike:p.strike*std::exp(-p.rate*elapsed_time);double next_time=elapsed_time+step;double new_lower=american?p.strike:p.strike*std::exp(-p.rate*next_time);Tri a{Vec(n),Vec(n),Vec(n)};Vec rhs(n);
        for(size_t j=0;j<n;++j){a.lower[j]=-theta*step*left[j];a.diagonal[j]=1-theta*step*center[j];a.upper[j]=-theta*step*right[j];rhs[j]=(1+(1-theta)*step*center[j])*v[j];if(j)rhs[j]+=(1-theta)*step*left[j]*v[j-1];if(j+1<n)rhs[j]+=(1-theta)*step*right[j]*v[j+1];}
        rhs[0]+=step*left[0]*((1-theta)*old_lower+theta*new_lower);a.lower[0]=0;a.upper.back()=0;
        if(american)v=lcp(a,rhs,payoff,v,p,result.diagnostics);else{v=thomas(a,rhs);budget(result.diagnostics,n);double r=residual(a,v,rhs,payoff,false);require(r<=p.tolerance*p.strike,"European residual tolerance not reached");result.diagnostics.maximum_residual=std::max(result.diagnostics.maximum_residual,r);}
        elapsed_time=next_time;
        if(american){double frontier=0;for(size_t j=0;j<n;++j){if(payoff[j]>0 && std::abs(v[j]-payoff[j])<=p.tolerance*p.strike*10)frontier=(j+1)*ds;}result.boundary_time.push_back(elapsed_time);result.boundary_spot.push_back(frontier);}
    };
    // Four backward-Euler half steps replace the first two full intervals.
    for(int k=0;k<4;++k)advance(dt/2,1.);
    for(int k=2;k<p.time;++k)advance(dt,.5);
    result.values.resize(static_cast<size_t>(p.space+1));result.values[0]=american?p.strike:p.strike*std::exp(-p.rate*p.tenor);std::copy(v.begin(),v.end(),result.values.begin()+1);result.values.back()=0;
    int j=std::clamp(static_cast<int>(std::lround(p.spot/ds)),1,p.space-1);double displacement=p.spot-j*ds;double d=(result.values[static_cast<size_t>(j+1)]-result.values[static_cast<size_t>(j-1)])/(2*ds);double g=(result.values[static_cast<size_t>(j+1)]-2*result.values[static_cast<size_t>(j)]+result.values[static_cast<size_t>(j-1)])/(ds*ds);
    result.value=result.values[static_cast<size_t>(j)]+d*displacement+.5*g*displacement*displacement;result.delta=d+g*displacement;result.gamma=g;result.elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-started).count();return result;
}
double scalar(const std::string& s){size_t used=0;double v=std::stod(s,&used);require(used==s.size(),"invalid numeric syntax");return v;}
int integer(const std::string& s){double value=scalar(s);require(std::isfinite(value) && value==std::floor(value) && value>=0 && value<=10000000,"invalid bounded integer");return static_cast<int>(value);}
int main(int argc,char**argv){
    try{
        Inputs p;for(int i=1;i<argc;++i){std::string a=argv[i];if(a=="--grid"){p.grid=true;continue;}require(i+1<argc,"missing option value");std::string s=argv[++i];if(a=="--style")p.style=s;else if(a=="--solver")p.solver=s;else if(a=="--space")p.space=integer(s);else if(a=="--time")p.time=integer(s);else if(a=="--max-iterations")p.max_iterations=integer(s);else if(a=="--spot")p.spot=scalar(s);else if(a=="--strike")p.strike=scalar(s);else if(a=="--rate")p.rate=scalar(s);else if(a=="--yield")p.yield=scalar(s);else if(a=="--volatility")p.volatility=scalar(s);else if(a=="--tenor")p.tenor=scalar(s);else if(a=="--upper")p.upper=scalar(s);else if(a=="--tolerance")p.tolerance=scalar(s);else if(a=="--omega")p.omega=scalar(s);else throw std::runtime_error("unknown option");}
        auto r=price(p);std::cout<<std::setprecision(15)<<"{\"parameters\":{\"spot\":"<<p.spot<<",\"strike\":"<<p.strike<<",\"rate\":"<<p.rate<<",\"yield\":"<<p.yield<<",\"volatility\":"<<p.volatility<<",\"tenor_years\":"<<p.tenor<<",\"upper_domain\":"<<p.upper<<",\"normalized_tolerance\":"<<p.tolerance<<",\"omega\":"<<p.omega<<",\"max_iterations\":"<<p.max_iterations<<"},\"style\":\""<<p.style<<"\",\"solver\":\""<<p.solver<<"\",\"value\":"<<r.value<<",\"delta\":"<<r.delta<<",\"gamma\":"<<r.gamma<<",\"space_intervals\":"<<p.space<<",\"full_time_intervals\":"<<p.time<<",\"actual_time_steps\":"<<p.time+2<<",\"maximum_normalized_residual\":"<<r.diagnostics.maximum_residual/p.strike<<",\"maximum_lcp_iterations\":"<<r.diagnostics.maximum_iterations<<",\"total_lcp_iterations\":"<<r.diagnostics.iterations<<",\"residual_node_evaluations\":"<<r.diagnostics.work<<",\"upwind_nodes\":"<<r.upwind_nodes<<",\"elapsed_seconds\":"<<r.elapsed<<",\"hypothetical_model\":true";
        if(p.grid){std::cout<<",\"grid\":[";for(size_t i=0;i<r.values.size();++i){if(i)std::cout<<',';std::cout<<"["<<i*p.upper/p.space<<','<<r.values[i]<<']';}std::cout<<"],\"exercise_frontier\":[";for(size_t i=0;i<r.boundary_time.size();++i){if(i)std::cout<<',';std::cout<<'['<<r.boundary_time[i]<<','<<r.boundary_spot[i]<<']';}std::cout<<']';}
        std::cout<<"}\n";return 0;
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 2;}
}
