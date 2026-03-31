# model/mf_dynamics.py
import numpy as np

class MfDynamics:
    def __init__(self, pop):
        self.pop = pop

    def step(self):
        p = self.pop

        p.Mf *= (1 - p.gamma) # decays/ kills some of the MF

        # the set of humans with adult male worms
        fertile = (p.WM > 0) 
        p.Mf[fertile] += p.alpha * p.WF[fertile]

        p.Mf[p.Mf < 0] = 0
