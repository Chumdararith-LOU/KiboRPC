// Minimum-time flight for Int-Ball2: multiple shooting + primal-dual interior point + Riccati.
// Plain C++14, no external libraries.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstring>
#include <vector>

namespace kmt {

const int NX = 13;   // tangent state: dp(3) dtheta(3, body) dv(3) dw(3) dh(1)
const int NU = 7;    // Fx Fy Fz [0.1 N], Tx Ty Tz [5 mN m], h of the next free segment [s]
const int NPAIR = 28;
const double MASS = 3.216;
const double INER[3] = {0.0136245, 0.0139967, 0.0130568};
const double UF = 0.1, UT = 0.005;
const double FMAX = 0.06;

// ---------------------------------------------------------------- small vector / quaternion helpers
struct V3 { double x[3]; double& operator[](int i) { return x[i]; } double operator[](int i) const { return x[i]; } };
inline V3 mk(double a, double b, double c) { V3 r; r.x[0] = a; r.x[1] = b; r.x[2] = c; return r; }
inline V3 operator+(const V3& a, const V3& b) { return mk(a[0]+b[0], a[1]+b[1], a[2]+b[2]); }
inline V3 operator-(const V3& a, const V3& b) { return mk(a[0]-b[0], a[1]-b[1], a[2]-b[2]); }
inline V3 operator*(double s, const V3& a) { return mk(s*a[0], s*a[1], s*a[2]); }
inline double dot(const V3& a, const V3& b) { return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; }
inline V3 cross(const V3& a, const V3& b) { return mk(a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]); }
inline double norm(const V3& a) { return std::sqrt(dot(a, a)); }
struct Q4 { double x[4]; double& operator[](int i) { return x[i]; } double operator[](int i) const { return x[i]; } }; // x y z w
inline Q4 qnorm(Q4 q) { double n = std::sqrt(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]+q[3]*q[3]); if (n < 1e-12) { Q4 i = {{0,0,0,1}}; return i; } for (int k=0;k<4;k++) q[k]/=n; return q; }
inline Q4 qconj(const Q4& q) { Q4 r = {{-q[0],-q[1],-q[2],q[3]}}; return r; }
inline Q4 qmul(const Q4& a, const Q4& b) {
  Q4 r = {{a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],
           a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]}}; return r; }
inline Q4 qexp(const V3& v) { double a = norm(v); double s = a < 1e-8 ? 0.5 - a*a/48.0 : std::sin(0.5*a)/a; Q4 r = {{s*v[0], s*v[1], s*v[2], std::cos(0.5*a)}}; return r; }
inline V3 qlog(Q4 q) { if (q[3] < 0) for (int k=0;k<4;k++) q[k]=-q[k]; double s = std::sqrt(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]); if (s < 1e-9) return mk(2*q[0],2*q[1],2*q[2]); double k = 2.0*std::atan2(s,q[3])/s; return mk(k*q[0],k*q[1],k*q[2]); }
struct M3 { double m[3][3]; };
inline M3 rot(const Q4& q) { M3 r; double x=q[0],y=q[1],z=q[2],w=q[3];
  r.m[0][0]=1-2*(y*y+z*z); r.m[0][1]=2*(x*y-z*w); r.m[0][2]=2*(x*z+y*w);
  r.m[1][0]=2*(x*y+z*w); r.m[1][1]=1-2*(x*x+z*z); r.m[1][2]=2*(y*z-x*w);
  r.m[2][0]=2*(x*z-y*w); r.m[2][1]=2*(y*z+x*w); r.m[2][2]=1-2*(x*x+y*y); return r; }
inline V3 mul(const M3& a, const V3& v) { return mk(a.m[0][0]*v[0]+a.m[0][1]*v[1]+a.m[0][2]*v[2], a.m[1][0]*v[0]+a.m[1][1]*v[1]+a.m[1][2]*v[2], a.m[2][0]*v[0]+a.m[2][1]*v[1]+a.m[2][2]*v[2]); }
inline V3 tmul(const M3& a, const V3& v) { return mk(a.m[0][0]*v[0]+a.m[1][0]*v[1]+a.m[2][0]*v[2], a.m[0][1]*v[0]+a.m[1][1]*v[1]+a.m[2][1]*v[2], a.m[0][2]*v[0]+a.m[1][2]*v[1]+a.m[2][2]*v[2]); }
inline M3 mm(const M3& a, const M3& b) { M3 r; for (int i=0;i<3;i++) for (int j=0;j<3;j++) r.m[i][j]=a.m[i][0]*b.m[0][j]+a.m[i][1]*b.m[1][j]+a.m[i][2]*b.m[2][j]; return r; }
inline M3 tr(const M3& a) { M3 r; for (int i=0;i<3;i++) for (int j=0;j<3;j++) r.m[i][j]=a.m[j][i]; return r; }
inline M3 skew(const V3& v) { M3 r = {{{0,-v[2],v[1]},{v[2],0,-v[0]},{-v[1],v[0],0}}}; return r; }
inline V3 qrot(const Q4& q, const V3& v) { return mul(rot(q), v); }
inline M3 Jr(const V3& p) { // right Jacobian of SO(3)
  double a = norm(p); double c1, c2; if (a < 1e-5) { c1 = 0.5; c2 = 1.0/6.0; } else { c1 = (1-std::cos(a))/(a*a); c2 = (a-std::sin(a))/(a*a*a); }
  M3 S = skew(p), S2 = mm(S,S), r; for (int i=0;i<3;i++) for (int j=0;j<3;j++) r.m[i][j] = (i==j) - c1*S.m[i][j] + c2*S2.m[i][j]; return r; }
