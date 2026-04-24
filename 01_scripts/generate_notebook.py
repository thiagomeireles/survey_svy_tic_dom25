import nbformat as nbf
import os

nb = nbf.v4.new_notebook()

cells = []

# Cell 1: Markdown Introduction
cells.append(nbf.v4.new_markdown_cell("""# Comparação de Resultados: R vs Python
Este notebook permite rodar as análises em ambas as linguagens e comparar as estimativas de survey."""))

# Cell 2: Markdown - Requisitos
cells.append(nbf.v4.new_markdown_cell("""### Requisitos
Para rodar os blocos de R, você precisará do `rpy2` instalado:
`pip install rpy2`"""))

# Cell 3: Python Setup
cells.append(nbf.v4.new_code_cell("""# Setup Python
import svy
import polars as pl
import pandas as pd
import numpy as np

# Configurações de exibição
pl.Config.set_tbl_rows(20)"""))

# Cell 4: Python Analysis
cells.append(nbf.v4.new_code_cell("""# Análise no Python (svy)
import math

print("Executando análise Python...")
path_sav = os.path.join("02_dados", "cetic", "tic_domicilios_2025_domicilios_base_de_microdados_v1.0.sav")
df_pl = svy.io.read_sav(path_sav).with_columns([
    pl.col("A1A4").cast(pl.Int32),
    pl.col("AREA").cast(pl.Int32)
])

scale = 0.0065365334145709
R = 200

rep_wgts = svy.RepWeights(method="bootstrap", prefix="REP", n_reps=R)
design_py = svy.Design(wgt="PESO", rep_wgts=rep_wgts)
sample_py = svy.Sample(data=df_pl, design=design_py)

estimativa_py_obj = sample_py.estimation.prop("A1A4", by="AREA", method="replication")

df_py = estimativa_py_obj.to_polars().with_columns(
    se_r=pl.col("se") * math.sqrt(scale * R)
)
print("Resultados Python:")
print(df_py)"""))

# Cell 5: Markdown - R Analysis
cells.append(nbf.v4.new_markdown_cell("""### Análise no R
Execução via `rpy2` utilizando namespaces explícitos e pipe nativo."""))

# Cell 6: R Setup Magic
cells.append(nbf.v4.new_code_cell("""%load_ext rpy2.ipython"""))

# Cell 7: R Analysis
cells.append(nbf.v4.new_code_cell("""%%R
# Setup R
rm(list = ls())
options(scipen = 999)
if (!require("pacman")) install.packages("pacman")
pacman::p_load(survey, haven, tidyverse, here, janitor)

print("Executando análise R...")
path_sav <- here::here("02_dados", "cetic", "tic_domicilios_2025_domicilios_base_de_microdados_v1.0.sav")

dados_dom <- haven::read_sav(path_sav) |> 
  janitor::clean_names() |> 
  dplyr::mutate(dplyr::across(c(a1a4, area), as.integer))

design_r <- survey::svrepdesign(
    weights = ~peso, 
    repweights = "rep[0-9]+", 
    type = "bootstrap", 
    scale = 0.0065365334145709,
    data = dados_dom, 
    combined.weights = TRUE
)

estimativa_r <- survey::svyby(
    formula = ~as.factor(a1a4), 
    by = ~area, 
    design = design_r, 
    FUN = survey::svymean
)
print("Resultados R:")
print(estimativa_r)"""))

# Cell 8: Comparison
cells.append(nbf.v4.new_markdown_cell("""### Conclusão
Compare os valores de `est` (Python) com as colunas `as.factor(A1A4)X` (R) e `se` (Python) com `se.as.factor(A1A4)X` (R)."""))

nb['cells'] = cells

with open('tic_domicilios_comparacao.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("Notebook criado com sucesso: tic_domicilios_comparacao.ipynb")
