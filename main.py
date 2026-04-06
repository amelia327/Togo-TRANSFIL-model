import matplotlib.pyplot as plt
import numpy as np

from model.population import Population

## Example code for running the model 10 times and plotting results
if __name__ == "__main__":
    # Population size
    pop_size = 100000

    # Initiate instance of the population
    pop = Population(pop_size)

    # Set timeframe you want simulations to run for
    months = 30

    # Number of runs
    runs = 10

    all_prev = np.zeros((runs, months, pop.num_locs ))

    for i in range(runs):
        print(i)
        pop.reset_simulations() # Resets the instance for the next run
        pop.timestep_metapop(months) # Run the model for the set number of months
        all_prev[i] = pop.worm_prev # Save the prevalences to the array to print later

    # Find the simulations' median, and IQR
    median = np.median(all_prev, axis =0)
    q25 = np.percentile(all_prev, 25, axis=0)
    q75 = np.percentile(all_prev, 75, axis=0)

    t = np.arange(0, months) # Array of timesteps
    plt.figure() # Begin figure

    # For each town, plot the median prevalence line and a ribbon to represent the IQR
    for i in range(pop.num_locs):
        line, = plt.plot(t, median[:,i], label=pop.locations[i])
        colour = line.get_color()
        plt.fill_between(t, q25[:,i], q75[:,i], color= colour, alpha=0.2)

    plt.ylim(0, 0.6)
    plt.xlabel("Time (months)")
    plt.ylabel("Worm prevalence")
    plt.title("Median and IQR of Worm Prevalence Across Towns")
    plt.legend()
    plt.show()
