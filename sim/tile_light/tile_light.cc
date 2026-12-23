// Light in a scintillator tile read by a sensor in a divot, no fibre. Tile: box with polished faces, thin air gap, reflector. The sensor sits on a board that is flush with the tile face, in an air-filled divot.
// g++ -O3 -march=native -fopenmp tile_light.cc -o tile_light ; reads one configuration per line from stdin: name side thick shape(0 cap,1 flat) rad depth active package height pde wrap(0 mirror,1 white) Rwrap Rboard attlen_mm rough nsens glued hole(half width of the square opening in the wrapper; 99 = whole divot open) N
#include <cmath>
#include <cstdio>
#include <iostream>
#include <random>
#include <string>
#include <vector>
#include <omp.h>
using namespace std; struct V { double x, y, z; }; static V operator+(V a, V b) { return {a.x+b.x, a.y+b.y, a.z+b.z}; } static V operator*(V a, double s) { return {a.x*s, a.y*s, a.z*s}; } static double dot(V a, V b) { return a.x*b.x+a.y*b.y+a.z*b.z; }
static V unit(V a) { return a * (1/sqrt(dot(a,a))); } using G = mt19937_64; static double U(G& g) { return uniform_real_distribution<double>(0,1)(g); }
static V iso(G& g) { double c=2*U(g)-1, s=sqrt(1-c*c), f=2*M_PI*U(g); return {s*cos(f), s*sin(f), c}; }
static V lam(V n, G& g) { V r = iso(g); V d = n + r * .999999; return unit(d); }                          // cosine law about n
// surface normal n points against d. true: transmitted, d becomes the refracted direction
static bool cross(V& d, V n, double n1, double n2, G& g) { double ci=-dot(d,n), e=n1/n2, k=1-e*e*(1-ci*ci); if (k<=0) { d = unit(d + n*(2*ci)); return false; }
  double ct=sqrt(k), rs=(n1*ci-n2*ct)/(n1*ci+n2*ct), rp=(n1*ct-n2*ci)/(n1*ct+n2*ci); if (U(g) < .5*(rs*rs+rp*rp)) { d = unit(d + n*(2*ci)); return false; } d = unit(d*e + n*(e*ci-ct)); return true; }
