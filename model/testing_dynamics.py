import numpy as np

class TestingDynamics:
    def __init__(self, pop):
        self.pop = pop


    def test_ict(self):
        """Simulate antigen test outcomes"""

        p = self.pop

        # Assume no worms until we find otherwise
        worms = np.zeros(p.num_locs)

        # Calculate the prevalence for each town separately
        for town in range(0, p.num_locs):  

            # Indexes of the population that would be considered for FTC testing
            isTestable = np.flatnonzero((p.pop_location == town)  & (p.age >= 15) & (p.pop_home == town)) 

            # We want to test 500 individuals, but may not be able to
            numberTested = min(len(isTestable), 500)

            # Avoid division by zero, negligible risk with large enough population
            if numberTested == 0:
                worms[town] = 0
                continue

            # Randomly sample individuals to test
            tested = np.random.choice(isTestable, numberTested, replace=False)

            # Test the individuals for antigens
            worm_pos = ((p.WM[tested] > 0) | (p.WF[tested] > 0))
            random_prob = np.random.rand(numberTested)
            test_pos = worm_pos & (random_prob < p.ict_sensitivity)

            # Calculate observed prevalence
            worms[town] = test_pos.sum() / numberTested

        # Store observed prevalence for this timestep
        p.worm_prev.append(worms)


    def test_tbs(self):
        """Simulate who would test positive using the thick blood smear method"""

        p = self.pop

        mf = np.zeros(p.num_locs)

        # Find the prevalence for each town separately
        for town in range(0, p.num_locs):    

            # Indexes of the population that would be considered for TBS testing
            isTestable = np.flatnonzero((p.pop_location == town) & (p.pop_home == town) & (p.age >= 5))

            # We want to test 500 individuals, but may not be able to
            numberTested = min(len(isTestable), 500)

            # Avoid division by zero
            if numberTested == 0:
                mf[town] = 0
                continue

            # Randomly sample individuals to test
            tested = np.random.choice(isTestable, numberTested, replace=False)

            # Test the individuals for microfilariae
            random_prob = np.random.rand(numberTested)
            test_pos = (random_prob < np.exp(-p.Mf[tested]))

            # Find the reported prevalence
            mf[town] = test_pos.sum() / numberTested

        # Store observed prevalence for this timestep
        p.mf_prev.append(mf)
