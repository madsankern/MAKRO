#%% Import and setup

import os 
import sys
import subprocess
import dreamtools as dt
from dreamtools.gamY import run
import shutil
import webbrowser

import matplotlib.pyplot as plt
from aetools import makro as mk # mfa defined package

# a. set local paths
root = dt.find_root()
sys.path.insert(0, root)
import paths

dt.gamY.variable_equation_prefix = "E_"

# b. set working directory
os.chdir(fr"{root}/Analysis/Standard_shocks")

# c. copy baseline gdx to gdx folde
shutil.copy(r"../../Model/Gdx/baseline.gdx", r"Gdx/baseline.gdx")

# d. opbygger modellen
dt.gamY.variable_equation_prefix = "E_"
run(r"../../Model/settings.gms", s=r"Savepoints/settings")
run(r"../../Model/sets.gms", r=r"Savepoints/settings", s=r"Savepoints/sets")
run(r"../../Model/variables.gms", r=r"Savepoints/sets", s=r"Savepoints/variables")
run(r"../../Model/growth_inflation_adjustment.gms", r=r"Savepoints/variables", s=r"Savepoints/growth_inflation_adjustment")
run(r"../../Model/bounds.gms", r=r"Savepoints/growth_inflation_adjustment", s=r"Savepoints/bounds")
run(r"../../Model/equations.gms",  r=r"Savepoints/bounds", s=r"Savepoints/equations")

#%% Run shock(s)

run("AE_shocks.gms", r="../../Model/Savepoints/equations")

#%% Unpack

# a. get .gdx files
base = dt.Gdx('Gdx/baseline.gdx')
shock = dt.Gdx('Gdx/Bundskat_ufin.gdx')

# b. analyse specific variable
var = 'nLFuldtid'
res = mk.get_df(shock,base,var,'s_','tot')

#%%

plt.plot(res['t'],res['diff'])