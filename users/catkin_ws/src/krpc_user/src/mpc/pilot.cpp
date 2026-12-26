#include "pilot.h"
#include <chrono>
#include <set>

namespace kmt {
static void window_times(const Solver& O, std::vector<double>& ws, std::vector<double>& we);
static double wall() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static const double R2D = 180.0 / M_PI;
static double wrapd(double a) { return a - 360.0*std::floor((a+180.0)/360.0); }

void eval_pose(const V3& p, const Q4& q, const Checkpoint& c, double* dist, double* cen, double* roll) {
  *dist = norm(p - c.p); V3 m = c.marker - p; V3 a = (1/std::max(norm(m),1e-9))*m; V3 f = qrot(q, mk(1,0,0));
  *cen = std::acos(std::max(-1.0, std::min(1.0, dot(f,a))))*R2D;
  auto tw = [&](Q4 k) { if (k[3] < 0) for (int i=0;i<4;i++) k[i] = -k[i]; return 2*std::atan2(k[0]*a[0]+k[1]*a[1]+k[2]*a[2], k[3])*R2D; };
  *roll = std::fabs(wrapd(tw(q)-tw(c.q)));
}

double roll_gain(const Checkpoint& c) { V3 a = c.marker - c.p; a = (1/norm(a))*a; double n = c.q[0]*a[0]+c.q[1]*a[1]+c.q[2]*a[2]; return 1/std::sqrt(std::max(n*n + c.q[3]*c.q[3], 1e-4)); }

// Near the singular direction of the judge's roll (marker almost behind the +x reference: the goal), roll error =
// attitude error x gain. Limit position (so the gain stays bounded) and the whole attitude error instead of the roll.
static void singular_tol(const Checkpoint& c, Window& w, double budget) {
  if (roll_gain(c) < 2.5) return;
  double del = 2*std::asin(std::min(1.0, 1/roll_gain(c)));                  // angle away from the singular direction
  double r = norm(c.marker - c.p)*std::tan(0.4*del); w.tol.r = std::min(w.tol.r, std::max(0.02, std::min(0.06, r)));
  double A = 1/std::sin(std::max(0.5*0.6*del, 0.02)); w.att = std::max(0.7, std::min(5.0, budget/A));
}

void project_wrench(double* u, double L, double wt) {           // Hildreth's method on the 28 two-sided limits
  const Fans& f = fans(); double iw[6] = {1,1,1,1/wt,1/wt,1/wt}, lam[NPAIR] = {0};
  for (int it = 0; it < 60; it++) { double ch = 0;
    for (int r = 0; r < NPAIR; r++) { const double* a = f.A[r]; double v = 0, D = 0; for (int k=0;k<6;k++) { v += a[k]*u[k]; D += a[k]*a[k]*iw[k]; }
      double ln = lam[r]; double raw = v + D*ln;                // value without this row's multiplier
      double nl = raw > L ? (raw-L)/D : raw < -L ? (raw+L)/D : 0; double d = nl - ln; if (d == 0) continue; lam[r] = nl; ch = std::max(ch, std::fabs(d)*D);
      for (int k=0;k<6;k++) u[k] -= d*iw[k]*a[k]; }
    if (ch < 1e-4) break; }
  double m = 0; for (int r=0;r<NPAIR;r++) { double v=0; for (int k=0;k<6;k++) v += f.A[r][k]*u[k]; m = std::max(m, std::fabs(v)); }
  if (m > L*1.01) for (int k=0;k<6;k++) u[k] *= L*1.01/m;
}

void Pilot::predict(double now, V3& p, Q4& q, V3& v, V3& w) const {
  double t = tnav_;                                             // time the navigation state belongs to
  for (size_t i = 0; i < hist_.size() && t < now - 1e-9; i++) {
    double e = i+1 < hist_.size() ? hist_[i+1].t : now; if (e <= t) continue; double b = std::max(hist_[i].t, t); if (b > t) { double h = b-t; p = p + h*v; q = qnorm(qmul(q, qexp(h*w))); t = b; }
    double h = std::min(e, now) - t; if (h <= 0) continue; V3 a = hist_[i].a + d_;
    p = p + h*v + (0.5*h*h)*a; v = v + h*a; q = qnorm(qmul(q, qexp(h*w + (0.5*h*h)*hist_[i].al))); w = w + h*hist_[i].al; t += h; }
}

void Pilot::observer(double t, const V3& v) {
  if (!obs_init_) { obs_init_ = true; vh_ = v; tnav_ = t; return; }
  double t0 = tnav_, dt = t - t0; if (dt <= 1e-6) return; if (dt > 0.5) { vh_ = v; tnav_ = t; return; }
  V3 dv = mk(0,0,0);
  for (size_t i=0;i<hist_.size();i++) { double a = std::max(hist_[i].t, t0), b = i+1<hist_.size() ? std::min(hist_[i+1].t, t) : t; if (b > a) dv = dv + (b-a)*hist_[i].a; }
  vh_ = vh_ + dv + dt*d_; V3 e = v - vh_; const double wn = std::min(pp.d_wn, 0.85/dt); double k1 = 1-std::exp(-2*wn*dt), k2 = wn*wn*dt; vh_ = vh_ + k1*e; d_ = d_ + k2*e;
  const double magnitude = norm(d_);
  if (magnitude > 0.06) d_ = (0.06/magnitude)*d_;
  // Try a fresh plan once the estimated push has subsided. The previous
  // trajectory may still take a long detour that was necessary during the gust.
  if (magnitude >= 0.020) {
    gust_active_ = true;
  } else if (gust_active_ && magnitude <= 0.011) {
    gust_active_ = false;
    retry_after_gust_ = true;
    urgent_ = true;
  }
  tnav_ = t;
}

bool Pilot::zone_ok(const State& s, const Checkpoint& c, double r, double a) const { double d, e, l; eval_pose(s.p, s.q, c, &d, &e, &l); return d <= r && e <= a && l <= a; }

bool Pilot::can_report(double now, const V3& p, const Q4& q, const State& xh) const {
  const Checkpoint& c = cps_[idx_]; State s; s.p = p; s.q = q; if (!zone_ok(s, c, pp.rep_r, pp.rep_a) || !zone_ok(xh, c, pp.rep_r, pp.rep_a)) return false;
  if (plan_idx_ != idx_) return false;
  State r0; V3 F, T; sample_plan(now, r0, F, T); V3 ep = xh.p - r0.p, ev = xh.v - r0.v; V3 ea = qlog(qmul(qconj(r0.q), xh.q));
  const double upto = slow_seen_ ? need_ - pp.nav_delay : pp.hold_first - 0.3;
  for (double t = 0.1; t <= upto + 1e-9; t += 0.1) { sample_plan(now+t, r0, F, T); double dk = std::exp(-0.8*t);
    s.p = r0.p + dk*ep + (dk*t)*ev; s.q = qmul(r0.q, qexp(std::exp(-1.5*t)*ea)); if (!zone_ok(s, c, pp.rep_r, pp.rep_a)) return false; }
  return true;
}

void Pilot::configure(Solver& S, const State& x0, double t0, bool all) {
  S.P = mp;
  // In calm flight, keep more of the original tolerance through the hold.
  // The existing report checks still validate the full predicted hold.
  if (norm(d_) < 0.012) {
    S.P.tap_r = 0.010;
    S.P.tap_a = 1.3;
  }
  std::vector<Window> W;
  int iend = all ? (int)cps_.size() : idx_ + count(); bool last = iend == (int)cps_.size();
  for (int i = idx_; i < iend; i++) { Window w; w.cp = cps_[i]; w.T = (!slow_seen_ && i == idx_) ? std::max(pp.hold_first, need_ + 0.1) : std::max(mp.hold, need_ + 0.1); w.tol.r = mp.tol_r; w.tol.c = mp.tol_a; w.tol.l = mp.tol_l; singular_tol(cps_[i], w, pp.sing_a); if (!slow_seen_ && i == idx_) { w.tol.r = std::min(w.tol.r, pp.first_r); w.tol.c = std::min(w.tol.c, pp.first_a); w.tol.l = std::min(w.tol.l, pp.first_a); w.nw = 2*mp.nwin; } W.push_back(w); }
  if (last) { Window w; w.cp = cps_.back(); w.T = pp.post; w.tol.r = pp.post_r; w.tol.c = w.tol.l = pp.post_a; w.glue = true; w.nw = 5; singular_tol(w.cp, w, pp.sing_post); W.push_back(w); }
  bool in = pending_; double tin = 0;
  double d = 9, e = 99, l = 99; if (idx_ < (int)cps_.size()) eval_pose(x0.p, x0.q, cps_[idx_], &d, &e, &l);
  if (!pending_ && d <= pp.rep_r && e <= pp.rep_a && l <= pp.rep_a) in = true;      // already in the zone, not reported yet: stay for a full hold
  if (in) {
    double need = slow_seen_ ? need_ : std::max(need_, pp.hold_first);
    tin = pending_ ? std::max(rep_t_ + need - t0, pp.extend) : W[0].T;              // pushed out while the judge looks: come back smoothly
    // Keep the checkpoint tolerances fixed while the judge is sampling.
    if (!pending_) {
      Tol& tol = W.front().tol;
      tol.r = std::max(tol.r, 1.08*d + 0.15*norm(x0.v) + 0.002);
      tol.c = std::max(tol.c, 1.08*e + 0.3);
      tol.l = std::max(tol.l, 1.08*l + 0.3);
    }
  }
  S.P.vmax = std::max(mp.vmax, 1.08*norm(x0.v) + 0.01); S.P.wmax = std::max(mp.wmax, 1.08*norm(x0.w) + 0.02);
  // Keep the operating limits fixed during flight. Allow the initial position
  // into the solve if a disturbance has already pushed it past a limit.
  for (int axis = 0; axis < 3; ++axis) {
    S.P.lo[axis] = std::min(mp.lo[axis], x0.p[axis]);
    S.P.hi[axis] = std::max(mp.hi[axis], x0.p[axis]);
  }
  S.build(x0, W, in, tin, last); S.d_acc = d_; S.d_time = pp.d_time + 3.0*std::max(0.0,1.0-norm(d_)/0.012);
}

bool Pilot::start(double now, const V3& p, const Q4& q) {
  gust_active_ = retry_after_gust_ = false;
  idx_ = 0; pending_ = false; slow_seen_ = false; need_ = pp.need; quick_ = 0; holding_ = false; State x0; x0.p = p; x0.q = qnorm(q); x0.v = x0.w = mk(0,0,0);
  double t = wall(); configure(plan_, x0, now, true); plan_.init_guess(); Params sv = plan_.P; plan_.P.iters = 120; Result r = plan_.solve(0.05, false); plan_.P.iters = sv.iters; ms_max = (wall()-t)*1e3;
  plan_t0_ = now; plan_idx_ = 0; last_solve_ = now; full_ = plan_;
  std::vector<double> ws, we; window_times(full_, ws, we); leg_.assign(cps_.size(), 0); for (size_t i=0;i<cps_.size();i++) leg_[i] = we[i] - (i ? we[i-1] : 0); return r.ok;
}

// Window start / end times of a solved plan.
static void window_times(const Solver& O, std::vector<double>& ws, std::vector<double>& we) {
  ws.assign(O.W.size(), 0); we.assign(O.W.size(), 0); double t = 0;
  for (size_t k = 0; k < O.n.size(); k++) { int w = O.n[k].win; if (w >= 0 && (k == 0 || O.n[k-1].win != w)) ws[w] = t; if (k+1 < O.n.size()) t += O.n[k].free_step ? O.n[k].h : O.n[k].dt; if (w >= 0) we[w] = t; }
}

// Fill `S` (already built) from the plan being flown, matched window by window; windows that were beyond its
// horizon come from the first full plan.
void Pilot::warm_start(Solver& S, double off) const {
  std::vector<double> ws, we, fs, fe; window_times(plan_, ws, we); window_times(full_, fs, fe);
  size_t K = S.n.size()-1, k = 0; double told = off;            // time in the source plan
  while (k < K) {
    size_t e = k; while (e < K && S.n[e].seg == S.n[k].seg) e++; int N = (int)(e-k); bool fr = S.n[k].free_step;
    int wl = fr ? S.n[e].win : S.n[k].win; bool old = wl + (idx_ - plan_idx_) < (int)plan_.W.size(); const Solver& O = old ? plan_ : full_;
    int w = old ? wl + (idx_ - plan_idx_) : wl + idx_; const std::vector<double>& a = old ? ws : fs; const std::vector<double>& b = old ? we : fe;
    double t0 = k == 0 ? told : fr ? (w > 0 ? b[w-1] : told) : a[w], t1 = fr ? a[w] : b[w]; if (k == 0) t0 = told;
    double Ts = std::max(t1 - t0, fr ? 0.3 : 0.05), h = fr ? Ts/N : S.n[k].dt;
    for (size_t j = k; j < e; j++) { double tj = t0 + Ts*(j-k)/N; Node& x = S.n[j]; State q; V3 F, Tq; O.sample(tj + 0.5*Ts/N, q, F, Tq); if (j > 0) { V3 f2, t2; O.sample(tj, x.x, f2, t2); }
      x.h = fr ? h : j > 0 ? S.n[j-1].h : 1; for (int i=0;i<3;i++) { x.u[i] = F[i]/UF; x.u[3+i] = Tq[i]/UT; } x.u[6] = 0; }
    if (e == K) { V3 F, Tq; O.sample(t0 + Ts, S.n[K].x, F, Tq); }
    k = e;
  }
  S.n[K].h = S.n[K-1].h; for (size_t j=0;j<K;j++) if (S.n[j].jump) S.n[j].u[6] = S.n[j+1].h;
}

double Pilot::eta(double now) const {
  std::vector<double> ws, we; window_times(plan_, ws, we); int n = (int)cps_.size(), upto = std::min(n, plan_idx_ + (int)plan_.W.size());   // with the goal: one extra window
  double t = plan_t0_ + we[upto - plan_idx_ - 1] - now; for (int i = upto; i < n; i++) t += leg_[i]; return t;
}

void Pilot::request(double now, const State& xh) {
  join(); double t0 = now + pp.delta; State x = xh;             // where the robot will be when the new plan takes over
  for (int i=0;i<4;i++) { State r; V3 F, T; double h = pp.delta/4; sample_plan(now + (i+0.5)*h, r, F, T); Q4 qm = qmul(x.q, qexp((0.5*h)*x.w)); V3 a = (1/MASS)*qrot(qm, F) + d_;
    V3 Iw = mk(INER[0]*x.w[0], INER[1]*x.w[1], INER[2]*x.w[2]), gy = cross(x.w, Iw); V3 al = mk((T[0]-gy[0])/INER[0], (T[1]-gy[1])/INER[1], (T[2]-gy[2])/INER[2]);
    x.p = x.p + h*x.v + (0.5*h*h)*a; x.v = x.v + h*a; x.q = qnorm(qmul(x.q, qexp(h*x.w + (0.5*h*h)*al))); x.w = x.w + h*al; }
  configure(next_, x, t0, false); warm_start(next_, t0 - plan_t0_);
  next_t0_ = t0; next_idx_ = idx_; next_gen_ = gen_; next_pend_ = pending_; busy_ = true; ready_ = false; last_solve_ = now; urgent_ = false;
  const bool gust_cleared = retry_after_gust_;
  retry_after_gust_ = false;
  auto job = [this, gust_cleared]() { double t = wall(); next_.P.iters = 25; next_.n[0].h = std::max(next_.n[0].h, 0.02); Solver bak = next_; Result r = next_.solve(3e-3, true);
    std::vector<double> ws, we, vs, ve; window_times(plan_, ws, we); window_times(next_, vs, ve); int off = next_idx_ - plan_idx_, cm = std::min((int)next_.W.size(), (int)plan_.W.size() - off) - 1;
    double before = plan_t0_ + we[std::max(0, cm + off)] - next_t0_, after = cm >= 0 ? ve[cm] : 0;      // time to the last checkpoint both plans contain
    if (!r.ok) { next_ = bak; next_.P.iters = 50; r = next_.solve(3e-2, true); window_times(next_, vs, ve); after = cm >= 0 ? ve[cm] : 0; }
    if (!r.ok || after > before + pp.retry_gain || gust_cleared) {
      Solver alt = bak; alt.init_guess(); alt.P.iters = 70; Result r2 = alt.solve(5e-2, false);
      if (r2.ok && (!r.ok || r2.cost < r.cost - 0.3)) { next_ = alt; r = r2; }
    }
    next_ok_ = r.ok; ms_ = (wall()-t)*1e3; ready_ = true; };
  if (async) th_ = std::thread(job); else job();
}

void Pilot::hold_here() { holding_ = true; exact_ = false; hold_cp_ = cps_.back(); }

// Predict the next 1.2 s and compare with half the judge's outer limits (0.30 m, 30 deg). If that fails, steer to the
// exact goal pose first and ask again.
bool Pilot::finish_ok(double now) {
  if (!holding_) return false;
  State r0; V3 F, T; double end = plan_t0_ + plan_.total_time(); bool ok = true;
  sample_plan(std::min(now, end), r0, F, T); if (exact_) { r0.p = hold_cp_.p; r0.q = hold_cp_.q; r0.v = r0.w = mk(0,0,0); }
  V3 ep = xh_.p - r0.p, ev = xh_.v - (now < end ? r0.v : mk(0,0,0)), ea = qlog(qmul(qconj(r0.q), xh_.q));
  for (double t = -0.1; t <= 1.31 && ok; t += 0.05) { double dk = std::exp(-0.8*std::max(t,0.0)); State s = r0; if (!exact_) sample_plan(std::min(now+t, end), s, F, T);
    s.p = s.p + dk*ep + (dk*t)*ev; s.q = qmul(s.q, qexp(std::exp(-1.5*std::max(t,0.0))*ea)); double d, e, l; eval_pose(s.p, s.q, hold_cp_, &d, &e, &l); Checkpoint c = hold_cp_; c.p = s.p; ok = d < 0.2 && e < 18 && l + 1.2*roll_gain(c) < 24; }   // 1.2 deg of attitude error, amplified as the judge would
  if (!ok && !exact_) { exact_ = true; exact_t_ = now; ex0_ = xh_; }
  return ok;
}

Tick Pilot::tick(double now, const V3& p0, const Q4& q0, const V3& v0, const V3& w0, double stamp) {
  Tick out; out.report = -1; V3 v = v0 - vbias_; double tn = stamp - pp.nav_delay; while (hist_.size() > 2 && hist_[1].t < tn - 0.6) hist_.pop_front();
  if (tn > tnav_ + 1e-6) observer(tn, v);
  State x; x.p = p0; x.q = q0; x.v = v; x.w = w0; predict(now, x.p, x.q, x.v, x.w);
  if (busy_ && ready_ && now >= next_t0_ - 1e-6 && now >= last_solve_ + pp.test_latency) {            // take over the new plan
    join(); busy_ = false; n_solve++; ms_max = std::max(ms_max, ms_); ms_sum += ms_;
    if (next_ok_ && next_gen_ == gen_) { std::swap(plan_, next_); plan_t0_ = next_t0_; plan_idx_ = next_idx_; plan_pend_ = next_pend_; } else if (!next_ok_) n_fail++;
  }
  State r; V3 F, T;
  xh_ = x;
  if (holding_ && exact_) {                                     // smooth 2 s blend from where it is to the exact goal pose
    double f = std::min(1.0, (now - exact_t_)/2.0); f = f*f*(3-2*f); r.p = (1-f)*ex0_.p + f*hold_cp_.p; r.q = qslerp(ex0_.q, hold_cp_.q, f); r.v = r.w = mk(0,0,0); F = T = mk(0,0,0);
  } else if (holding_ && now < plan_t0_ + plan_.total_time()) sample_plan(now, r, F, T);
  else if (holding_) { sample_plan(plan_t0_ + plan_.total_time(), r, F, T); r.v = r.w = mk(0,0,0); F = T = mk(0,0,0); }
  else {
    if (!pending_ && idx_ < (int)cps_.size() && can_report(now, p0, q0, x)) { out.report = cps_[idx_].id; pending_ = true; rep_t_ = now; gen_++; urgent_ = true; }
    if (!busy_ && idx_ < (int)cps_.size() && (urgent_ || now - last_solve_ >= pp.period)) request(now, x);
    sample_plan(now, r, F, T);
    if (now - plan_t0_ > plan_.total_time()) { r.v = r.w = mk(0,0,0); F = T = mk(0,0,0); }
  }
  // feedback on the predicted state, then the nearest wrench the fans can really produce
  double kp = pp.kp_wn*pp.kp_wn, kd = 2*pp.kp_z*pp.kp_wn, ka = pp.ka_wn*pp.ka_wn, kw = 2*pp.ka_z*pp.ka_wn;
  V3 ep = r.p - x.p, ev = r.v - x.v; double n = norm(ep), cap = holding_ ? 0.05 : 0.15; if (n > cap) ep = (cap/n)*ep;
  V3 acc = kp*ep + kd*ev; if (holding_ && (exact_ || now >= plan_t0_ + plan_.total_time())) acc = acc - d_;
  V3 e = qlog(qmul(qconj(x.q), r.q)); out.err_p = n; out.err_a = norm(e)*R2D; double ne = norm(e); if (ne > 0.3) e = (0.3/ne)*e;
  V3 wr = qrot(qconj(x.q), qrot(r.q, r.w)); V3 al = ka*e + kw*(wr - x.w);
  V3 Fw = qrot(r.q, F) + MASS*acc; V3 Fb = qrot(qconj(x.q), Fw); double u[6];
  for (int k=0;k<3;k++) { u[k] = Fb[k]/UF; u[3+k] = (T[k] + INER[k]*al[k])/UT; }
  project_wrench(u, pp.ctl_load, pp.wt);
  out.F = mk(u[0]*UF,u[1]*UF,u[2]*UF); out.T = mk(u[3]*UT,u[4]*UT,u[5]*UT);
  V3 Iw = mk(INER[0]*x.w[0], INER[1]*x.w[1], INER[2]*x.w[2]), gy = cross(x.w, Iw); Cmd c; c.t = now; c.a = (1/MASS)*qrot(x.q, out.F); c.al = mk((out.T[0]-gy[0])/INER[0], (out.T[1]-gy[1])/INER[1], (out.T[2]-gy[2])/INER[2]); hist_.push_back(c);
  return out;
}

void Pilot::verdict(double now, int id, bool ok) {
  if (idx_ >= (int)cps_.size() || cps_[idx_].id != id) return; pending_ = false; double lat = now - rep_t_;
  if (lat <= pp.slow_s && ++quick_ >= pp.quick_max) slow_seen_ = true;
  if (lat > pp.slow_s && !slow_seen_) slow_seen_ = true;                       // the one slow answer of the run
  else if (lat > need_ + 0.15 && lat < 6) need_ = std::min(lat - 0.05, 3.5);   // a judge that is always slower than expected: hold longer from now on
  gen_++; urgent_ = true; if (ok) idx_++;
}
void Pilot::skip(int id) { if (idx_ < (int)cps_.size() && cps_[idx_].id == id) { idx_++; pending_ = false; gen_++; urgent_ = true; } }

std::vector<int> Pilot::plan_order(const State& x0, double* Tb) {
  // pair times from small fly-through problems, Held-Karp, then full solves of the best few
  int n = (int)cps_.size() - 1; std::vector<std::vector<double>> c(n+1, std::vector<double>(n+1, 0));   // row n = start; col n = goal
  auto descent_cost = [&](const V3& from, const V3& to) {
    // A steep descent into a low checkpoint leaves less room to recover.
    constexpr double low_band = 0.32;
    constexpr double free_descent = 0.48;
    constexpr double seconds_per_meter = 12.0;
    const double exposure = std::max(0.0, std::min(1.0, (mp.lo[2] + low_band - to[2]) / low_band));
    return seconds_per_meter * exposure * std::max(0.0, from[2] - to[2] - free_descent);
  };
  auto leg = [&](int from, int to) {
    Solver solver;
    solver.P = mp;
    solver.P.load = 0.90;
    solver.P.nfree = 8;
    solver.P.nwin = 2;
    solver.P.iters = 40;
    solver.P.mu_end = 1e-3;

    State start = x0;
    std::vector<Window> windows;
    Window window;
    window.T = mp.hold;
    window.tol = {mp.tol_r, mp.tol_a, mp.tol_l};
    const bool from_checkpoint = from < n;
    if (from_checkpoint) {
      start.p = cps_[from].p;
      start.q = cps_[from].q;
      start.v = start.w = mk(0,0,0);
      window.cp = cps_[from];
      windows.push_back(window);
    }
    window.cp = cps_[to];
    singular_tol(window.cp, window, pp.sing_a);
    windows.push_back(window);
    solver.build(start, windows, from_checkpoint, window.T, to == n);
    solver.init_guess();
    const Result result = solver.solve(0.05, false);
    const double spent_in_source = from_checkpoint ? window.T : 0;
    const double duration = result.ok ? result.T - spent_in_source : 40.0;
    return duration + descent_cost(start.p, cps_[to].p);
  };
  if (n == 0) { if (Tb) *Tb = 0; return std::vector<int>(1, cps_[0].id); }
  for (int i=0;i<=n;i++) for (int j=0;j<=n;j++) if (i != j && !(i == n && j == n)) c[i][j] = leg(i, j);
  int M = 1 << n; const double INF = 1e9; std::vector<double> best(M*n, INF); std::vector<int> par(M*n, -1);
  for (int k=0;k<n;k++) best[(1<<k)*n+k] = c[n][k];
  for (int m=1;m<M;m++) for (int l=0;l<n;l++) { double t = best[m*n+l]; if (t >= INF) continue; for (int k=0;k<n;k++) if (!(m>>k&1)) { double v = t + c[l][k]; int q = (m|1<<k)*n+k; if (v < best[q]) { best[q] = v; par[q] = l; } } }
  // Start with the cheapest pairwise route for each possible last checkpoint.
  std::vector<std::pair<double,std::vector<int>>> cand; for (int l=0;l<n;l++) { double t = best[(M-1)*n+l] + c[l][n]; std::vector<int> o; int m = M-1, k = l; while (k >= 0) { o.push_back(k); int pk = par[m*n+k]; m ^= 1<<k; k = pk; } std::reverse(o.begin(), o.end()); cand.push_back({t, o}); }
  std::sort(cand.begin(), cand.end());
  double bt = INF, best_cost = INF;
  std::vector<int> bo;
  auto full = [&](const std::vector<int>& order) {
    Solver solver;
    solver.P = mp;
    solver.P.load = 0.90;
    solver.P.nfree = 10;
    solver.P.mu_end = 1e-3;
    std::vector<Window> windows;
    for (int i = 0; i <= n; ++i) {
      Window window;
      window.cp = cps_[i < n ? order[i] : n];
      window.T = i ? mp.hold : pp.hold_first;
      window.tol = {mp.tol_r, mp.tol_a, mp.tol_l};
      singular_tol(window.cp, window, pp.sing_a);
      windows.push_back(window);
    }
    solver.build(x0, windows, false, 0, true);
    solver.init_guess();
    const Result result = solver.solve(0.05, false);
    double cost = result.T;
    V3 from = x0.p;
    for (const auto& window : windows) {
      cost += descent_cost(from, window.cp.p);
      from = window.cp.p;
    }
    return std::make_pair(result.ok ? cost : INF, result.T);
  };
  for (size_t i = 0; i < cand.size() && i < 4; ++i) {
    if (cand[i].first > cand.front().first + 6) break;
    const auto result = full(cand[i].second);
    if (result.first < best_cost) {
      best_cost = result.first;
      bt = result.second;
      bo = cand[i].second;
    }
  }
  // Try moving a checkpoint or reversing a stretch of the route. Re-evaluate
  // the best alternatives as full trajectories so they can carry speed through turns.
  const auto base_order = bo.empty() ? cand.front().second : bo;
  auto pair_time = [&](const std::vector<int>& order) {
    double time = c[n][order.front()] + c[order.back()][n];
    for (size_t i = 1; i < order.size(); ++i) time += c[order[i - 1]][order[i]];
    return time;
  };

  std::set<std::vector<int>> seen;
  for (const auto& entry : cand) seen.insert(entry.second);
  std::vector<std::pair<double, std::vector<int>>> neighbors;
  for (int from = 0; from < n; ++from) {
    for (int to = 0; to < n; ++to) {
      if (from == to) continue;
      auto route = base_order;
      const int checkpoint = route[from];
      route.erase(route.begin() + from);
      route.insert(route.begin() + to, checkpoint);
      if (seen.insert(route).second) neighbors.emplace_back(pair_time(route), std::move(route));
    }
  }
  for (int first = 0; first < n; ++first) {
    for (int last = first + 1; last < n; ++last) {
      auto route = base_order;
      std::reverse(route.begin() + first, route.begin() + last + 1);
      if (seen.insert(route).second) neighbors.emplace_back(pair_time(route), std::move(route));
    }
  }
  std::sort(neighbors.begin(), neighbors.end());
  const size_t max_refinements = 12;
  for (size_t i = 0; i < std::min(max_refinements, neighbors.size()); ++i) {
    const auto& route = neighbors[i].second;
    const auto result = full(route);
    if (result.first + 0.05 < best_cost) {
      best_cost = result.first;
      bt = result.second;
      bo = route;
    }
  }
  std::vector<int> ids; if (bo.empty()) bo = cand[0].second; for (int k : bo) ids.push_back(cps_[k].id); ids.push_back(cps_[n].id); if (Tb) *Tb = bt; return ids;
}
}  // namespace kmt
