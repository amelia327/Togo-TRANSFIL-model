import numpy as np

### All rates are per month ###

PARAMS = {

    # Host parameters
    "min_k": 0.005, # aggregation of bites 
    "max_k": 0.1,
    "c": 0.065, #2000
    "B": 0.0023, #2000

    # Vector parameters
    "lambda": 10.0, # bite rate of an individual mosquito
    "g": 0.37, # probability a mosquito ingests mf per bite of an infected human
    "sigma": 5, # death rate of mosquitoes
    "kappa_anoph": 4.395, # aggregation of bites among people, anopheles
    "r_anoph": 0.055, # limiting rate of larvae per mosquito, anopheles
    "kappa_culex": 4.406, # aggregation of bites among people, anopheles
    "r_culex": 0.019, # limiting rate of larvae per mosquito, anopheles

    # Worm parameters
    "phi_1": 0.414, # proportion of larvae deposited on the skin per bite
    "phi_2": 0.32, # probability of at least one larvae deposited on the skin entering
    "s": 0.1,# probability that once the larvae has reached the lymphatic system it survives to adulthood
    "mu": 0.012, # death rate of adult worms
    "gamma": 0.1,
    "alpha": 0.2, # rate of mf production per fecund female worm
    "min_vth": 0.1, # ratio of humans to mosquitoes
    "max_vth": 20,
    "delta": 0.5, # proportion of worms that are female

    # Metapopulation parameters
    "locations": ["k1","k2","KO1","KO2","T4","T1","T2","C2","C1","T3"],
    "loc_populations": np.array( [34107, 27453, 41985, 51528, 57729, 143398, 38312, 38512, 40080, 46590]),
    "loc_coords": [[10.879, 0.731], #K1
                    [10.752, 0.622], #K2
                    [10.744, 0.432], #KO1
                    [10.924, 0.455], #KO2
                    [10.91412, 0.31137], #T4
                    [10.8595, 0.2043], #T1
                    [10.98364, 0.05877], #T2
                    [11.01944, 0.05472], #C2
                    [11.1009, -0.0333], #C1
                    [10.8309, 0.0542]], #T3

    "mobile_pop": 0.05,

    # Nigeria migration parameters
    "prop_moved" : np.array([1, 4, 7, 9, 12, 15, 17, 18, 16, 13, 8, 1])/1000,
    "prop_15_54": 0.61,
    "Nigeria_larvae": 0.646,
    "Nigeria_VTH": 84,

    # Burkina Faso migration parameters
    "BF_distances": np.array([13086.769, 24406.840, 22688.516, 5141, 14952.8, 22847.3, 12957.283, 9167.6, 2217.3, 29580.7]),
    "BF_prop": 0.000082, # the number of Burkinabe migrants we expect per member of our Togolese population
    "BF_prev": 0.013, # estimated proportion of population with LF found using antigen test
    "avg_worms": 3,
    "avg_mf": 4240,

    # Import parameters
    "importation_rate": 0.001,

    # Testing parameters
    "ict_specificity": 1.00,
    "ict_sensitivity": 0.938,

    # Tested values
    "1998_ict_results": [0.08, 0.06, 0.08, 0.06, 0.1, 0.08, 0.2, 0.36, 0.2, 0.2]
}
