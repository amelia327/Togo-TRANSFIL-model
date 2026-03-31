# model/larvae_dynamics.py
import numpy as np

class LarvaeDynamics:
    def __init__(self, pop):
        self.pop = pop

    def step(self):
        p = self.pop

        Mf = p.Mf
        L3 = p.kappa * (1 - np.exp(-Mf * p.r / p.kappa))

        if p.species == 1:  # Anopheles
            L3 = L3 * (1 - np.exp(-Mf * p.r / p.kappa))

        mean_larvae = np.sum(L3 * p.bite_risk) / np.sum(p.bite_risk)

        p.larvae = p.g * mean_larvae / \
            ( p.psi_1)
