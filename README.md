# Togo TRANSFIL Model

This repository (repo) is storage for a metapopulation TRANSFIL Model built to model Togo.

## Understanding the Repository Structure

This repo has four main sections:

 - **Data fitting** - The scripts used to run and analyse the ABC-SMC data fitting aswell as a folder of posterior results for different iterations of the fitting algorithm
 - **Model** - The components of the mathematical model
 - **Simulations** - Saved simulation results under different model conditions
 - **main.py** - The entrypoint to the code. Initially set up with an example script, running the model 1000 times, and printing a plot of the median and interquartile lines


## Repository File Structure

    |   main.py # run and coordinate code here
    |   RCode.R # for geodata mapping
    |   requirements.txt # list of required python packages for running the project

    +---Data_Fitting
    |   |   analyse_fitting.py # generates histograms to visualise data fitting results
    |   |   data_fitting_epsilon.py # functions to perform the ABC-SMC data fitting
    |   |
    |   \---abc_town_results # contains sets of data fitting final accepted results

    +---model 
    |       Burkina_Faso_dynamics.py # simulates refugee immigration
    |       human_dynamics.py # simulates human, birth, death, and aging
    |       larvae_dynamics.py # calculates larvae burden of a mosquito population
    |       metapop_dynamics.py # moves individuals between towns
    |       mf_dynamics.py # finds individuals' mf densities
    |       Nigeria_dynamics.py # moves individuals to and from Nigeria
    |       parameters.py # contains all parameter values
    |       population.py # coordinates the model activities
    |       testing_dynamics.py # simulates testing of the population
    |       worm_dynamics.py # simulates individuals gaining and losing worms
    |
    \---Simulations # contains files of saved simulation data

## To keep in mind when running the code

I have intentionally designed the code to be very modular, with the model broken down into functional stages. Each major module of the model (e.g. human_dynamics or metapopulation_dynamics) has a ```step``` function that controls and runs the key processes of that module. To give a greater degree of control, the order of events within the Population timestep() functions can be put in any order, with the exception that the Nigeria dynamics step must be after the metapopulation dynamics step if both are being used.

## Running the Model

As prerequisites, I am assuming you have Python, pip, VS Code, and the VS Code Python extension installed and ready. I would also advise you set up and activate a virtual environment (VENV) to run the code in, however, this isn't required. If you are new to using git and want guidance on how to clone this repository, please see https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository.

After cloning the repository, follow these steps to run the model:

1) Ensure you have set the correct root directory, I recommend using the VS Code terminal (powershell) and the command 'cd' (on a Windows machine) to navigate to the ```TOGO-TRANSFIL-MODEL``` folder
2) Once your directory is correctly set, run the following command in the terminal to install the necessary Python packages to run the model:
```
pip install -r requirements.txt
```
3) You can now access the model, fitting functions, and data by running main.py. You can do this two ways:
    - With the main.py file open in the editor, click the ```Run Python File``` (triangle) button (located at the top right corner of editor window)
    - Or... run the script via the terminal using the Python command:
    ```Python main.py``` . Use this method if you want to run multiple scripts at the same time (you may open a new terminal window for each script). This method relies on you having correctly set your root directory to the directory where the main.py you want to run is located. For more details on how to do this, see https://docs.python.org/3/using/cmdline.html.


## Contact

If you have any issues running the code, please email me via my university student email address.
