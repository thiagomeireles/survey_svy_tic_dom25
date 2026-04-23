# ******************************************************************************
# *** Pesquisa TIC Domicílios 2025          
# *** Comparação de resultados R x Python (svy)
# ******************************************************************************

# 1. Setup de Ambiente ---------------------------------------------------------
rm(list = ls())
gc()
options(scipen = 999)
cat("\014")

if (!require("pacman")) install.packages("pacman")
pacman::p_load(tidyverse, survey, haven, here, janitor)

# 2. Leitura e Limpeza de Dados ------------------------------------------------
cat("Lendo a base de dados local...\n")
path_dados <- here::here("02_dados", "tic_domicilios_2025_domicilios_base_de_microdados_v1.0.sav")

dados_dom <- haven::read_sav(path_dados) |> 
  janitor::clean_names()

# Seleção de colunas relevantes (replicando lógica anterior)
# Nota: clean_names converte para minúsculo, então ajustamos as referências
dados_dom <- dados_dom |> 
  dplyr::select(-dplyr::any_of(c(
    "cod_setor", "cod_regiao", "a10", "cartas", 
    "tipo_pesq", "classe_cb2015", "tem_celular_dic_sum", 
    "totalmoradores", "a_total", "dic_tv", "dic_radio", 
    "a1_a_tic", "a1_b_tic", "a1_c_tic", "a7_1", "a7_3", 
    "a7_4", "a7_5", "a7_6", "a7_7", "a7_97", "a7_98", 
    "quintil_renda", "estrato", "upa"
  ))) |> 
  dplyr::select(-dplyr::contains("ajuda"), -dplyr::ends_with("desc")) |> 
  dplyr::mutate(dplyr::across(dplyr::any_of(c("a1a4", "area")), as.integer))

# 3. Desenho Amostral ----------------------------------------------------------
cat("Definindo o design amostral com os pesos em réplica (Bootstrap - Escala Rao-Wu)...\n")

# No survey, referenciamos as colunas com tilde (~)
design_dom <- survey::svrepdesign(
  weights = ~peso, 
  repweights = "rep[0-9]+", 
  type = "bootstrap", 
  scale = 0.0050251256281407, # Rao-Wu
  data = dados_dom, 
  combined.weights = TRUE
)

# 4. Cálculo das Proporções ----------------------------------------------------
cat("Processando as proporções da variável a4 por area...\n")

estimativa_a4 <- survey::svyby(
  formula = ~as.factor(a4), 
  by = ~area, 
  design = design_dom, 
  FUN = survey::svymean
)

cat("\n---------------- Resultados R survey (Indicador A4) ----------------\n")
print(estimativa_a4)
cat("--------------------------------------------------------------------\n")

# 5. Exportação ----------------------------------------------------------------
path_output <- here::here("03_outputs", "tabelas", "tic_domicilios_2025_r_estimativas.csv")
readr::write_csv(estimativa_a4, path_output)
cat("Resultados salvos em:", path_output, "\n")
