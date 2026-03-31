# model/parameters.py
import numpy as np

PARAMS = {
    "tau": 0.00167,
    "bednet_reduction": 0.97,

    # Host parameters
    "min_k": 0.01,
    "max_k": 1.6,
    "min_importation_rate": 0,
    "max_importation_rate": 0.0025,

    # Vector parameters
    "lambda": 10.0,
    "g": 0.37,
    "sigma": 5.0,
    "min_kappa": 4.395,
    "max_kappa": 4.395,
    "min_r": 0.055,
    "max_r": 0.055,
    "s_N": 0.03,
    "d_N": 0.41,

    # Worm parameters
    "psi_1": 0.414,
    "psi_2": 0.32,
    "s_2": 0.00275,
    "mu": 0.0104,
    "gamma": 0.1,
    "min_alpha": 0.58,
    "max_alpha": 0.58,
    "min_vth": 1.0,
    "max_vth": 180.0,

    # MDA parameters
    "systematic_compliance": 0.35,
    "fecundity": 9,
    "sys_ex": 0.05,
    "prop_mf_killed": 0.99,
    "prop_worm_killed": 0.35,
}