inline Q4 qslerp(Q4 a, Q4 b, double f) { return qmul(a, qexp(f*qlog(qmul(qconj(a), b)))); }

// ---------------------------------------------------------------- fan limits (JAXA allocator, exact: 28 |a.u| <= L)
struct Fans { double A[NPAIR][6]; Fans(); };
const Fans& fans();
double fan_load(const V3& F, const V3& T);      // highest fan / FMAX

// ---------------------------------------------------------------- problem description
struct Pose { V3 p; Q4 q; };
struct State { V3 p; Q4 q; V3 v, w; };
struct Checkpoint { int id; V3 p, marker; Q4 q; double r3, c3, l3; };   // Lv3 radius [m], centering, roll [deg]

struct Tol { double r, c, l; };                // m, deg, deg

struct Params {
  double load = 0.97, vmax = 0.4, wmax = 0.9;
  double hold = 1.2;              // s inside the zone per checkpoint
  double tol_r = 0.083, tol_a = 8.3, tol_l = 8.5;   // m, deg (centering), deg (roll) used by the plan (Lv3: 0.10, 10)
  double tap_r = 0.020, tap_a = 2.0;    // ... minus this at 1.2 s into a hold (a gust pushes about 3 cm in that time)
  double end_v = 0.05, end_w = 0.08;    // speed at the end of the last window
  double lo[3] = {0.12, -0.91, -0.005}, hi[3] = {7.02, 0.91, 1.73};
  double hmin = 0.02, hmax = 4.0;
  int nfree = 14, nwin = 4;
  int iters = 60; double mu_end = 2e-4;
  double rho = 40.0;                    // price (s per unit) of violating a pose / speed limit: always solvable; fan limits stay hard
};

struct Window { Checkpoint cp; Tol tol; double T; bool glue; int nw; double att; Window() : T(1), glue(false), nw(0), att(0) {} };   // glue: follows the previous window directly; att > 0: limit the whole attitude error [deg] instead of the judge's roll

struct Node {
  State x; double h;                 // state and the current segment's step length
  double u[NU];
  int seg;                           // which segment the step k -> k+1 belongs to
  bool free_step;                    // step length is x.h (else dt)
  double dt;                         // fixed step length (window)
  bool jump;                         // uh active: h(k+1) = u[6]
  int win;                           // >= 0: this step lies in window 'win'
  Tol tol;                           // zone limits at this node
  int zone;                          // >= 0: the pose at this node must be inside window 'zone' (includes the window's end)
};

struct Result { bool ok; double T; int iters; double defect, viol, cost; };   // cost = time + price of violations

class Solver {
 public:
  Params P;
  std::vector<Node> n;               // K+1 nodes
  std::vector<Window> W;
  V3 d_acc; double d_time;           // disturbance acceleration (world) assumed for the next d_time seconds
  bool goal_end;
  double weight_first;               // reserved
  Solver() { d_acc = mk(0,0,0); d_time = 0; goal_end = true; weight_first = 1; }

  // Build the grid: optionally start inside window 0 with t_in seconds left to hold.
  void build(const State& x0, const std::vector<Window>& w, bool start_in_window, double t_in, bool ends_at_goal);
  void init_guess(const std::vector<double>* seg_T = nullptr, const std::vector<int>* flip = nullptr);
  Result solve(double mu0, bool warm);
  double total_time() const;
  std::vector<double> seg_times() const;     // free segment durations
  void sample(double t, State& s, V3& F, V3& T) const;

  // work arrays
  struct Lin { double A[NX][NX], B[NX][NU], c[NX]; };
  std::vector<Lin> L;
  std::vector<std::vector<double>> s, lam, el; // slacks, multipliers and elastic violations per node
  std::vector<std::vector<double>> g; std::vector<std::vector<double>> G; // values, Jacobians (rows of NX or NU)
 private:
  int ncon(int k) const;
  void constraints(int k, const Node& nd, double* gv, double* Gx, double* Gu, bool jac) const;
  V3 dist_at(int k) const;
  std::vector<double> tnode_;
  void times();
  void step(const Node& nd, const V3& d, State& xn, double& hn) const;
  void linearize(int k);
  void defect(int k, double* c) const;
};

}  // namespace kmt
