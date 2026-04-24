import svy
import urllib.request
import tempfile
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    # 1. Definir a URL da base de dados fornecida
    url = "https://cetic.br/media/microdados/983/tic_domicilios_2025_domicilios_base_de_microdados_v1.0.sav"
    
    # 2. Por se tratar de um arquivo online, vamos baixá-lo temporariamente
    # (Ou ler do arquivo local se ele já existir na mesma pasta do script)
    local_filename = os.path.join("02_dados", "tic_domicilios_2025_domicilios_base_de_microdados_v1.0.sav")
    os.makedirs("02_dados", exist_ok=True)
    if not os.path.exists(local_filename):
        logger.info(f"Baixando base de dados de {url} ... Isso pode demorar alguns minutos.")
        urllib.request.urlretrieve(url, local_filename)
        logger.info("Download concluído!")
    
    import polars as pl
    import math
    logger.info("Carregando o arquivo na memória com svy.io...")
    # 3. Ler o arquivo SPSS (sav) diretamente com svy.io
    dados_dom = svy.io.read_sav(local_filename)
    
    # 4. Remover colunas desnecessárias, replicando o filtro feito com o dplyr select()
    cols_drop_exact = [
        "COD_SETOR", "COD_REGIAO", "A10", "CARTAS", "TIPO_PESQ", 
        "CLASSE_CB2015", "TEM_CELULAR_DIC_sum", "TOTALMORADORES", 
        "A_TOTAL", "DIC_TV", "DIC_RADIO", "A1_A_TIC", "A1_B_TIC", 
        "A1_C_TIC", "A7_1", "A7_3", "A7_4", "A7_5", "A7_6", "A7_7", 
        "A7_97", "A7_98", "QUINTIL_RENDA", "ESTRATO", "UPA" # ESTRATO e UPA também removidos depois no R
    ]
    
    colunas_dataset = dados_dom.columns
    # Lógica do contains("AJUDA") e ends_with("DESC")
    cols_ajuda = [c for c in colunas_dataset if "AJUDA" in c.upper()]
    cols_desc = [c for c in colunas_dataset if c.upper().endswith("DESC")]
    
    todas_removidas = set(cols_drop_exact + cols_ajuda + cols_desc)
    colunas_mantidas = [c for c in colunas_dataset if c not in todas_removidas]
    
    # Filter dataset
    # Como svy geralmente carrega como df Polars, podemos dar um select:
    dados_dom = dados_dom.select(colunas_mantidas)
    
    # Garantir que as colunas categóricas não sejam floats
    dados_dom = dados_dom.with_columns([
        pl.col("A4").cast(pl.Int32),
        pl.col("AREA").cast(pl.Int32)
    ])
    
    # 5. Descobrir as colunas de peso das réplicas dinamicamente ("REP[0-9]+")
    import re
    rep_wgt_cols = [c for c in colunas_mantidas if re.match(r"^REP\d+$", c.upper())]
    
    # 6. Definir o desenho amostral complexo
    logger.info("Definindo o design amostral com os pesos em réplica (Bootstrap)...")
    
    rep_weights_config = svy.RepWeights(
        method=svy.EstimationMethod.BOOTSTRAP,
        prefix="REP",
        n_reps=len(rep_wgt_cols)
    )
    
    smp_design = svy.Design(
        wgt="PESO",
        rep_wgts=rep_weights_config
    )
    
    # 7. Criar o objeto Sample
    sample = svy.Sample(data=dados_dom, design=smp_design)
    
    # 8. Executar cálculo de estimativas para o indicador A4 (Acesso à Internet)
    logger.info("Processando as proporções da variável A4 por AREA...")
    
    # Filtrar apenas respostas válidas (Sim/Não) para simplificar a comparação se desejar, 
    # mas aqui manteremos todas as categorias conforme solicitado.
    estimativa_A4 = sample.estimation.prop("A4", by="AREA", method="replication")
    
    # Ajustar o erro padrão para espelhar a escala customizada do R (Canty-Davison com CETIC scale)
    scale_cetic = 0.0065365334145709
    num_reps = len(rep_wgt_cols)
    
    df_final = estimativa_A4.to_polars().with_columns(
        se_r=pl.col("se") * math.sqrt(scale_cetic * num_reps)
    )
    
    # 9. Exportar os resultados para CSV
    os.makedirs(os.path.join("03_outputs", "tabelas"), exist_ok=True)
    output_csv = os.path.join("03_outputs", "tabelas", "tic_domicilios_2025_python_estimativas.csv")
    logger.info(f"Exportando resultados para {output_csv}...")
    
    estimativa_A4.to_polars().write_csv(output_csv)
    logger.info("Exportação concluída!")

    print("\n---------------- Resultados Python svy (Indicador A4) ----------------")
    try:
        # Tenta imprimir o DataFrame Polars, que é mais seguro em consoles Windows
        
        # Atribuir rótulos para melhor leitura no console se possível
        # AREA: 1=Urbana, 2=Rural | A4: 1=Sim, 2=Não
        print(df_final)
    except Exception as e:
        logger.warning(f"Não foi possível imprimir os resultados no console: {e}")
        print("Os resultados foram salvos com sucesso no arquivo CSV.")
    print("----------------------------------------------------------------------\n")

if __name__ == "__main__":
    main()