struct C { string name; double L,T; int shape; double a,dep,s,pk,h,pde; int wrap; double Rw,Rb,att,rough; int ns,glued; double hole; long N; };
static const double NS=1.58, EPS=1e-7;
int main() { C c; while (cin >> c.name >> c.L >> c.T >> c.shape >> c.a >> c.dep >> c.s >> c.pk >> c.h >> c.pde >> c.wrap >> c.Rw >> c.Rb >> c.att >> c.rough >> c.ns >> c.glued >> c.hole >> c.N) {
  vector<V> S; if (c.ns==1) S={{0,0,0}}; else if (c.ns==2) S={{-c.L/4,0,0},{c.L/4,0,0}}; else for (int i=0;i<4;i++) S.push_back({(i&1?1:-1)*c.L/4,(i&2?1:-1)*c.L/4,0}); if (c.ns==40) { S.clear(); for (int i=0;i<4;i++) S.push_back({(i&1?1:-1)*(c.L/2-10),(i&2?1:-1)*(c.L/2-10),0}); }
  double Rs=(c.a*c.a+c.dep*c.dep)/(2*c.dep), zc=c.T-c.dep+Rs, H=c.L/2; const int B=10; vector<double> hit(B*B,0), thr(B*B,0); double tot=0;       // sphere centre above the face
  #pragma omp parallel reduction(+:tot)
  { G g(1234+977*omp_get_thread_num()); vector<double> h(B*B,0), t(B*B,0);
    #pragma omp for schedule(static)
    for (long i=0;i<c.N;i++) { V p; auto incav=[&](V q,int&k){ for (k=0;k<(int)S.size();k++) { double x=q.x-S[k].x,y=q.y-S[k].y,r2=x*x+y*y; if (!c.glued && (c.shape? (r2<c.a*c.a&&q.z>c.T-c.dep) : (r2+(q.z-zc)*(q.z-zc)<Rs*Rs))) return true; } return false; }; int k;
      do p={(U(g)-.5)*c.L,(U(g)-.5)*c.L,U(g)*c.T}; while (incav(p,k)); int b=min(B-1,int((p.x+H)/c.L*B))*B+min(B-1,int((p.y+H)/c.L*B)); t[b]++; V d=iso(g); double w=0;
      for (int n=0;n<4000;n++) {                                                                       // in the plastic
        double tx=((d.x>0?H:-H)-p.x)/d.x, ty=((d.y>0?H:-H)-p.y)/d.y, tz=((d.z>0?c.T:0)-p.z)/d.z, m=min(tx,min(ty,tz)); V nn = m==tx? V{d.x>0?-1.:1.,0,0} : m==ty? V{0,d.y>0?-1.:1.,0} : V{0,0,d.z>0?-1.:1.}; int cav=-1;
        if (!c.glued) for (int q=0;q<(int)S.size();q++) { V o{p.x-S[q].x,p.y-S[q].y,p.z}; if (!c.shape) { V u{o.x,o.y,o.z-zc}; double bb=dot(u,d), cc=dot(u,u)-Rs*Rs, D=bb*bb-cc; if (D>0) { double s=-bb-sqrt(D); if (s>EPS&&s<m) { m=s; cav=q; V x=u+d*s; nn=unit(x); } } }
          else { double A=d.x*d.x+d.y*d.y, bb=o.x*d.x+o.y*d.y, cc=o.x*o.x+o.y*o.y-c.a*c.a, D=bb*bb-A*cc; if (D>0&&A>0) { double s=(-bb-sqrt(D))/A; if (s>EPS&&s<m&&o.z+d.z*s>c.T-c.dep) { m=s; cav=q; V x=o+d*s; nn=unit(V{x.x,x.y,0}); } }
            if (d.z>0) { double s=(c.T-c.dep-o.z)/d.z; V x=o+d*s; if (s>EPS&&s<m&&x.x*x.x+x.y*x.y<c.a*c.a) { m=s; cav=q; nn={0,0,-1}; } } } }
        if (U(g) > exp(-m/c.att)) break; p=p+d*m;
        if (cav<0) { if (c.glued&&nn.z==-1) { bool on=false; for (auto&q:S) if (fabs(p.x-q.x)<c.s/2&&fabs(p.y-q.y)<c.s/2) on=true; if (on) { if (U(g)<c.pde) w=1; break; } }
          if (c.rough>0&&U(g)<c.rough) { if (U(g)>c.Rw) break; d=lam(nn,g); p=p+d*EPS; continue; }                             // a flaw in the surface: scattered
          if (cross(d,nn,NS,1,g)) { bool dead=false; for (;;) { if (U(g)>c.Rw) { dead=true; break; } if (c.wrap) d=lam(nn,g); else d=d+nn*(-2*dot(d,nn)); V m2=nn*-1; if (cross(d,m2,1,NS,g)) break; } if (dead) break; }
          p=p+nn*1e-6; continue; }
        if (!cross(d,nn,NS,1,g)) { p=p+nn*1e-6; continue; } p=p+nn*-1e-6; bool dead=false, back=false;                        // in the divot
        for (int j=0;j<400&&!dead&&!back;j++) { V o{p.x-S[cav].x,p.y-S[cav].y,p.z}; double s=1e9; int what=0; V n2{0,0,0};
          if (!c.shape) { V u{o.x,o.y,o.z-zc}; double bb=dot(u,d), D=bb*bb-dot(u,u)+Rs*Rs; if (D>0) { double q=-bb+sqrt(D); if (q>EPS) { s=q; what=1; V x=u+d*q; n2=unit(x)*-1; } } }
          else { double A=d.x*d.x+d.y*d.y, bb=o.x*d.x+o.y*d.y, D=bb*bb-A*(o.x*o.x+o.y*o.y-c.a*c.a); if (A>0&&D>0) { double q=(-bb+sqrt(D))/A; if (q>EPS) { s=q; what=1; V x=o+d*q; n2=unit(V{-x.x,-x.y,0}); } } if (d.z<0) { double q=(c.T-c.dep-o.z)/d.z; if (q>EPS&&q<s) { s=q; what=1; n2={0,0,1}; } } }
          if (d.z>0) { double q=(c.T-o.z)/d.z; if (q>EPS&&q<s) { s=q; what=2; n2={0,0,-1}; } double z=c.T-c.h; q=(z-o.z)/d.z; V x=o+d*q; if (q>EPS&&q<s&&fabs(x.x)<c.pk/2&&fabs(x.y)<c.pk/2) { s=q; n2={0,0,-1}; what = fabs(x.x)<c.s/2&&fabs(x.y)<c.s/2 ? 4 : 3; } }
          for (int ax=0;ax<2;ax++) { double dd=ax?d.y:d.x, oo=ax?o.y:o.x; if (dd==0) continue; double f=dd>0?-c.pk/2:c.pk/2, q=(f-oo)/dd; if (q>EPS&&q<s) { V x=o+d*q; double ot=ax?x.x:x.y; if (fabs(ot)<c.pk/2&&x.z>c.T-c.h) { s=q; what=3; n2= ax? V{0,dd>0?-1.:1.,0} : V{dd>0?-1.:1.,0,0}; } } }
          if (!what) { dead=true; break; } p=p+d*s;
          if (what==4) { if (U(g)<c.pde) { w=1; dead=true; } else if (U(g)<.15) d=d+n2*(-2*dot(d,n2)); else dead=true; }          // detection efficiency already counts the window's own reflection
          else if (what>1) { bool open=fabs(p.x-S[cav].x)<c.hole&&fabs(p.y-S[cav].y)<c.hole; if (what==2&&!open) { if (U(g)>c.Rw) dead=true; else if (c.wrap) d=lam(n2,g); else d=d+n2*(-2*dot(d,n2)); } else if (U(g)>(what==2?c.Rb:.5)) dead=true; else d=lam(n2,g); }
          else if (cross(d,n2,1,NS,g)) { back=true; p=p+n2*-1e-6; continue; } p=p+n2*1e-6; }
        if (dead) break; }
      h[b]+=w; tot+=w; }
    #pragma omp critical
    for (int q=0;q<B*B;q++) { hit[q]+=h[q]; thr[q]+=t[q]; } }
  double m=tot/c.N, v=0, lo=1e9, hi=0; for (int q=0;q<B*B;q++) { double r=hit[q]/thr[q]/m; v+=(r-1)*(r-1); lo=min(lo,r); hi=max(hi,r); } printf("%s %.6g %.4f %.3f %.3f %.3g\n",c.name.c_str(),m,sqrt(v/(B*B)),lo,hi,m/sqrt(tot)); fflush(stdout); } }
