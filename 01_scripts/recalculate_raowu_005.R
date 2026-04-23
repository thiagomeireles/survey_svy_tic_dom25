library(survey)
library(haven)
library(here)

path <- here::here('02_dados', 'tic_domicilios_2025_domicilios_base_de_microdados_v1.0.sav')
d <- read_sav(path)
d$A4 <- as.integer(d$A4)
d$AREA <- as.integer(d$AREA)

# Rao-Wu Scale adjusted to 3 decimal places
d_raowu <- svrepdesign(
    weights=~PESO, 
    repweights='REP[0-9]+', 
    type='bootstrap', 
    scale=0.005, 
    data=d, 
    combined.weights=TRUE
)

res <- svyby(~as.factor(A4), ~AREA, d_raowu, svymean)

print("--- RAO-WU SCALE 0.005 ---")
print(res)
