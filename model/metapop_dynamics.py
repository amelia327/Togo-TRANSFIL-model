import numpy as np
from haversine import haversine

class MetapopDynamics:
    def __init__(self,pop):
        self.pop = pop


    def calc_distance_matrix(self):
        """Calculates and stores the distances between any pair of locations"""
        p = self.pop
        dist_matrix = np.zeros((p.num_locs, p.num_locs))

        for i in range(0, p.num_locs):
            for j in range(0, p.num_locs):
                # Locations use lat long coordinates so use haversine to convert to a km distance
                dist_matrix[i][j] = haversine(p.loc_coordinates[i], p.loc_coordinates[j])

        return dist_matrix

    

    def calc_S_matrix(self):
        """Constructs matrix S_ij of populations closer to location i than j is"""
        p = self.pop
        s_matrix = np.zeros((p.num_locs, p.num_locs))

        for i in range(0, p.num_locs):
            for j in range(0, p.num_locs):
                # Find locations closer to i than j is
                is_closer_than_j = (p.distance_matrix[i] < p.distance_matrix[i][j])
                # Exclude town i itself from this list
                is_closer_than_j[i] = False
                # Sum populations of locations closer to i than j is
                s_matrix[i][j] = sum(p.loc_populations[is_closer_than_j])

        return s_matrix

    
    def step(self):
        """Moves people from one location to another according to the radiation model"""

        p = self.pop
        pops = p.loc_populations
        s = p.s_matrix

        # Look at movement from each town individually
        for town in range(0, p.num_locs):
            # Get people that live in town i 
            peopleFromTown = (p.pop_home == town)

            # Appeal of towns is zero until calculated otherwise
            move_to_each = np.zeros(p.num_locs)

            # Find the desirability of each location for the population town we're looking at
            for dest in range(0, p.num_locs):
                # This is a commuter model, so don't consider movement from town i to town i
                if dest != town:
                    # Proportion of migrants from our town who would want to move to this destination
                    move_to_each[dest] = pops[dest]*pops[town]/((pops[town]+s[town][dest])*(pops[town]+ pops[dest] + s[town][dest]))

            # Normalise movement and multiply by the proportion of the population we expect to move
            move_to_each =  (move_to_each/ sum(move_to_each)) * p.mobile_pop

            # Proportion that stay where they are
            move_to_each[town] = 1 - p.mobile_pop

            # Randomly move people from the current town to other towns based on the probabilities/proportions calculated above
            p.pop_location[peopleFromTown]= np.random.choice(p.num_locs, size=peopleFromTown.sum(), p=move_to_each)

            

