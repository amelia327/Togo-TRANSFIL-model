import numpy as np

class BurkinaFasoDynamics:
    def __init__(self,pop):
        self.pop = pop

    def calc_S_matrix_BF(self):
        """Constructs matrix S_ij of populations closer to location i than j is"""
        p = self.pop
        s_matrix = np.zeros((p.num_locs))

        for town in range(0, p.num_locs):
            # Find locations closer to Burkina Faso than town is
            is_closer = (p.BF_distances < p.BF_distances[town])
            # Exclude town itself from this list
            is_closer[town] = False
            # Sum populations of locations closer to i than j is
            s_matrix[town] = sum(p.loc_populations[is_closer])

        return s_matrix
    

    def step(self):
        """Adds Burkinabe refugees to the Togolese population"""
        p = self.pop

        # Number of refugees entering Togo each month
        number_moving = int(p.BF_prop * p.pop_size)
    
        # Where the refugees settle
        destinations = self.choose_destination()
        p.pop_home = np.concatenate((p.pop_home, destinations))
        p.pop_location = np.concatenate((p.pop_location, destinations))

        # New bite risks dependent on their new homes
        bite_risks = np.random.gamma(p.k[destinations], 1/p.k[destinations], size=number_moving)
        p.bite_risk = np.concatenate((p.bite_risk, bite_risks))

        # Worms
        # Boolean array of who has worms
        have_worms = np.random.binomial(n=1, p=p.BF_prev, size = number_moving)
        # Assign each individual a number of worms to have if they have worms
        number_worms = np.random.poisson(lam = p.avg_worms, size = number_moving)
        # Given this number of worms, how many would be male or female
        num_female_worms = np.random.binomial(n=number_worms*have_worms, p=p.delta, size = number_moving)
        num_male_worms = number_worms - num_female_worms

        p.WF = np.concatenate((p.WF, num_female_worms))
        p.WM = np.concatenate((p.WM, num_male_worms))

        # mf
        have_mf = (num_female_worms > 0) & (num_male_worms > 0) 
        p.Mf = np.concatenate((p.Mf, p.avg_mf * have_mf))

        # Nigeria movement
        p.prob_Nigeria = np.concatenate((p.prob_Nigeria, np.zeros(number_moving)))

        # Age
        p.age = np.concatenate((p.age, p.human_dyn.initialise_ages(number_moving)))

    
    def choose_destination(self):
        """Moves people from one location to another according to the radiation model"""

        p = self.pop
        pops = p.loc_populations
        s = p.s_matrix_BF

        number_moving = int(p.BF_prop * p.pop_size)

        # Appeal of towns is zero until calculated otherwise
        move_to_each = np.zeros(p.num_locs)

        # Find the desirability of each location for the population town we're looking at
        for dest in range(0, p.num_locs):
            # proportion of migrants who would choose to move to this destination
            move_to_each[dest] = pops[dest] * number_moving / ((number_moving + s[dest]) * (number_moving + pops[dest] + s[dest]))

        # Normalise movement
        move_to_each = move_to_each/ sum(move_to_each)

        # Randomly move people from the current town to other towns based on the probabilities/proportions calculated above
        relocation = np.random.choice(p.num_locs, size=number_moving, p=move_to_each)

        return relocation

            

