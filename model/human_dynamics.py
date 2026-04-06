import numpy as np

class HumanDynamics:
    def __init__(self, pop):
        self.pop = pop

    def step(self):
        """Runs the functions needed for the human lifecycle"""
        self.aging()
        deaths = self.death()
        self.births(deaths)

    def initialise_ages(self, size= None):
        """Assigns ages to our newly created population using the logic of the Gompertz model"""

        p =  self.pop

        # Set of ages zero to 99, setting the population's ages in years first
        ages = np.arange(0, 100)

        age_survival = np.exp(-(p.B/p.c) * (np.exp(p.c * ages) - 1))

        # Normalise the survival rate to convert to probabilities
        age_probs = age_survival/ sum(age_survival)

        if size == None:
            # Choose an age given the probabilities found above, multiplied by 12 to convert to months
            p.age = np.random.choice(ages, size=p.pop_size, p=age_probs)*12

        else:
           return np.random.choice(ages, size= size, p=age_probs)*12


    def aging(self):
        """Ages each member of the population by 1 month"""

        p = self.pop

        # Every person ages by one month
        p.age += 1
        p.time += 1


    def death(self):
        """Use the Gompertz death probability to randomly choose who in the population dies"""

        p = self.pop

        # Boolean array indicating if a person is either over 100 or randomly dies
        host_reset = (np.random.rand(len(p.age)) < self.gompertz_death_prob(p.age)) | (p.age > 1200)

        # Reset the infection statuses of individuals who have died
        indexes = np.where(host_reset)[0]
        p.age[indexes] = 0
        p.WF[indexes] = 0
        p.WM[indexes] = 0
        p.Mf[indexes] = 0

        return host_reset


    def births(self, deaths):
        """Assigns new individual characteristics to babies"""

        p = self.pop

        # Keep the population constant, when someone dies a 0 year old takes their plac (we reset all the properties of this baby)
        indexes = np.where(deaths)[0]
        p.prob_Nigeria[indexes] = np.random.rand(len(indexes))
        p.pop_home[indexes] = np.random.choice(p.num_locs, size=len(indexes), p=p.pop_proportion)
        p.pop_location[indexes] = p.pop_home[indexes].copy()
        p.bite_risk[indexes] = np.random.gamma(p.k[p.pop_home[indexes]], 1/p.k[p.pop_home[indexes]], size=len(indexes))

    def gompertz_death_prob(self, age):
         """Takes the ages of the population and assigns each person a probability of dying this timestep"""
         p = self.pop

         # Convert ages into years
         in_years = age/12

        # Risk of death accumulated over the month
         monthly_hazard = (p.B/p.c)*(np.exp(p.c*(in_years+1/12))-np.exp(p.c*in_years))

        # Probability of dying that month given you were alive at the start of it
         death_prob = 1 - np.exp(-monthly_hazard)
         return death_prob


    def importation(self):
        """Randomly imports new worms to members of the population to prevent die-out"""
        p = self.pop

        # Get location of the population
        loc = p.pop_location

        # Work out how many people are in the area compared to how many live here
        pop_growth = np.bincount(loc, minlength=p.num_locs)/ np.bincount(p.pop_home, minlength=p.num_locs)
        vth_eff = p.vth[:p.num_locs] / pop_growth

        for town in range(0, p.num_locs):
            peopleInTown = (p.pop_location == town)
            imp = np.random.rand(np.sum(peopleInTown)) < p.importation_rate
            if not imp.any():
                return

            mean_larvae = 10
            new_worms = int(0.5 * p.lambda_ * vth_eff[town] *
                            p.phi_1 * p.phi_2 * p.s * mean_larvae)

            p.WF[peopleInTown][imp] += new_worms
            p.WM[peopleInTown][imp] += new_worms
            p.Mf[peopleInTown][imp] += 0
