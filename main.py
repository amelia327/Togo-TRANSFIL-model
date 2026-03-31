# main.py
import matplotlib.pyplot as plt
from model.population import Population

if __name__ == "__main__":
    pop_size = 1000
    pop = Population(pop_size)

    # Parameter overrides
    pop.k = 0.3
    pop.vth = 120
    pop.importation_rate = 0.005

    pop.burn_in()
    pop.timestep(30*12)

    plt.plot(pop.mf_prev)
    plt.xlabel("Time (months)")
    plt.ylabel("Mf prevalence")
    plt.show()
