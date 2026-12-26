// Live re-planning pilot: keeps re-solving the minimum-time flight through all remaining checkpoints
// from the robot's current state, tracks it with a fan-limit-aware controller, and decides when to report.
#pragma once
#include <deque>
#include <mutex>
#include <thread>
#include <atomic>
#include "krpc_mpc.h"

namespace kmt {

struct PilotParams {
  double hold_first = 3.1;      // planned time in the zone until the judge's one slow answer has been seen (web: exactly once
                                // per run, 2.5-3.1 s, in 13 of 21 runs at the first report, else later); a quick verdict ends the hold at once
  int quick_max = 99;           // v5.1 (was 6): never assume the slow answer will not come; it stays just as likely until it has happened
  double slow_s = 1.9;          // an answer later than this was the slow one
  double need = 1.1;           // s after a report that the pose must stay in the zone (judge lag + 1 s hold)
  double extend = 0.25;         // no verdict yet: keep at least this much zone time ahead
  double rep_r = 0.09, rep_a = 9.0;      // report only if now and the predicted next `need` s are inside this [m, deg]
  double period = 0.4;          // s between re-plans
  double delta = 0.1;           // s: a new plan starts this far in the future (solver time)
  double d_time = 2.0;          // s: how long the measured outside push is assumed to continue
  double d_wn = 3.6;            // observer bandwidth
  double nav_delay = 0.1;
  double test_latency = 0;      // tests: pretend the solver needs this long [s]
  double kp_wn = 1.2, kp_z = 0.9, ka_wn = 2.5, ka_z = 0.9;
  double ctl_load = 0.99;       // fan limit for the commanded wrench
  double wt = 2.0;              // torque weight when the fans cannot do everything
  double verdict_wait = 15.0;
  int horizon = 4;              // checkpoints included in each replan (the rest follow the initial full plan)
  double first_r = 0.065, first_a = 6.5;        // the first checkpoint's long hold: stay closer to the centre
  double sing_a = 7.0, sing_post = 18.0;       // deg: roll budget at the goal's near-singular view direction
  double retry_gain = 1.0;                     // s: a re-plan this much longer than before is compared with a fresh start
  double post = 1.4, post_r = 0.15, post_a = 14.0;   // after Mission Finished: the judge holds the goal pose for 1 s more (any level)
};

struct Tick { V3 F, T; int report; double err_p, err_a; };

class Pilot {
 public:
  PilotParams pp; Params mp; bool async = true;
  Pilot() {}
  ~Pilot() { join(); }
  void set_course(const std::vector<Checkpoint>& in_order) { cps_ = in_order; }
  std::vector<int> plan_order(const State& x0, double* T);     // best visiting order (goal stays last)
  bool start(double now, const V3& p, const Q4& q);            // first plan; robot at rest at the dock
  void set_bias(const V3& b) { vbias_ = b; }
  Tick tick(double now, const V3& p, const Q4& q, const V3& v, const V3& w, double nav_stamp);
  void verdict(double now, int id, bool ok);                   // the judge's answer to a report
  void skip(int id);
  double eta(double now) const;                                // s to the last verdict, from the current plan
  int remaining() const { return (int)cps_.size() - idx_; }
  int current() const { return idx_ < (int)cps_.size() ? cps_[idx_].id : -1; }
  void hold_here();                                            // after the last verdict: brake and stay at the goal
  bool finish_ok(double now);                                  // is it safe to send Mission Finished (goal pose held for 1 s more)?
  V3 push() const { return d_; }
  int n_solve = 0, n_fail = 0; double ms_max = 0, ms_sum = 0;
  double pend_since() const { return pending_ ? rep_t_ : -1; }
  void sample_plan(double t, State& s, V3& F, V3& T) const { plan_.sample(t - plan_t0_, s, F, T); }
 private:
  std::vector<Checkpoint> cps_; int idx_ = 0;
  Solver plan_, next_, full_;                                  // full_: the first plan, all checkpoints
  std::vector<double> leg_;                                    // its time per checkpoint (approach + hold)
  int count() const { return std::min(pp.horizon, (int)cps_.size() - idx_); }
  void warm_start(Solver& S, double off) const;
  double plan_t0_ = 0, next_t0_ = 0; int plan_idx_ = 0, next_idx_ = 0; int next_gen_ = 0, gen_ = 0; bool plan_pend_ = false, next_pend_ = false;
  bool pending_ = false; double rep_t_ = 0; bool slow_seen_ = false; int quick_ = 0; double need_ = 0;   // need_: hold time, learned upward from the judge's real answer times
  bool holding_ = false, exact_ = false; double exact_t_ = 0; State xh_, ex0_; Checkpoint hold_cp_;
  std::atomic<bool> busy_{false}; std::atomic<bool> ready_{false}; std::thread th_; bool next_ok_ = false; double ms_ = 0; bool urgent_ = false;
  double last_solve_ = -1e9;
  bool gust_active_ = false, retry_after_gust_ = false;
  V3 vbias_ = mk(0,0,0), d_ = mk(0,0,0), vh_ = mk(0,0,0); double tnav_ = -1; bool obs_init_ = false;
  struct Cmd { double t; V3 a, al; }; std::deque<Cmd> hist_;
  void join() { if (th_.joinable()) th_.join(); }
  void predict(double now, V3& p, Q4& q, V3& v, V3& w) const;
  void observer(double t, const V3& v);
  bool zone_ok(const State& s, const Checkpoint& c, double r, double a) const;
  void request(double now, const State& xhat);
  void configure(Solver& s, const State& x0, double t0, bool all);
  bool can_report(double now, const V3& p, const Q4& q, const State& xhat) const;
};
void project_wrench(double* u, double load, double wt);         // nearest wrench the fans can do
double roll_gain(const Checkpoint& c);                           // how strongly the judge's roll reacts to a small tilt (1 = normal)
void eval_pose(const V3& p, const Q4& q, const Checkpoint& c, double* dist, double* cen, double* roll);
}  // namespace kmt
