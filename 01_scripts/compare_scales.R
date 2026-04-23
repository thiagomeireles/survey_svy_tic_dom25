library(survey)
library(haven)
library(here)

path <- here::here('02_dados', 'tic_domicilios_2025_domicilios_base_de_microdados_v1.0.sav')
d <- read_sav(path)
d$A4 <- as.integer(d$A4)
d$AREA <- as.integer(d$AREA)

# Scale 1: Canty-Davison (1/153)
d1 <- svrepdesign(
    weights=~PESO, 
    repweights='REP[0-9]+', 
    type='bootstrap', 
    scale=0.006536533, 
    data=d, 
    combined.weights=TRUE
)

# Scale 2: Rao-Wu (1/199)
d2 <- svrepdesign(
    weights=~PESO, 
    repweights='REP[0-9]+', 
    type='bootstrap', 
    scale=0.005025126, 
    data=d, 
    combined.weights=TRUE
)

res1 <- svyby(~as.factor(A4), ~AREA, d1, svymean)
res2 <- svyby(~as.factor(A4), ~AREA, d2, svymean)

print("--- SCALE 0.006536533 (Canty-Davison) ---")
print(res1)
print("--- SCALE 0.005025126 (Rao-Wu) ---")
print(res2)
