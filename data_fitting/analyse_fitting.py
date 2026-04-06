import polars as pl
import matplotlib.pyplot as plt

from model.parameters import PARAMS

results = pl.read_csv("abc_town_results\\abc_bounds_best.csv")

# For each town, print histogram plots of the posterior pairs given by the ABC-SMC process
for town in range(10):
    print(f"town {town}")
    town0 = results.filter(pl.col("town")==town)
    name = PARAMS["locations"][town]

    fig, (dFig, kFig, vthFig) = plt.subplots(1,3)
    fig.set_size_inches(15, 5, forward=True)

    dFig.hist2d(town0.get_column("k"), town0.get_column("vth"), bins=40)
    dFig.set(xlabel="k", ylabel="V:H")

    kFig.hist(town0.get_column("vth"), bins = 100)
    kFig.set_title(f"V:H for town {name}")

    vthFig.hist(town0.get_column("k"), bins = 100)
    vthFig.set_title(f"k for town {name}")
    plt.show()
