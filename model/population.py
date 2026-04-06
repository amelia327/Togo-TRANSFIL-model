import numpy as np
import polars as pl

from model.testing_dynamics import TestingDynamics
from model.human_dynamics import HumanDynamics
from model.worm_dynamics import WormDynamics
from model.mf_dynamics import MfDynamics
from model.larvae_dynamics import LarvaeDynamics
from model.metapop_dynamics import MetapopDynamics
from model.Nigeria_dynamics import NigeriaDynamics
from model.Burkina_Faso_dynamics import BurkinaFasoDynamics
from model.parameters import PARAMS


class Population:
    """This class runs the main functionality of the model"""

    def __init__(self, pop_size):
        """Initialise parameter values using parameters dictionary"""

        # Fundamental parameters
        self.pop_size = pop_size
        self.time = 0
        self.t = 0

        ### Assign fixed parameters ###

        ## Human params ##
        self.B = PARAMS["B"]
        self.c = PARAMS["c"]

        ## Mosquito parameters ##
        self.lambda_ = PARAMS["lambda"]
        self.g = PARAMS["g"]
        self.sigma = PARAMS["sigma"]
        self.species = 1
        self.r_anoph = PARAMS["r_anoph"]
        self.kappa_anoph = PARAMS["kappa_anoph"]
        self.r_culex = PARAMS["r_culex"]
        self.kappa_culex = PARAMS["kappa_culex"]

        ## Worm parameters ##
        self.alpha = PARAMS["alpha"]
        self.phi_1 = PARAMS["phi_1"]
        self.phi_2 = PARAMS["phi_2"]
        self.mu = PARAMS["mu"]
        self.gamma = PARAMS["gamma"]
        self.s = PARAMS["s"]
        self.delta = PARAMS["delta"]

        ## Metapopulation parameters ##
        self.locations = PARAMS["locations"]
        self.loc_coordinates = PARAMS["loc_coords"]
        self.num_locs = len(self.locations)
        self.patches = self.num_locs + 1
        self.loc_populations = PARAMS["loc_populations"]
        self.pop_proportion = self.loc_populations/ sum(self.loc_populations)
        self.mobile_pop = PARAMS["mobile_pop"]

        ## Testing parameters ##
        self.ict_sensitivity = PARAMS["ict_sensitivity"]

        ## Importation parameters ##
        self.importation_rate = PARAMS["importation_rate"]

        # Nigeria parameters
        self.prop_moved = PARAMS["prop_moved"]
        self.prop_15_54 = PARAMS["prop_15_54"]
        self.Nigeria_VTH = PARAMS["Nigeria_VTH"]
        self.Nigeria_larvae = PARAMS["Nigeria_larvae"]

        # Burkina Faso parameters
        self.BF_distances = PARAMS["BF_distances"]
        self.BF_prop = PARAMS["BF_prop"]
        self.avg_worms = PARAMS["avg_worms"]
        self.avg_mf = PARAMS["avg_mf"]
        self.BF_prev = PARAMS["BF_prev"]

        # Modules
        self.human_dyn = HumanDynamics(self)
        self.worm_dyn = WormDynamics(self)
        self.mf_dyn = MfDynamics(self)
        self.larvae_dyn = LarvaeDynamics(self)
        self.metapop_dyn = MetapopDynamics(self)
        self.testing_dyn = TestingDynamics(self)
        self.nigeria_dyn = NigeriaDynamics(self)
        self.burkina_faso_dyn = BurkinaFasoDynamics(self)

        # Set values
        self.reset_simulations()

        # Radiation model parameters
        self.distance_matrix = self.metapop_dyn.calc_distance_matrix()
        self.s_matrix = self.metapop_dyn.calc_S_matrix()
        self.s_matrix_BF = self.burkina_faso_dyn.calc_S_matrix_BF()

        # Data fitting data
        self.data1998 = PARAMS["1998_ict_results"]


    def timestep(self, months=1):
        """Runs all of the processes that happen each timestep"""
        for i in range(int(months)):
            self.t += 1
            self.worm_dyn.step()
            self.mf_dyn.step()
            self.larvae_dyn.step()
            self.human_dyn.step()
            self.testing_dyn.test_ict()
            self.testing_dyn.test_tbs()
            self.larval_prev.append(self.larvae[0:self.num_locs])


    def timestep_importation(self, months=1):
        """Runs model with importation included """
        for i in range(int(months)):
            self.t += 1
            self.worm_dyn.step()
            self.mf_dyn.step()
            self.larvae_dyn.step()
            self.human_dyn.step()
            self.testing_dyn.test_ict()
            self.testing_dyn.test_tbs()
            self.human_dyn.importation()


    def timestep_metapop(self, months=1):
        """Runs model with movement between regions """
        for i in range(int(months)):
            self.t += 1
            self.metapop_dyn.step()
            self.worm_dyn.step()
            self.mf_dyn.step()
            self.larvae_dyn.step()
            self.human_dyn.step()
            self.testing_dyn.test_ict()
            self.testing_dyn.test_tbs()


    def timestep_Nigeria(self, months=1):
        """Runs model with seasonal migration to Nigeria """
        for i in range(int(months)):
            self.t += 1
            #self.metapop_dyn.step()
            self.nigeria_dyn.step()
            self.worm_dyn.step()
            self.mf_dyn.step()
            self.larvae_dyn.step()
            self.human_dyn.step()
            self.testing_dyn.test_ict()
            self.testing_dyn.test_tbs()


    def timestep_Burkina_Faso(self, months=1):
        """Runs model with Burkina Faso refugee movement """
        for i in range(int(months)):
            self.t += 1
            #self.metapop_dyn.step()
            self.burkina_faso_dyn.step()
            self.worm_dyn.step()
            self.mf_dyn.step()
            self.larvae_dyn.step()
            self.human_dyn.step()
            self.testing_dyn.test_ict()
            self.testing_dyn.test_tbs()

    def timestep_Burkina_Faso_Nigeria(self, months=1):
        """Runs model with Burkina Faso refugee movement """
        for i in range(int(months)):
            self.t += 1
            self.metapop_dyn.step()
            self.burkina_faso_dyn.step()
            self.nigeria_dyn.step()
            self.worm_dyn.step()
            self.mf_dyn.step()
            self.larvae_dyn.step()
            self.human_dyn.step()
            self.testing_dyn.test_ict()
            self.testing_dyn.test_tbs()

    def burn_in(self):
        """Runs 12 years of simulation to bring the model to more representative dynamics"""
        self.timestep(1200)
        self.t = 0

        self.worm_prev = [self.worm_prev[-1]]
        self.mf_prev = [self.mf_prev[-1]]


    def reset_simulations(self):
        """Reset all infection events and histories """

        self.human_dyn.initialise_ages()

        # Assign each person a home location and an actual location
        self.pop_home = np.random.choice(self.num_locs, size=self.pop_size, p=self.pop_proportion)
        self.pop_location = self.pop_home.copy()
        self.prob_Nigeria = np.random.rand(self.pop_size)

        # Set values of k and vth from the posterior
        self.set_fitted_values()

        # Prevalence outputs
        self.worm_prev = []
        self.mf_prev = []
        self.larval_prev = []

        # Human infections
        self.WF = np.zeros(self.pop_size, dtype=int) # female worms
        self.WM = np.zeros(self.pop_size, dtype=int) # male worms
        self.Mf = np.zeros(self.pop_size)
        
        # Larval load initial conditions
        larvae = np.array([0.3]*self.num_locs)
        self.larvae = np.append(larvae, self.Nigeria_larvae)

        # Reset any movement
        self.pop_location = self.pop_home.copy()


    def set_fitted_values(self):
        """Set k, VTH and the bite risks using pairs from the fitting posterior"""
        
        # Read in stored values from posterior
        self.results = pl.read_csv("Data_Fitting\\abc_town_results\\refined_bounds_best.csv")
        results = self.results

        # Group the results by their town
        town_posteriors = results.partition_by("town", as_dict=True)
        
        k = np.zeros(self.num_locs)
        vth = np.zeros(self.num_locs)

        # For each town, choose a posterior pair and set the appropriate element of k and vth
        for town in range(self.num_locs):
            # get posterior results for the town
            town_posterior = town_posteriors[(town,)]
            # randomly choose a posterior pair from this set
            index = np.random.choice(town_posterior.height)
            posterior_pair = town_posterior.row(index)
            # set k and vth for this town
            k[town] = posterior_pair[2]
            vth[town] = posterior_pair[3]

        # Append the vth ratio for Nigeria
        nigeria_vth = np.append(vth, self.Nigeria_VTH)

        # Set k, vth and the bite risks
        self.k = k
        self.vth = nigeria_vth
        self.bite_risk = np.random.gamma(self.k[self.pop_home], 1/self.k[self.pop_home], size=self.pop_size)
