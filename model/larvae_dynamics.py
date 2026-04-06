import numpy as np

class LarvaeDynamics:
    def __init__(self, pop):
        self.pop = pop

    def step(self):
        """Find how many bites have occurred and update the larval load accordingly"""

        p = self.pop

        # Look at one town at a time
        for town in range(0, p.num_locs):
            # Boolean array of who are in the town
            peopleInTown = (p.pop_location == town)

            # Mf load of the people in the town
            Mf = p.Mf[peopleInTown]

            # Array of the expected average L3 larvae that would be picked up from biting each individual
            if p.species==0:# Culex
                L3 = p.kappa_culex * (1 - np.exp(-Mf * p.r_culex / p.kappa_culex))
                
            if p.species == 1:  # Anopheles
                L3 = p.kappa_anoph * (1 - np.exp(-Mf * p.r_anoph / p.kappa_anoph))**2

            # Array of bite risks of people in the town
            bite_risk = p.bite_risk[peopleInTown]

            # Avoid division by zero, negligible risk with big enough total population
            if sum(bite_risk)==0:
                p.larvae[town]=0
                continue

            # Mean number of larvae developed per bite
            mean_larvae = np.sum(L3 * bite_risk) / np.sum(bite_risk)

            # Number of bites that pick up L3 larvae multiplied by the mean number developed per bite
            p.larvae[town] = p.lambda_* p.g * mean_larvae /(p.lambda_ * p.phi_1 + p.sigma )
