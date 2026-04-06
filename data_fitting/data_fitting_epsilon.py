import numpy as np
from model.parameters import PARAMS
import scipy as sp
import pandas as pd

class DataFitting:
    def __init__(self, pop):
        self.pop = pop
        # Number of accepted proposals we want to aim for each generation
        self.N = 1000

        # Number of generations
        self.T = 12
        # Maximum number of proposals that can be suggested each generation
        self.max_proposals = 30000

        # Number of times we simulate the model for each choice of theta
        self.n = 1

        # Number of times we can redraw a locations theta values 
        self.max_valid_attempts = 5

        # Set epsilon schedule
        self.epsilons = np.linspace(np.array([0.2]*10), [0.02, 0.02, 0.02, 0.02, 0.03, 0.03, 0.04, 0.05, 0.04, 0.04], self.T)

    def sample_prior(self): 
        """My prior distribution for k and vth are both uniform"""
        p = self.pop

        # Aggregation of bites among people
        k = np.random.uniform(PARAMS["min_k"], PARAMS["max_k"], p.num_locs)
        
        # Ratio of mosquitoes to humans
        vth = np.random.uniform(PARAMS["min_vth"], PARAMS["max_vth"], p.num_locs)

        return np.column_stack((k, vth))

    def is_valid_theta(self, theta):
        """Function to check that the chosen values of k and theta sit within my prior range"""
        k = theta[0]
        vth = theta[1]

        # Check the chosen values of k and vth are in the correct ranges
        is_valid = (k >= PARAMS["min_k"]) & (vth >= PARAMS["min_vth"] ) & (vth <= PARAMS["max_vth"] ) & ( k <= PARAMS["max_k"] )

        # Return boolean of whether the values of k and vth are in the correct ranges
        return is_valid

    def prior_density(self, theta):
        """Returns the density of the prior if given a valid choice of vth and k"""
        k = theta[:,0]
        vth = theta[:,1]

        # Vector of true/false indicating for which locations the choice of theta is within the range set by the priors
        valid = (k >= PARAMS["min_k"]) & (vth >= PARAMS["min_vth"] ) & (vth <= PARAMS["max_vth"] ) & ( k <= PARAMS["max_k"] )
        
        # The PDF given my uniform prior
        density = (1/(PARAMS["max_k"]- PARAMS["min_k"])) * (1/(PARAMS["max_vth"]- PARAMS["min_vth"]))

        # Return the density only for the locations with valid theta values
        return np.where(valid, density, 0.0)

    def run_model(self):
        """Runs 30 years of the model to reach a steady state, then returns a vector of the final set of prevalences for each location"""
        p = self.pop

        # Reset variables that might have changed in previous runs
        p.reset_infections()

        # Run model for 30 years to reach fixed point
        p.timestep(50*12)

        # Return the final worm prevalence of the realisation, using copy to avoid pointer issues
        return np.array(p.worm_prev)[-1,:].copy()

    def calc_P_hat(self, theta, epsilon):
        """Calculates the proportion of simulations that have sufficiently small distance from the true value"""
        p = self.pop

        # Store distances
        distances= np.zeros(p.num_locs)

        # Set parameter values for this runs
        p.k = theta[:, 0]
        p.bite_risk = np.random.gamma(p.k[p.pop_home], 1/p.k[p.pop_home], size=p.pop_size)
        p.vth = theta[:, 1]

        # Run model
        d_star = self.run_model()

        # Calculate distance between model and actual
        distances = abs(d_star - p.data1998)

        # Return indexes where this distance is less than the given epsilon values
        P_hat = (distances <= epsilon)

        return P_hat

    def calc_sigmas(self, prev_particles, prev_weights):
        """Twice the weighted covariance matrix of the previous generation"""
        Sigmas = np.zeros((self.num_locs, 2, 2))
        for town in range(self.num_locs):
            town_particles = prev_particles[:, town, :]  
            town_weights = prev_weights[:, town].copy()

            # Normalise again
            town_weights = town_weights / sum(town_weights)

            # Calculate the weighted covariance of the particles
            covariance = np.cov(town_particles, rowvar=False, aweights=town_weights)

            cov = 2*covariance

            Sigmas[town] = cov
        return Sigmas

    def choose_new_particle(self, prev_particles, prev_weights, Sigmas):
        """Find a new theta star star to use"""
        p = self.pop
        num_locs = p.num_locs
        
        # Store new theta value choices
        new_theta = np.zeros((num_locs, 2))

        # Choose a new value of k, and VtH for each town
        for town in range(num_locs):
            prev_town_particles = prev_particles[:, town, :].copy()
            prev_town_weights = prev_weights[:, town].copy()

            # Choose particle with probabilities dependent on weight
            base_index = np.random.choice(self.N, p=prev_town_weights)
            base = prev_town_particles[base_index]

            attempts = 0
            accepted_value = False

            # Have several goes at choosing a theta that falls within the prior range
            while attempts < self.max_valid_attempts and accepted_value == False:
                attempts += 1

                # Add Gaussian noise
                town_theta = base + np.random.multivariate_normal(mean=np.zeros(2), cov=Sigmas[town])

                # Check validity of chosen particles
                if(self.is_valid_theta(town_theta)):
                    new_theta[town, :]= town_theta
                    accepted_value = True
            
            # If no value accepted, then sample one from prior
            if not accepted_value:
                new_theta[town, :] = np.array([
                    np.random.uniform(PARAMS["min_k"], PARAMS["max_k"]),
                    np.random.uniform(PARAMS["min_vth"], PARAMS["max_vth"])])

        return new_theta

    def calc_denom(self, theta, prev_weights, prev_particles, Sigmas):
        """Calculate the weight of new accepted particles"""
        p = self.pop

        denominator = np.zeros(p.num_locs)

        for town in range(p.num_locs):
            town_particles = prev_particles[:, town, :]
            town_weights = prev_weights[:, town]
            
            # Gaussian kernel we use to perturb our thetas
            multi_vari_norm = sp.stats.multivariate_normal(mean=np.zeros(2), cov=Sigmas[town], allow_singular=True)

            # Array of distances between our chosen theta and those of the previous generation
            distances = town_particles - theta[town]

            # Find the density of the kernel
            densities = multi_vari_norm.pdf(distances)

            denominator[town] = np.sum(town_weights * densities)
        return denominator

    def save_results(self, accepted_particles, accepted_weights, filename):
        """Saves the posterior values to a CSV file to use in simulations"""
        p = self.pop

        # Create list to store results
        rows = []

        for i in range(self.N):
            for town in range(p.num_locs):
                # Flatten the matrix of accepted particles
                k = accepted_particles[i, town, 0]
                vth = accepted_particles[i, town, 1]
                weight = accepted_weights[i, town]

                # Append results to list
                rows.append({"particle": i, "town": town, "k": k, "vth": vth, "weight": weight})

        # Convert to data frame
        df = pd.DataFrame(rows)

        # Save results as a CSV, so they can be opened in Excel
        df.to_csv(filename, index=False)

        print(f"Saved results")
        
    def ABC_SMC(self):
        """Performs the ABC-SMC algorithm"""
        p = self.pop
        num_locs = p.num_locs

        # Iterate generations
        for t in range(self.T):

            current_epsilon = self.epsilons[t]

            print(f"starting generation {t} with epsilon = {current_epsilon}")

            # Make a copy of the previous generation's particles and calculate covariance matrices to use in kernel
            if t > 0:
                prev_particles = accepted_particles.copy()
                prev_weights = accepted_weights.copy()
                Sigmas = self.calc_sigmas(prev_particles, prev_weights)

            # New set of particles and weights
            accepted_particles = np.zeros((self.N, num_locs, 2))
            accepted_weights = np.zeros((self.N, num_locs))

            # Count of the number of proposed particles and number accepted by each location
            number_proposed= 0
            number_accepted = np.zeros(num_locs, dtype=int)

            # Propose until accepted at least N full-particles or hit limit
            while (np.any(number_accepted < self.N) and (number_proposed < self.max_proposals)):

                number_proposed += 1

                if number_proposed % 100 == 0:
                    print(f"generation {t}, proposal {number_proposed}, number of accepted is{number_accepted}")

                # For the first generation, sample values from the prior
                if t == 0:
                    theta = self.sample_prior()

                # Choose new particles using the previous generation and multivariable normal kernel
                else:
                    theta = self.choose_new_particle(prev_particles, prev_weights, Sigmas)

                # Check if any of the thetas are invalid, if they are, skip this particle 
                P_theta = self.prior_density(theta)
                if np.any(P_theta == 0):
                    continue

                # Boolean representing if a simulation using theta is sufficiently close to the true data for each town
                P_hat = self.calc_P_hat(theta, current_epsilon)
                if np.all(P_hat == 0):
                    continue
        
                # Weight for gen 1 or numerator of weight for later generations
                numerator = P_hat*P_theta


                if t>0:
                    denominator = self.calc_weights(theta, prev_weights, prev_particles, Sigmas)

                for town in range(num_locs):
                    # Check we haven't already filled our accepted particle space for that town
                    if number_accepted[town] >= self.N:
                        continue
                    if t == 0:
                        accepted_weights[number_accepted[town], town] = numerator[town]
                    else:
                        accepted_weights[number_accepted[town], town] = numerator[town]/ max(denominator[town], 1e-100)

                    accepted_particles[number_accepted[town], town, :] = theta[town, :]
                    
                    number_accepted[town] += 1
                
                if number_proposed == self.max_proposals:
                    print(f"max proposals reached, locations have accepted {number_accepted} proposals")

            print(f" proposals={number_proposed}, accepted={number_accepted}")
            print(f"range of k in accepted_particles: [{accepted_particles[:,:,0].min()},{accepted_particles[:,:,0].max()}")
            print(f"range of vth in accepted_particles: [{accepted_particles[:,:,1].min()},{accepted_particles[:,:,1].max()}")

            # Normalise weights for each location
            for town in range(num_locs):
                if number_accepted[town]==0 :
                    accepted_weights[:, town] = 1.0 / self.N
                else:
                    accepted_weights[:, town] = accepted_weights[:, town]/ sum(accepted_weights[:, town])


        results = { "accepted_particles": accepted_particles, "accepted_weights": accepted_weights}

        # Save results to be used in simulations
        self.save_results( accepted_particles, accepted_weights, "abc_results_refined_bounds.csv")

        return results
