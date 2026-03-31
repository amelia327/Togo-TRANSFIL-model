# model/worm_dynamics.py
import numpy as np

class WormDynamics:
    def __init__(self, pop):
        self.pop = pop

    def step(self):
        p = self.pop

        birth_rate = (0.5 * p.lambda_ * p.bite_risk * p.vth *
                      p.psi_1 * p.psi_2 * p.s_2 *
                      p.larvae)

        male_births   = np.random.poisson(birth_rate)
        female_births = np.random.poisson(birth_rate)

        male_deaths   = np.random.poisson(p.WM * p.mu)
        female_deaths = np.random.poisson(p.WF * p.mu)

        p.WM += male_births - male_deaths
        p.WF += female_births - female_deaths

        p.WM[p.WM < 0] = 0
        p.WF[p.WF < 0] = 0
