class MfDynamics:
    def __init__(self, pop):
        self.pop = pop

    def step(self):
        """Calculates the microfilarial density of each person's blood"""
        p = self.pop

        # Mf die each timestep
        p.Mf *= (1 - p.gamma) 

        # The set of humans with adult male worms
        fertile = (p.WM > 0) 

        # The mf spawned by female worms in the presence of male worms
        p.Mf[fertile] += p.alpha * p.WF[fertile]

        # Ensure we have non-negative mf concentrations
        p.Mf[p.Mf < 0] = 0
