// C interface for Python (ctypes).
#include "pilot.h"
#include <cstring>
#include <string>
using namespace kmt;
struct H { Pilot P; std::vector<Checkpoint> all; };
extern "C" {
void* kmt_new() { return new H(); }
void kmt_free(void* h) { delete (H*)h; }
int kmt_version() { return 59; }
int kmt_set(void* h_, const char* k, double v) { H* h = (H*)h_; Params& m = h->P.mp; PilotParams& p = h->P.pp; std::string s(k);
#define X(n, f) if (s == n) { f = v; return 1; }
  X("load",m.load) X("vmax",m.vmax) X("wmax",m.wmax) X("hold",m.hold) X("tol_r",m.tol_r) X("tol_a",m.tol_a) X("tol_l",m.tol_l) X("tap_r",m.tap_r) X("tap_a",m.tap_a) X("end_v",m.end_v) X("end_w",m.end_w) X("mu_end",m.mu_end)
  X("lo_x",m.lo[0]) X("lo_y",m.lo[1]) X("lo_z",m.lo[2]) X("hi_x",m.hi[0]) X("hi_y",m.hi[1]) X("hi_z",m.hi[2])
  X("hold_first",p.hold_first) X("need",p.need) X("post",p.post) X("sing_a",p.sing_a) X("sing_post",p.sing_post) X("first_r",p.first_r) X("first_a",p.first_a) X("retry_gain",p.retry_gain) X("rho",m.rho) X("post_r",p.post_r) X("post_a",p.post_a) X("extend",p.extend) X("rep_r",p.rep_r) X("rep_a",p.rep_a) X("period",p.period) X("delta",p.delta) X("d_time",p.d_time) X("d_wn",p.d_wn) X("nav_delay",p.nav_delay) X("slow_s",p.slow_s) X("latency",p.test_latency)
  X("kp_wn",p.kp_wn) X("ka_wn",p.ka_wn) X("ctl_load",p.ctl_load) X("wt",p.wt)
#undef X
  if (s == "horizon") { p.horizon = (int)v; return 1; } if (s == "nfree") { m.nfree = (int)v; return 1; } if (s == "nwin") { m.nwin = (int)v; return 1; } if (s == "async") { h->P.async = v != 0; return 1; } return 0; }
void kmt_add_cp(void* h_, int id, const double* p, const double* marker, const double* q) { Checkpoint c; c.id = id; for (int k=0;k<3;k++) { c.p[k]=p[k]; c.marker[k]=marker[k]; } for (int k=0;k<4;k++) c.q[k]=q[k]; c.q = qnorm(c.q); c.r3=.1; c.c3=c.l3=10; ((H*)h_)->all.push_back(c); }
// order the checkpoints (goal last); returns the planned time, fills ids
double kmt_order(void* h_, const double* p, const double* q, int* ids) { H* h = (H*)h_; h->P.set_course(h->all); State x; for (int k=0;k<3;k++) x.p[k]=p[k]; for (int k=0;k<4;k++) x.q[k]=q[k]; x.v=x.w=mk(0,0,0); double T = 0; std::vector<int> o = h->P.plan_order(x, &T); for (size_t i=0;i<o.size();i++) ids[i]=o[i]; return T; }
int kmt_start(void* h_, double now, const double* p, const double* q, const int* ids, int n, const double* bias) { H* h = (H*)h_; std::vector<Checkpoint> c; for (int i=0;i<n;i++) for (auto& a : h->all) if (a.id == ids[i]) c.push_back(a); h->P.set_course(c); h->P.set_bias(mk(bias[0],bias[1],bias[2])); Q4 qq = {{q[0],q[1],q[2],q[3]}}; return h->P.start(now, mk(p[0],p[1],p[2]), qq); }
// nav: p3 q4 v3 w3; out: F3 T3 err_p err_a eta push3; returns id to report or -1
int kmt_tick(void* h_, double now, double stamp, const double* a, double* o) { H* h = (H*)h_; Q4 q = {{a[3],a[4],a[5],a[6]}}; Tick t = h->P.tick(now, mk(a[0],a[1],a[2]), q, mk(a[7],a[8],a[9]), mk(a[10],a[11],a[12]), stamp);
  for (int k=0;k<3;k++) { o[k]=t.F[k]; o[3+k]=t.T[k]; o[9+k]=h->P.push()[k]; } o[6]=t.err_p; o[7]=t.err_a; o[8]=h->P.eta(now); return t.report; }
void kmt_verdict(void* h, double now, int id, int ok) { ((H*)h)->P.verdict(now, id, ok != 0); }
void kmt_skip(void* h, int id) { ((H*)h)->P.skip(id); }
void kmt_hold(void* h) { ((H*)h)->P.hold_here(); }
int kmt_finish_ok(void* h, double now) { return ((H*)h)->P.finish_ok(now); }
int kmt_remaining(void* h) { return ((H*)h)->P.remaining(); }
int kmt_current(void* h) { return ((H*)h)->P.current(); }
void kmt_stats(void* h_, double* o) { Pilot& p = ((H*)h_)->P; o[0]=p.n_solve; o[1]=p.n_fail; o[2]=p.ms_max; o[3]=p.n_solve ? p.ms_sum/p.n_solve : 0; }
}
