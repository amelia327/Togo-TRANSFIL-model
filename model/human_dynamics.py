# model/human_dynamics.py
import numpy as np
from model.parameters import PARAMS

class HumanDynamics:
    def __init__(self, pop):
        self.pop = pop

    def aging(self):
        p = self.pop

        # every person ages by one month
        p.age += 1
        p.time += 1

        # people either die randomly or they automatically die if they reach an age of 100
        death_prob = 1 - np.exp(-PARAMS["tau"])
        host_reset = (np.random.rand(p.pop_size) < death_prob) | (p.age > 1200)
        if host_reset.sum() == 0:
            return

        # we keep the population constant, when someone dies a 0 year old takes their place, we reset all the properties of this baby
        idx = np.where(host_reset)[0]
        p.age[idx] = 0
        p.WF[idx] = 0
        p.WM[idx] = 0
        p.Mf[idx] = 0
        # p.pop_home = np.random.choice(p.num_locs, size=1, p=p.pop_proportion)
        p.bite_risk[idx] = np.random.gamma(p.k, 1/p.k, size=len(idx))


    def importation(self):
        p = self.pop
        imp_prob = 1 - np.exp(-p.importation_rate)
        imp = np.random.rand(p.pop_size) < imp_prob
        if not imp.any():
            return

        mean_larvae = 10
        new_worms = int(0.5 * p.lambda_ * p.vth *
                        p.psi_1 * p.psi_2 * p.s_2 * mean_larvae)

        p.WF[imp] = new_worms
        p.WM[imp] = new_worms
        p.Mf[imp] = 0
