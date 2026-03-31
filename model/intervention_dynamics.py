# model/intervention_dynamics.py
import numpy as np

class InterventionDynamics:
    def __init__(self, pop):
        self.pop = pop

    def update_bednets(self):
        p = self.pop
        if p.time not in p.bednet_time:
            return

        idx = np.where(p.bednet_time == p.time)[0][0]
        p.bednet_coverage = p.bednet_coverage_vec[idx]
        p.bednet = np.random.binomial(1, p.bednet_coverage, size=p.pop_size)

    def run_MDA(self):
        p = self.pop

        # check if MDA this month
        if p.time not in p.MDA_time:
            return

        # Update coverage if needed
        idx = np.where(p.MDA_time == p.time)[0][0]
        new_cov = p.MDA_coverage[idx]

        if new_cov != p.treatment_coverage:
            sc = p.systematic_compliance
            a = new_cov*(1-sc)/sc
            b = (1-new_cov)*(1-sc)/sc
            p.treatment_prob = np.random.beta(a, b, size=p.pop_size)
            p.treatment_coverage = new_cov

        treated = np.random.rand(p.pop_size) < p.treatment_prob

        for i in range(p.pop_size):
            if p.excluded[i] == 1:        continue
            if not treated[i]:           continue
            if p.age[i] < 5*12:          continue

            p.WM[i] = int(p.WM[i] * (1 - p.prop_worm_killed))
            p.WF[i] = int(p.WF[i] * (1 - p.prop_worm_killed))
            p.Mf[i] *= (1 - p.prop_mf_killed)
            p.ttreat[i] = 0