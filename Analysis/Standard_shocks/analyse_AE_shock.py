#%% Import and setup

import os 
import sys
import dreamtools as dt

import matplotlib.pyplot as plt
from aetools import makro as mk # mfa defined package

# a. set local paths
root = dt.find_root()
sys.path.insert(0, root)
import paths

# b. set working directory
os.chdir(fr"{root}/Analysis/Standard_shocks")

#%% Unpack models

# a. write type of shock to analyse
shock_type = 'Importpris_ufin'

# b. load .gdx files
base = dt.Gdx('Gdx/baseline.gdx')
shock = dt.Gdx(f'Gdx/{shock_type}.gdx')

# INFO: commit gdx filen ved at skrive (ellers er de gitignore)
# git add -f Analysis/Standrd_shocks/Gdx/MY_SHOCK.gdx
# git commmit "Added MY_SHOCK"
# git push

#%% Check output from model

# a. decompose gdp and plot
res = mk.decomp_gdp(shock,base,True)

# b. extract effect on qC
qC = mk.get_diff(shock,base,'qC','c_','cTot')

#%% Plot effect on qC

plt.plot(qC['t'],qC['qC_diff_rel'],label='pct change')
plt.plot(qC['t'],qC['qC_diff_bnp'],label='change rel. to base GDP')
plt.legend()
