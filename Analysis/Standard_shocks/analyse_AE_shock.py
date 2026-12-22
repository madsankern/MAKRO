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

# a. write type of shock to analyse
shock_type = 'Importpris_ufin'

# b. load .gdx files
base = dt.Gdx('Gdx/baseline.gdx')
shock = dt.Gdx(f'Gdx/{shock_type}.gdx')

# commiter gdx filen ved at skrive
# git add -f Analysis/Standrd_shocks/Gdx/MY_SHOCK.gdx
# git commmit "Added MY_SHOCK"
# git push

#%%
# c. analyse specific variable
var = 'nLFuldtid'
res = mk.get_df(shock,base,var,'s_','tot')

#%%

plt.plot(res['t'],res['diff'])

#%% Write code to decompose GDP impule response

import polars as pl

def decomp_gdp(model_shock,model_base,do_plot=True):

  # components:  Y = C + I + G + (X-M)

  # a. calc pct. deviation from base
  res = {}
  res['C'] = mk.get_df(model_shock,model_base,'qC','c_','cTot')
  res['I'] = mk.get_df(model_shock,model_base,'qI','i_','iTot')
  res['G'] = mk.get_df(model_shock,model_base,'qG','g_','gTot')
  res['X'] = mk.get_df(model_shock,model_base,'qX','x_','xTot')
  res['M'] = (
    mk.get_df(model_shock,model_base,'qM','s_','tot')
    .with_columns(-pl.col('diff'))
    )

  # b. combine into dataframe
  df = res['C'].rename({'diff':'C_diff'}).drop('qC_shock','qC_base') # use as master

  for component in ['I','G','X','M']:

    # i. rename difference for no merge conflicts
    to_join = (
      res[component]
      .rename({'diff':f'{component}_diff'})
      .drop(f'q{component}_shock',f'q{component}_base')
      )

    # ii. join dataframes
    df = df.join(to_join,on='t',how='inner')

  # c. plot results
  if do_plot:
    
    for component in ['C','I','G','X','M']:
      plt.plot(df['t'],df[f'{component}_diff'],label=component)
    
    plt.hlines(y=0, xmin=df['t'].min(), xmax=df['t'].max(), ls='--', colors='k')
    plt.legend()

  return df

#%%

res = decomp_gdp(shock,base,True)

  