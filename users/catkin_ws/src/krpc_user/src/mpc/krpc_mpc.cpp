#include "krpc_mpc.h"

namespace kmt {

static const double WPc[6] = {0.3315, 0.6027, 0.4911, 19.8198, 13.1935, 7.3257};
static const int SG[8][6] = {{0,0,0,0,0,1},{0,1,0,1,0,0},{0,1,1,0,1,0},{0,0,1,1,1,1},{1,0,1,1,0,0},{1,0,0,0,1,0},{1,1,0,1,1,1},{1,1,1,0,0,1}};
Fans::Fans() {
  int r = 0;
  for (int i = 0; i < 8; i++) for (int j = i+1; j < 8; j++, r++)
    for (int k = 0; k < 6; k++) A[r][k] = (SG[i][k]-SG[j][k]) * WPc[k] * (k < 3 ? UF : UT) / FMAX;
}
const Fans& fans() { static Fans f; return f; }
double fan_load(const V3& F, const V3& T) {
  const Fans& f = fans(); double u[6] = {F[0]/UF,F[1]/UF,F[2]/UF,T[0]/UT,T[1]/UT,T[2]/UT}, m = 0;
  for (int r = 0; r < NPAIR; r++) { double v = 0; for (int k = 0; k < 6; k++) v += f.A[r][k]*u[k]; m = std::max(m, std::fabs(v)); }
  return m;
}

static double twist(const Q4& q0, const V3& a, double* dq, double* da) { // 2 atan2(qv.a, qw), gradients
  Q4 q = q0; double sg = 1; if (q[3] < 0) { sg = -1; for (int k=0;k<4;k++) q[k] = -q[k]; }
  double nn = q[0]*a[0]+q[1]*a[1]+q[2]*a[2], w = q[3], D = nn*nn+w*w; if (D < 1e-6) D = 1e-6;
  if (dq) { for (int k=0;k<3;k++) dq[k] = sg*2*w*a[k]/D; dq[3] = -sg*2*nn/D; for (int k=0;k<3;k++) da[k] = 2*w*q[k]/D; }
  return 2*std::atan2(nn, w);
}
static double wrap(double a) { return a - 2*M_PI*std::floor((a+M_PI)/(2*M_PI)); }

int Solver::ncon(int k) const {
  int K = (int)n.size()-1, m = 0;
  if (k < K) m += 2*NPAIR;
  if (k > 0) m += 2 + 6;                        // speeds, box
  if (k > 0 && n[k].zone >= 0) m += 3;
  if (k == K && goal_end) m += 2;
  if (k < K && n[k].free_step && (k == 0 || n[k-1].seg != n[k].seg)) m += 2;   // step length bounds
  return m;
}

// Layout: Gu rows for the first 2*NPAIR, Gx rows for the rest.
void Solver::constraints(int k, const Node& nd, double* gv, double* Gx, double* /*Gu*/, bool jac) const {
  int K = (int)n.size()-1, m = 0;
  if (k < K) {
    const Fans& f = fans();
    for (int r = 0; r < NPAIR; r++) {
      double v = 0; for (int j = 0; j < 6; j++) v += f.A[r][j]*nd.u[j];
      gv[2*r] = v - P.load; gv[2*r+1] = -v - P.load;
    }
    m = 2*NPAIR;
  }
  int m0 = m; double* X = Gx;
  auto row = [&](double val) -> double* { gv[m++] = val; double* r = X + (m-1-m0)*NX; if (jac) std::memset(r, 0, sizeof(double)*NX); return r; };
  if (k > 0) {
    double* r = row((dot(nd.x.v, nd.x.v)/(P.vmax*P.vmax) - 1)*0.5); if (jac) for (int j=0;j<3;j++) r[6+j] = nd.x.v[j]/(P.vmax*P.vmax);
    r = row((dot(nd.x.w, nd.x.w)/(P.wmax*P.wmax) - 1)*0.5); if (jac) for (int j=0;j<3;j++) r[9+j] = nd.x.w[j]/(P.wmax*P.wmax);
    // Leave room to arrest motion toward each bound before reaching it.
    constexpr double brake_accel = 0.065;
    for (int axis = 0; axis < 3; ++axis) {
      const double toward_lower = std::min(0.0, nd.x.v[axis]);
      const double toward_upper = std::max(0.0, nd.x.v[axis]);
      r = row(P.lo[axis] - nd.x.p[axis] + toward_lower * toward_lower / (2 * brake_accel));
      if (jac) {
        r[axis] = -1;
        r[6 + axis] = toward_lower / brake_accel;
      }
      r = row(nd.x.p[axis] - P.hi[axis] + toward_upper * toward_upper / (2 * brake_accel));
      if (jac) {
        r[axis] = 1;
        r[6 + axis] = toward_upper / brake_accel;
      }
    }
  }
  if (k > 0 && nd.zone >= 0) {
    const Window& w = W[nd.zone]; const double D2R = M_PI/180;
    const Tol& tol = nd.tol; V3 e = nd.x.p - w.cp.p; double r2 = tol.r*tol.r;
    double* r = row((dot(e,e)/r2 - 1)*0.5); if (jac) for (int j=0;j<3;j++) r[j] = e[j]/r2;
    V3 m_ = w.cp.marker - nd.x.p; double dm = std::max(norm(m_), 0.05); V3 a = (1/dm)*m_;
    M3 R = rot(nd.x.q); V3 ab = tmul(R, a);                // marker direction in the body frame
    double sc = 1/(1-std::cos(tol.c*D2R));
    r = row((std::cos(tol.c*D2R) - ab[0])*sc);           // body x . a >= cos(tol)
    if (jac) {
      // d(ab) = ab x dtheta  -> d(ab_x) = ab_y*dth_z... : R^T a with R->R exp(dth): (I-[dth])R^T a = ab + ab x dth
      r[4] = -(-ab[2])*sc; r[5] = -(ab[1])*sc;
      V3 bx = mk(R.m[0][0],R.m[1][0],R.m[2][0]); double c = dot(bx,a);
      for (int j=0;j<3;j++) r[j] = (bx[j]-c*a[j])/dm*sc;    // da = -(I-aa^T)dp/dm ; -bx.da
    }
    if (w.att > 0) {
      V3 er = qlog(qmul(qconj(w.cp.q), nd.x.q)); double ta = w.att*D2R; r = row((dot(er,er)/(ta*ta) - 1)*0.5);
      if (jac) for (int j=0;j<3;j++) r[3+j] = er[j]/(ta*ta);
    } else {
    double dq1[4], da1[3], dq2[4], da2[3];
    double e_r = wrap(twist(nd.x.q, a, jac?dq1:nullptr, da1) - twist(w.cp.q, a, jac?dq2:nullptr, da2));
    double tl = tol.l*D2R; r = row((e_r*e_r/(tl*tl) - 1)*0.5);
    if (jac) {
      double f = e_r/(tl*tl); const Q4& q = nd.x.q;
      // dq = 0.5 q * (dth,0)
      double Qm[4][3] = {{q[3],-q[2],q[1]},{q[2],q[3],-q[0]},{-q[1],q[0],q[3]},{-q[0],-q[1],-q[2]}};
      for (int j=0;j<3;j++) { double v=0; for (int i=0;i<4;i++) v += dq1[i]*0.5*Qm[i][j]; r[3+j] = f*v; }
      V3 g_ = mk(da1[0]-da2[0], da1[1]-da2[1], da1[2]-da2[2]); double c = dot(g_, a);
      for (int j=0;j<3;j++) r[j] = -f*(g_[j]-c*a[j])/dm;
    } }
  }
  if (k == K && goal_end) {
    double* r = row((dot(nd.x.v,nd.x.v)/(P.end_v*P.end_v) - 1)*0.5); if (jac) for (int j=0;j<3;j++) r[6+j] = nd.x.v[j]/(P.end_v*P.end_v);
    r = row((dot(nd.x.w,nd.x.w)/(P.end_w*P.end_w) - 1)*0.5); if (jac) for (int j=0;j<3;j++) r[9+j] = nd.x.w[j]/(P.end_w*P.end_w);
  }
  if (k < K && nd.free_step && (k == 0 || n[k-1].seg != nd.seg)) {
    double* r = row(P.hmin - nd.h); if (jac) r[12] = -1; r = row(nd.h - P.hmax); if (jac) r[12] = 1;
  }
}

void Solver::times() { tnode_.assign(n.size(), 0); for (size_t k=0;k+1<n.size();k++) tnode_[k+1] = tnode_[k] + (n[k].free_step ? n[k].h : n[k].dt); }
V3 Solver::dist_at(int k) const {
  if (d_time <= 0) return mk(0,0,0);
  double h = n[k].free_step ? n[k].h : n[k].dt; double f = std::max(0.0, std::min(1.0, (d_time - tnode_[k])/std::max(h,1e-6)));
  return f*d_acc;
}

void Solver::step(const Node& nd, const V3& d, State& xn, double& hn) const {
  double h = nd.free_step ? nd.h : nd.dt;
  V3 F = mk(nd.u[0]*UF, nd.u[1]*UF, nd.u[2]*UF), T = mk(nd.u[3]*UT, nd.u[4]*UT, nd.u[5]*UT);
  V3 Iw = mk(INER[0]*nd.x.w[0], INER[1]*nd.x.w[1], INER[2]*nd.x.w[2]); V3 gy = cross(nd.x.w, Iw);
  V3 wd = mk((T[0]-gy[0])/INER[0], (T[1]-gy[1])/INER[1], (T[2]-gy[2])/INER[2]);
  Q4 qm = qmul(nd.x.q, qexp((0.5*h)*nd.x.w));
  V3 a = (1/MASS)*qrot(qm, F) + d;
  xn.p = nd.x.p + h*nd.x.v + (0.5*h*h)*a; xn.v = nd.x.v + h*a;
  xn.q = qnorm(qmul(nd.x.q, qexp(h*(nd.x.w + (0.5*h)*wd)))); xn.w = nd.x.w + h*wd;
  hn = nd.jump ? nd.u[6] : nd.h;
}

void Solver::defect(int k, double* c) const {
  State xn; double hn; step(n[k], dist_at(k), xn, hn); const Node& b = n[k+1];
  V3 dq = qlog(qmul(qconj(b.x.q), xn.q));
  for (int j=0;j<3;j++) { c[j] = xn.p[j]-b.x.p[j]; c[3+j] = dq[j]; c[6+j] = xn.v[j]-b.x.v[j]; c[9+j] = xn.w[j]-b.x.w[j]; }
  c[12] = hn - b.h;
}

static void put(double M[NX][NX], int r, int c, const M3& a) { for (int i=0;i<3;i++) for (int j=0;j<3;j++) M[r+i][c+j] = a.m[i][j]; }
static M3 sc(double s, const M3& a) { M3 r; for (int i=0;i<3;i++) for (int j=0;j<3;j++) r.m[i][j] = s*a.m[i][j]; return r; }
static M3 add(const M3& a, const M3& b) { M3 r; for (int i=0;i<3;i++) for (int j=0;j<3;j++) r.m[i][j] = a.m[i][j]+b.m[i][j]; return r; }

void Solver::linearize(int k) {
  Lin& l = L[k]; std::memset(&l, 0, sizeof(l)); const Node& nd = n[k];
  double h = nd.free_step ? nd.h : nd.dt; bool fr = nd.free_step;
  V3 F = mk(nd.u[0]*UF, nd.u[1]*UF, nd.u[2]*UF), T = mk(nd.u[3]*UT, nd.u[4]*UT, nd.u[5]*UT);
  V3 w = nd.x.w, Iw = mk(INER[0]*w[0], INER[1]*w[1], INER[2]*w[2]); V3 gy = cross(w, Iw);
  V3 wd = mk((T[0]-gy[0])/INER[0], (T[1]-gy[1])/INER[1], (T[2]-gy[2])/INER[2]);
  V3 phi = (0.5*h)*w; Q4 E = qexp(phi); M3 RE = rot(E), J1 = Jr(phi);
  M3 Rm = rot(qmul(nd.x.q, E)); V3 d = dist_at(k); V3 a = (1/MASS)*mul(Rm, F) + d;
  M3 RF = sc(-1/MASS, mm(Rm, skew(F)));                    // da = RF * eps_m
  M3 da_th = mm(RF, tr(RE)), da_w = sc(0.5*h, mm(RF, J1)); V3 da_h = mul(RF, mul(J1, 0.5*w));
  // G = I^-1([Iw]x - [w]x I)
  M3 G, S1 = skew(Iw), S2 = skew(w); for (int i=0;i<3;i++) for (int j=0;j<3;j++) G.m[i][j] = (S1.m[i][j] - S2.m[i][j]*INER[j])/INER[i];
  M3 I3 = {{{1,0,0},{0,1,0},{0,0,1}}};
  // p, v
  put(l.A,0,0,I3); put(l.A,0,6,sc(h,I3)); put(l.A,0,3,sc(0.5*h*h,da_th)); put(l.A,0,9,sc(0.5*h*h,da_w));
  put(l.A,6,6,I3); put(l.A,6,3,sc(h,da_th)); put(l.A,6,9,sc(h,da_w));
  // q
  V3 psi = h*(w + (0.5*h)*wd); M3 J2 = Jr(psi); put(l.A,3,3,tr(rot(qexp(psi))));
  put(l.A,3,9,mm(J2, add(sc(h,I3), sc(0.5*h*h,G))));
  // w
  put(l.A,9,9,add(I3, sc(h,G)));
  if (fr) {
    V3 qh = mul(J2, w + h*wd);
    for (int j=0;j<3;j++) { l.A[j][12] = nd.x.v[j] + h*a[j] + 0.5*h*h*da_h[j]; l.A[6+j][12] = a[j] + h*da_h[j]; l.A[3+j][12] = qh[j]; l.A[9+j][12] = wd[j]; }
  }
  for (int i=0;i<3;i++) for (int j=0;j<3;j++) {
    double f = Rm.m[i][j]*UF/MASS; l.B[i][j] = 0.5*h*h*f; l.B[6+i][j] = h*f;
    l.B[3+i][3+j] = J2.m[i][j]*0.5*h*h*UT/INER[j];
  }
  for (int j=0;j<3;j++) l.B[9+j][3+j] = h*UT/INER[j];
  if (nd.jump) l.B[12][6] = 1; else l.A[12][12] = 1;
  defect(k, l.c);
}

void Solver::build(const State& x0, const std::vector<Window>& w, bool in, double t_in, bool eg) {
  W = w; goal_end = eg; n.clear(); int seg = 0;
  auto push = [&](bool fr, double dt, int win) { Node a; a.x = x0; a.h = 1; std::memset(a.u, 0, sizeof(a.u)); a.seg = seg; a.free_step = fr; a.dt = dt; a.jump = false; a.win = win; a.zone = win; if (win < 0 && !n.empty() && n.back().win >= 0) a.zone = n.back().win; n.push_back(a); };
  for (size_t i = 0; i < W.size(); i++) {
    if (!(i == 0 && in) && !W[i].glue) { for (int j=0;j<P.nfree;j++) push(true, 0, -1); seg++; }
    double T = (i == 0 && in) ? t_in : W[i].T; int nn = W[i].nw > 0 ? W[i].nw : P.nwin; int nw = std::max(1, (int)std::ceil(T/(W[i].T/nn) - 0.2));
    size_t w0 = n.size(); for (int j=0;j<nw;j++) push(false, T/nw, (int)i);
    if (W[i].glue) n[w0].zone = (int)i-1;                     // the shared node keeps the stricter limits
    if (i+1 < W.size() && !W[i+1].glue) n.back().jump = true;
    seg++;
  }
  push(false, 0, (int)W.size()-1); n.back().seg = seg;
  double since = 0; for (size_t k = 0; k < n.size(); k++) {     // the further into a hold, the closer to the centre
    if (k && n[k].zone >= 0 && n[k-1].win == n[k].zone) since += n[k-1].dt; else since = 0;
    if (n[k].zone < 0) continue; const Window& w = W[n[k].zone]; n[k].tol = w.tol; if (w.glue || w.att > 0) continue; double f = std::min(since/1.2, 1.0); f *= f;
    n[k].tol.r = std::max(0.02, w.tol.r - f*P.tap_r); n[k].tol.c = std::max(2.0, w.tol.c - f*P.tap_a); }
}

void Solver::init_guess(const std::vector<double>* sT, const std::vector<int>* flip) {
  // rest-to-rest smooth legs between checkpoint poses, inverse-dynamics wrench (clipped by the slacks)
  size_t K = n.size()-1, k = 0; State cur = n[0].x; int fi = 0;
  while (k < K) {
    if (n[k].free_step) {
      size_t e = k; while (n[e].free_step) e++;
      const Window& w = W[n[e].win]; int N = (int)(e-k); V3 dp = w.cp.p - cur.p; V3 rv = qlog(qmul(qconj(cur.q), w.cp.q)); double ang = norm(rv);
      if (flip && fi < (int)flip->size() && (*flip)[fi] && ang > 0.3) { rv = (-(2*M_PI-ang)/ang)*rv; ang = 2*M_PI-ang; }
      double T = sT && fi < (int)sT->size() ? (*sT)[fi] : 1.0 + 1.15*std::max(2*std::sqrt(norm(dp)/0.035), 2*std::sqrt(ang/0.25)); fi++;
      double h = T/N;
      for (int j=0;j<N;j++) {
        double s = double(j)/N, f = s*s*(3-2*s), fd = 6*s*(1-s)/T, fdd = (6-12*(s+0.5/N))/(T*T);
        Node& a = n[k+j]; a.h = h; if (k+j > 0) { a.x.p = cur.p + f*dp; a.x.q = qmul(cur.q, qexp(f*rv)); a.x.v = fd*dp; a.x.w = fd*rv; }
        V3 Fb = tmul(rot(a.x.q), (MASS*fdd)*dp); for (int i=0;i<3;i++) { a.u[i] = Fb[i]/UF; a.u[3+i] = INER[i]*rv[i]*fdd/UT; } a.u[6] = 0;
      }
      cur.p = w.cp.p; cur.q = w.cp.q; cur.v = cur.w = mk(0,0,0); k = e;
    } else {
      if (k > 0) { n[k].x.p = W[n[k].win].cp.p; n[k].x.q = W[n[k].win].cp.q; n[k].x.v = n[k].x.w = mk(0,0,0); }
      else { cur = n[0].x; cur.v = cur.w = mk(0,0,0); }
      std::memset(n[k].u, 0, sizeof(n[k].u)); n[k].h = k > 0 ? n[k-1].h : 1; k++;
    }
  }
  n[K].x.p = W.back().cp.p; n[K].x.q = W.back().cp.q; n[K].x.v = n[K].x.w = mk(0,0,0); n[K].h = n[K-1].h;
  for (size_t j=0;j<K;j++) if (n[j].jump) { n[j].u[6] = n[j+1].h; }
}

double Solver::total_time() const { double t = 0; for (size_t k=0;k+1<n.size();k++) t += n[k].free_step ? n[k].h : n[k].dt; return t; }
std::vector<double> Solver::seg_times() const { std::vector<double> r; for (size_t k=0;k+1<n.size();k++) if (n[k].free_step) { if (k==0 || n[k-1].seg != n[k].seg) r.push_back(0); r.back() += n[k].h; } return r; }

Result Solver::solve(double mu0, bool warm) {
  int K = (int)n.size()-1; Result R; R.ok = false; L.resize(K); 
  std::vector<int> nc(K+1), nux(K+1);
  std::vector<std::vector<double>> GX(K+1);
  for (int k=0;k<=K;k++) { nc[k] = ncon(k); nux[k] = k < K ? 2*NPAIR : 0; GX[k].resize((nc[k]-nux[k])*NX); }
  s.assign(K+1, {}); lam.assign(K+1, {}); el.assign(K+1, {}); const double rho = P.rho;
  auto soft = [&](int k, int i) { return i >= nux[k] && !(k < K && n[k].free_step && (k == 0 || n[k-1].seg != n[k].seg) && i >= nc[k]-2); };
  std::vector<std::vector<char>> sf(K+1); for (int k=0;k<=K;k++) { sf[k].resize(nc[k]); for (int i=0;i<nc[k];i++) sf[k][i] = soft(k,i); }
  g.assign(K+1, {}); double mu = mu0; times();
  for (int k=0;k<=K;k++) {
    g[k].resize(nc[k]); constraints(k, n[k], g[k].data(), GX[k].data(), nullptr, false);
    s[k].resize(nc[k]); lam[k].resize(nc[k]); el[k].assign(nc[k], 0); for (int i=0;i<nc[k];i++) { s[k][i] = std::max(-g[k][i], warm ? 0.01 : 0.1); lam[k][i] = mu/s[k][i]; if (sf[k][i]) { lam[k][i] = std::min(lam[k][i], 0.5*rho); el[k][i] = mu/(rho-lam[k][i]); } }
  }
  typedef std::vector<double> VD;
  std::vector<double> KK(K*NU*NX), kk(K*NU), dxv((K+1)*NX), duv(K*NU); std::vector<VD> ds(K+1), dl(K+1), de(K+1); for (int k=0;k<=K;k++) { ds[k].resize(nc[k]); dl[k].resize(nc[k]); de[k].assign(nc[k],0); }
  const Fans& fn = fans(); double reg = 1e-4; std::vector<Node> bak; double thmax = 1e9; int it, small = 0, recenters = 0; double lastdef = 0, lastv = 0;
  auto merit = [&](double& defsum, double& vio) { times(); double cost = 0, bar = 0; defsum = 0; vio = 0; double c[NX];
    for (int k=0;k<K;k++) { if (n[k].free_step) cost += n[k].h; for (int j=0;j<6;j++) cost += 0.5*1e-4*n[k].u[j]*n[k].u[j]; defect(k,c); for (int j=0;j<NX;j++) defsum += std::fabs(c[j]); }
    for (int k=0;k<=K;k++) { constraints(k,n[k],g[k].data(),GX[k].data(),nullptr,false); for (int i=0;i<nc[k];i++) { vio += std::fabs(g[k][i]+s[k][i]-el[k][i]); bar -= std::log(s[k][i]); if (sf[k][i]) { cost += rho*el[k][i]; bar -= std::log(el[k][i]); } } }
    return cost + mu*bar; };
  int good = 0;
  for (it = 0; it < P.iters; it++) {
    times(); double def = 0, vio = 0;
    for (int k=0;k<K;k++) { linearize(k); for (int j=0;j<NX;j++) def = std::max(def, std::fabs(L[k].c[j])); }
    for (int k=0;k<=K;k++) { constraints(k,n[k],g[k].data(),GX[k].data(),nullptr,true); for (int i=0;i<nc[k];i++) { vio = std::max(vio, std::fabs(g[k][i]+s[k][i]-el[k][i])); } }
    lastdef = def; lastv = vio;
    // backward
    double Pm[NX][NX], pv[NX]; bool bad = false; double phh = 0, ph = 0;
    for (int k=K;k>=0;k--) {
      double Hx[NX][NX], hx[NX], Hu[NU][NU], hu[NU], Hux[NU][NX]; std::memset(Hx,0,sizeof Hx); std::memset(hx,0,sizeof hx); std::memset(Hu,0,sizeof Hu); std::memset(hu,0,sizeof hu); std::memset(Hux,0,sizeof Hux);
      for (int j=0;j<12;j++) Hx[j][j] = reg*(j<3?1.0:j<6?0.3:j<9?1.0:0.3); Hx[12][12] = 1e-7 + reg*0.01;
      if (k < K && n[k].free_step) hx[12] += 1.0;
      const VD &gk = g[k], &sk = s[k], &lk = lam[k]; int m0 = nux[k];
      if (k < K) {
        for (int j=0;j<6;j++) { Hu[j][j] = 1e-4 + reg; hu[j] = 1e-4*n[k].u[j]; } Hu[6][6] = n[k].jump ? 1e-7 + reg*0.01 : 1.0;
        for (int r=0;r<NPAIR;r++) { double w1 = lk[2*r]/sk[2*r], w2 = lk[2*r+1]/sk[2*r+1];
          double gr = (mu/sk[2*r] + w1*(gk[2*r]+sk[2*r])) - (mu/sk[2*r+1] + w2*(gk[2*r+1]+sk[2*r+1])); double ww = w1+w2; const double* a = fn.A[r];
          for (int i=0;i<6;i++) if (a[i] != 0) { hu[i] += gr*a[i]; double wa = ww*a[i]; for (int j=0;j<=i;j++) Hu[i][j] += wa*a[j]; } }
        for (int i=0;i<6;i++) for (int j=0;j<i;j++) Hu[j][i] = Hu[i][j];
      }
      for (int i=m0;i<nc[k];i++) { const double* r = &GX[k][(i-m0)*NX]; double w1, gr; if (sf[k][i]) { double om = rho-lk[i]; w1 = 1/(sk[i]/lk[i] + el[k][i]/om); gr = lk[i] + w1*(gk[i] + mu/lk[i] - mu/om); } else { w1 = lk[i]/sk[i]; gr = mu/sk[i] + w1*(gk[i]+sk[i]); }
        for (int a=0;a<NX;a++) if (r[a] != 0) { hx[a] += gr*r[a]; double wa = w1*r[a]; for (int b=0;b<NX;b++) Hx[a][b] += wa*r[b]; } }
      if (k > 0) { double c1 = lk[m0]/(P.vmax*P.vmax), c2 = lk[m0+1]/(P.wmax*P.wmax); for (int j=0;j<3;j++) { Hx[6+j][6+j] += c1; Hx[9+j][9+j] += c2; }
        if (n[k].zone >= 0) { const Tol& tz = n[k].tol; double c3 = lk[m0+8]/(tz.r*tz.r); double sc_ = lk[m0+9]/(1-std::cos(tz.c*M_PI/180)); if (W[n[k].zone].att > 0) { double t_ = W[n[k].zone].att*M_PI/180, c6 = lk[m0+10]/(t_*t_); for (int j=0;j<3;j++) Hx[3+j][3+j] += c6; } for (int j=0;j<3;j++) Hx[j][j] += c3; Hx[4][4] += sc_; Hx[5][5] += sc_; }
        if (k == K && goal_end) { double c4 = lk[m0+11]/(P.end_v*P.end_v), c5 = lk[m0+12]/(P.end_w*P.end_w); for (int j=0;j<3;j++) { Hx[6+j][6+j] += c4; Hx[9+j][9+j] += c5; } } }
      if (k == K) { std::memcpy(Pm,Hx,sizeof Pm); std::memcpy(pv,hx,sizeof pv); continue; }
      const Lin& l = L[k]; double PA[NX][NX], PB[NX][NU], Pc[NX];
      for (int i=0;i<NX;i++) { double ta[NX] = {0}, tb[NU] = {0}, tc = pv[i];
        for (int m=0;m<NX;m++) { double v = Pm[i][m]; tc += v*l.c[m]; for (int j=0;j<NX;j++) ta[j] += v*l.A[m][j]; for (int j=0;j<NU;j++) tb[j] += v*l.B[m][j]; }
        std::memcpy(PA[i],ta,sizeof ta); std::memcpy(PB[i],tb,sizeof tb); Pc[i] = tc; }
      for (int m=0;m<NX;m++) {
        for (int i=0;i<NX;i++) { double v = l.A[m][i]; if (v == 0) continue; hx[i] += v*Pc[m]; for (int j=0;j<NX;j++) Hx[i][j] += v*PA[m][j]; }
        for (int i=0;i<NU;i++) { double v = l.B[m][i]; if (v == 0) continue; hu[i] += v*Pc[m]; for (int j=0;j<NU;j++) Hu[i][j] += v*PB[m][j]; for (int j=0;j<NX;j++) Hux[i][j] += v*PA[m][j]; }
      }
      // Cholesky of Hu
      double C[NU][NU]; for (int i=0;i<NU&&!bad;i++) for (int j=0;j<=i;j++) { double v = Hu[i][j]; for (int m=0;m<j;m++) v -= C[i][m]*C[j][m]; if (i==j) { if (v <= 1e-12) { bad = true; break; } C[i][i] = std::sqrt(v); } else C[i][j] = v/C[j][j]; }
      if (bad) break;
      double Y[NU][NX], y[NU];    // C Y = Hux
      for (int i=0;i<NU;i++) { double t[NX]; std::memcpy(t,Hux[i],sizeof t); double q = hu[i]; for (int m=0;m<i;m++) { double c = C[i][m]; q -= c*y[m]; for (int j=0;j<NX;j++) t[j] -= c*Y[m][j]; } double iv = 1/C[i][i]; y[i] = q*iv; for (int j=0;j<NX;j++) Y[i][j] = t[j]*iv; }
      for (int i=0;i<NX;i++) { double q = hx[i]; for (int m=0;m<NU;m++) q -= Y[m][i]*y[m]; pv[i] = q; }
      for (int m=0;m<NU;m++) for (int i=0;i<NX;i++) { double v = Y[m][i]; for (int j=0;j<NX;j++) Hx[i][j] -= v*Y[m][j]; }
      for (int i=0;i<NX;i++) for (int j=0;j<NX;j++) Pm[i][j] = 0.5*(Hx[i][j]+Hx[j][i]);
      // gains: C^T K = -Y
      double* Kk = &KK[k*NU*NX]; double* k0 = &kk[k*NU];
      for (int i=NU-1;i>=0;i--) { double t[NX]; for (int j=0;j<NX;j++) t[j] = -Y[i][j]; double q = -y[i]; for (int m=i+1;m<NU;m++) { double c = C[m][i]; q -= c*k0[m]; for (int j=0;j<NX;j++) t[j] -= c*Kk[m*NX+j]; } double iv = 1/C[i][i]; k0[i] = q*iv; for (int j=0;j<NX;j++) Kk[i*NX+j] = t[j]*iv; }
      if (k == 0) { phh = Pm[12][12]; ph = pv[12]; }
    }
    if (bad) { reg = std::max(reg*10, 1e-3); if (reg > 1e4) break; continue; }
    // forward
    std::memset(&dxv[0],0,sizeof(double)*NX); dxv[12] = n[0].free_step ? -ph/std::max(phh,1e-9) : 0;
    for (int k=0;k<K;k++) { const double* dx = &dxv[k*NX]; double* du = &duv[k*NU]; double* dn = &dxv[(k+1)*NX];
      for (int i=0;i<NU;i++) { double v = kk[k*NU+i]; const double* r = &KK[(k*NU+i)*NX]; for (int j=0;j<NX;j++) v += r[j]*dx[j]; du[i] = v; }
      for (int i=0;i<NX;i++) { double v = L[k].c[i]; for (int j=0;j<NX;j++) v += L[k].A[i][j]*dx[j]; for (int j=0;j<NU;j++) v += L[k].B[i][j]*du[j]; dn[i] = v; } }
    double ap = 1, ad = 1; const double tau = 0.99; double big = 0;
    for (int k=0;k<=K;k++) for (int j=3;j<6;j++) big = std::max(big, std::fabs(dxv[k*NX+j]));
    if (big > 0.8) ap = 0.8/big;                                   // keep attitude steps moderate
    for (int k=0;k<=K;k++) { int m0 = nux[k];
      for (int i=0;i<nc[k];i++) { double v; if (i < m0) { const double* a = fn.A[i/2]; v = 0; for (int j=0;j<6;j++) v += a[j]*duv[k*NU+j]; if (i&1) v = -v; } else { const double* r = &GX[k][(i-m0)*NX]; v = 0; for (int j=0;j<NX;j++) v += r[j]*dxv[k*NX+j]; }
        if (sf[k][i]) { double L_ = lam[k][i], om = rho-L_; double dL = (g[k][i]+v + mu/L_ - mu/om)/(s[k][i]/L_ + el[k][i]/om); dl[k][i] = dL; ds[k][i] = mu/L_ - s[k][i] - s[k][i]/L_*dL; de[k][i] = mu/om - el[k][i] + el[k][i]/om*dL;
          if (de[k][i] < 0) ap = std::min(ap, -tau*el[k][i]/de[k][i]); if (dL > 0) ad = std::min(ad, tau*om/dL); }
        else { double rs = g[k][i]+s[k][i]; ds[k][i] = -rs - v; dl[k][i] = mu/s[k][i] - lam[k][i] + lam[k][i]/s[k][i]*(rs+v); }
       
        if (ds[k][i] < 0) ap = std::min(ap, -tau*s[k][i]/ds[k][i]); if (dl[k][i] < 0) ad = std::min(ad, -tau*lam[k][i]/dl[k][i]); } }
    double d0, v0; double m0_ = merit(d0, v0); double th0 = d0+v0;
    bak = n; std::vector<VD> sb = s, eb = el; double al = ap; bool acc = false; 
    for (int ls=0; ls<7; ls++, al *= 0.5) {
      for (int k=0;k<=K;k++) { const double* d = &dxv[k*NX]; Node& a = n[k]; const Node& b = bak[k];
        for (int j=0;j<3;j++) { a.x.p[j] = b.x.p[j]+al*d[j]; a.x.v[j] = b.x.v[j]+al*d[6+j]; a.x.w[j] = b.x.w[j]+al*d[9+j]; }
        a.x.q = qnorm(qmul(b.x.q, qexp(al*mk(d[3],d[4],d[5])))); a.h = std::max(0.2*P.hmin, b.h+al*d[12]);
        if (k<K) for (int j=0;j<NU;j++) a.u[j] = b.u[j]+al*duv[k*NU+j];
        for (int i=0;i<nc[k];i++) { s[k][i] = sb[k][i]+al*ds[k][i]; el[k][i] = eb[k][i]+al*de[k][i]; } }
      double d1, v1, m1 = merit(d1, v1);
      double th1 = d1+v1;     // filter test: better feasibility, or a better objective without spoiling feasibility
      if ((th1 <= (1-0.05*al)*th0 || m1 <= m0_ - 1e-3*th0 - 1e-9*std::fabs(m0_)) && th1 <= std::max(2.0, 3*th0) + (it < 5 ? 1e3 : 0) && (th1 < 1e-2 || th1 < 1.5*thmax)) { acc = true; thmax = std::max(th1*1.0, std::min(thmax, std::max(4*th1, 1e-2))); break; }
    }
    if (!acc) { n = bak; s = sb; el = eb; reg = std::max(reg*8, 1e-3); if (reg > 1e3) { reg = 1e-2; mu = std::max(mu*0.5, P.mu_end); if (++good > 3) break; } continue; }
    for (int k=0;k<=K;k++) for (int i=0;i<nc[k];i++) { lam[k][i] += ad*dl[k][i]; double c = mu/s[k][i]; lam[k][i] = std::min(std::max(lam[k][i], 1e-3*c), 1e3*c); if (sf[k][i]) { lam[k][i] = std::min(lam[k][i], rho*(1-1e-6)); double om = rho-lam[k][i], ce = mu/el[k][i]; om = std::min(std::max(om, 1e-3*ce), std::max(1e3*ce, 1e-9)); lam[k][i] = std::max(rho - om, 1e-3*std::min(c, rho)); } }
    if (al > 0.5*ap) reg = std::max(reg*0.3, 1e-6); else reg = std::min(reg*3, 10.0);
    double stepn = 0; for (int k=0;k<K;k++) stepn = std::max(stepn, std::fabs(al*dxv[k*NX+12]));
    if (al > 0.6 && def < 0.05) mu = std::max(P.mu_end, mu*0.2); else if (al > 0.25 && def < 0.2) mu = std::max(P.mu_end, mu*0.5);
    small = al < 0.1 ? small+1 : 0;
    if (small >= 2 && recenters < 4) {                              // jammed against the limits: back to the middle, larger barrier
      recenters++; small = 0; mu = std::min(std::max(mu*20, 3e-3), 3e-2); reg = 1e-3; thmax = 1e9;
      for (int k=0;k<=K;k++) constraints(k,n[k],g[k].data(),GX[k].data(),nullptr,false);
      for (int k=0;k<=K;k++) for (int i=0;i<nc[k];i++) { s[k][i] = std::max(-g[k][i], 0.03); lam[k][i] = mu/s[k][i]; if (sf[k][i]) { lam[k][i] = std::min(lam[k][i], 0.5*rho); el[k][i] = std::max(mu/(rho-lam[k][i]), g[k][i] + s[k][i]); lam[k][i] = std::min(lam[k][i], rho - 1e-9); if (el[k][i] > 2*mu/(rho-lam[k][i])) lam[k][i] = std::max(lam[k][i], rho - 10*mu/el[k][i]); } }
      continue;
    }
    if (mu <= P.mu_end*1.0001 && def < 2e-3 && vio < 2e-3 && stepn < 3e-3) { it++; break; }
  }
  times(); double def = 0, vio = 0; { double c[NX]; for (int k=0;k<K;k++) { defect(k,c); for (int j=0;j<NX;j++) def = std::max(def, std::fabs(c[j])); } for (int k=0;k<=K;k++) { constraints(k,n[k],g[k].data(),GX[k].data(),nullptr,false); for (int i=0;i<nc[k];i++) vio = std::max(vio, g[k][i]); } }
  (void)lastdef; (void)lastv;
  double sum = 0; for (int k=0;k<=K;k++) { const Node& a = n[k]; sum += a.h + dot(a.x.p,a.x.p) + dot(a.x.v,a.x.v) + dot(a.x.w,a.x.w) + a.x.q[0] + a.x.q[3]; if (k < K) for (int j=0;j<NU;j++) sum += a.u[j]; }
  R.ok = def < 0.02 && std::isfinite(sum) && std::isfinite(vio); R.T = total_time(); R.cost = R.T; for (int k=0;k<=K;k++) for (int i=0;i<nc[k];i++) if (sf[k][i]) R.cost += rho*std::max(0.0, g[k][i]); R.iters = it; R.defect = def; R.viol = vio; return R;
}

void Solver::sample(double t, State& st, V3& F, V3& T) const {
  size_t k = 0; int K = (int)n.size()-1; double tk = 0;
  while ((int)k < K-1) { double h = n[k].free_step ? n[k].h : n[k].dt; if (t < tk+h) break; tk += h; k++; }
  Node a = n[k]; double h = a.free_step ? a.h : a.dt; double f = std::max(0.0, std::min(1.0, h > 1e-9 ? (t-tk)/h : 0.0));
  // same model within the step, then spread the (tiny) defect so the path is continuous
  a.free_step = false; a.dt = f*h; double hn; V3 d = dist_at((int)k); step(a, d, st, hn);
  double c[NX]; defect((int)k, c); for (int j=0;j<3;j++) { st.p[j] -= f*c[j]; st.v[j] -= f*c[6+j]; st.w[j] -= f*c[9+j]; } st.q = qnorm(qmul(st.q, qexp((-f)*mk(c[3],c[4],c[5]))));
  F = mk(a.u[0]*UF,a.u[1]*UF,a.u[2]*UF); T = mk(a.u[3]*UT,a.u[4]*UT,a.u[5]*UT);
}
}  // namespace kmt
