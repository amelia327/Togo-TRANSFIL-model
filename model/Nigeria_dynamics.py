class NigeriaDynamics:
    def __init__(self,pop):
        self.pop = pop

    def step(self):
        """Move individuals to and from Nigeria as described in the report"""

        p = self.pop

        # Find which month of the year we're in 
        month = p.t % 12

        # Boolean array of who in our population is between the age of 15 and 55
        age_15_54 = ((p.age >= 15*12) & (p.age < 55*12))

        # Choose individuals in this subset to move to Nigeria each month
        moving = age_15_54 & (p.prob_Nigeria < p.prop_moved[month]/0.61)

        # Reset all populations to their home location ## comment this out if allowing internal movement
        p.pop_location = p.pop_home.copy()

        # Move selected individuals to Nigeria
        p.pop_location[moving] = p.num_locs

