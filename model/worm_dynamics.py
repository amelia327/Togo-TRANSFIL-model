import numpy as np

class WormDynamics:
    def __init__(self, pop):
        self.pop = pop

    def step(self):
        """Updates number of worms hosted by each individual"""

        self.worm_deaths()
        self.worm_births()



    def worm_births(self):
        """Randomly choose how many new worms are induced"""
        p = self.pop

        # Get the location of the population
        loc = p.pop_location

        # Work out how many people are in the area compared to how many live here (effective vth ratio)
        vth_eff = np.zeros(p.patches)

        # Number of individuals in each location
        num_here =  np.bincount(loc, minlength= p.patches)

        # Base number of individuals who live at this location
        num_live_here = np.bincount(p.pop_home, minlength= p.num_locs)

        # Fraction of people who are at the location over the base population
        pop_growth = num_here[:p.num_locs]/ num_live_here

        # Update the effective vector to host ratio
        vth_eff[:p.num_locs] = p.vth[:p.num_locs] / pop_growth

        # vth for Nigeria is constant
        vth_eff[p.num_locs] =  p.vth[p.num_locs]

        # Average rate of an individual getting a new worm
        birth_rate = p.lambda_ * p.bite_risk * vth_eff[loc]  * p.phi_1 * p.phi_2 * p.s * p.larvae[loc]

        # Find how many new male and female worms each person gets
        male_births   = np.random.poisson((1-p.delta) * birth_rate)
        female_births = np.random.poisson(p.delta * birth_rate)

        # Update number of worms
        p.WM = p.WM + male_births 
        p.WF = p.WF + female_births 


    def worm_deaths(self):
        """Randomly choose which worms die this timestep"""
        p = self.pop

        # Choose how many worms we expect each individual to lose
        male_deaths   = np.random.poisson(p.WM * p.mu)
        female_deaths = np.random.poisson(p.WF * p.mu)

        # Remove the dead worms
        p.WM = p.WM - male_deaths
        p.WF = p.WF - female_deaths

        # Ensure number of worms is non-negative
        p.WM[p.WM < 0] = 0
        p.WF[p.WF < 0] = 0

