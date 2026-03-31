# model/population.py
import numpy as np
from model.parameters import PARAMS
from model.human_dynamics import HumanDynamics
from model.worm_dynamics import WormDynamics
from model.mf_dynamics import MfDynamics
from model.larvae_dynamics import LarvaeDynamics
# from model.intervention_dynamics import InterventionDynamics


class Population:
    def __init__(self, pop_size):
        self.pop_size = pop_size
        self.time = 0

        # Draw parameters
        self.k = np.random.uniform(PARAMS["min_k"], PARAMS["max_k"])
        self.importation_rate = np.random.uniform(PARAMS["min_importation_rate"],
                                                  PARAMS["max_importation_rate"])
        self.kappa = np.random.uniform(PARAMS["min_kappa"], PARAMS["max_kappa"])
        self.r = np.random.uniform(PARAMS["min_r"], PARAMS["max_r"])
        self.alpha = np.random.uniform(PARAMS["min_alpha"], PARAMS["max_alpha"])
        self.vth = np.random.uniform(PARAMS["min_vth"], PARAMS["max_vth"])


        # Assign fixed params
        self.lambda_ = PARAMS["lambda"]
        self.g = PARAMS["g"]
        self.sigma = PARAMS["sigma"]
        self.s_N = PARAMS["s_N"]
        self.d_N = PARAMS["d_N"]
        self.psi_1 = PARAMS["psi_1"]
        self.psi_2 = PARAMS["psi_2"]
        self.s_2 = PARAMS["s_2"]
        self.mu = PARAMS["mu"]
        self.gamma = PARAMS["gamma"]
        self.fecundity = PARAMS["fecundity"]
        self.sys_ex = PARAMS["sys_ex"]
        self.prop_mf_killed = PARAMS["prop_mf_killed"]
        self.prop_worm_killed = PARAMS["prop_worm_killed"]
        self.systematic_compliance = PARAMS["systematic_compliance"]
        self.species = 1

        # Individuals
        self.age = np.floor(np.random.uniform(0, 100*12, pop_size))

        # We're assuming people start with no worms or mf
        self.WF = np.zeros(pop_size, dtype=int) # female worms
        self.WM = np.zeros(pop_size, dtype=int) # male worms
        self.Mf = np.zeros(pop_size)

        
        self.larvae = 5.0  # initial average L3 density

        self.bite_risk = np.random.gamma(self.k, 1/self.k, pop_size)

        # Prevalence outputs
        self.worm_prev = []
        self.mf_prev = []

        # Modules
        self.human = HumanDynamics(self)
        self.worm = WormDynamics(self)
        self.mf_dyn = MfDynamics(self)
        self.larvae_dyn = LarvaeDynamics(self)


    def timestep(self, months=1):
        for _ in range(int(months)):
            self.worm.step()
            self.mf_dyn.step()
            self.larvae_dyn.step()

            self.calculate_prevalence()

            self.human.aging()
            self.human.importation()

    def burn_in(self):
        for _ in range(1200):
            self.timestep(1)
            self.time = 0

        self.worm_prev = [self.worm_prev[-1]]
        self.mf_prev = [self.mf_prev[-1]]


    def calculate_prevalence(self):
        age = self.age
        over5 = age >= 5*12

        worm_pos = ((self.WM > 0) | (self.WF > 0)) & over5
        worm_prev = worm_pos.sum() / self.pop_size

        # mf prevalence via stochastic detection
        mf_detect = np.random.rand(self.pop_size) < (1 - np.exp(-self.Mf))
        self.mf_prev.append(mf_detect.mean())
        self.worm_prev.append(worm_prev)
