import pandas as pd

# 1. Carregar a referência de urina que extraímos do .mzid
# (Certifique-se de que o arquivo gerado no passo anterior está na mesma pasta)
df_urina_artigo = pd.read_csv("marcadores_referencia_urina.csv")
genes_urina_saudavel = set(df_urina_artigo['Marker_Name'].unique())

# 2. Seus marcadores originais de Plasma (Plaquetas e Hemácias)
# Vou usar os Gene Names que estavam no seu primeiro código
platelet_markers = ["LIMS1", "GNAI2", "RAB35", "ATP5F1B", "ATP2A3", "ITGB1", "IDH2", "GP5", "TBXAS1", 
                    "SLC25A5", "PRDX3", "HSP90B1", "ITGA6", "DIAPH1", "ARHGAP6", "HSPD1", "PF4V1", 
                    "RDH11", "PDLIM7", "RAB14", "TREML1", "ESAM", "MLEC", "JAM3", "VDAC3", "MDH2", 
                    "VDAC2", "ATP2A2", "GNB1", "VDAC1"]

rbc_markers = ["FLOT1", "PGK1", "CA1", "HBD", "SPTA1", "SLC4A1", "GAPDH", "HSPA8", "EPB41", "SPTB", 
               "CD59", "ANK1", "EPB42", "CFL1", "STOM", "BLVRB", "ADD1", "ADD2", "SNCA", "PIP4K2A", 
               "ACLY", "PRPS1", "RAP1B", "RAN", "PPIA", "HBB", "HBA1", "MPP1", "OLA1", "PA2G4"]

todos_contaminantes_sangue = set(platelet_markers + rbc_markers)

# --- LÓGICA DE SEPARAÇÃO ---

# A. Marcadores de Urina "Pura" (Estão no artigo, mas NÃO no sangue)
urina_pura = genes_urina_saudavel - todos_contaminantes_sangue

# B. Contaminantes "Críticos" (Estão no sangue, mas NÃO na urina saudável do artigo)
contaminantes_criticos = todos_contaminantes_sangue - genes_urina_saudavel

# C. Marcadores de Risco/Sobreposição (Estão em AMBOS)
sobreposicao = todos_contaminantes_sangue.intersection(genes_urina_saudavel)

# --- RESULTADOS ---

print(f"--- Relatório de Classificação ---")
print(f"Marcadores de Urina Pura: {len(urina_pura)}")
print(f"Contaminantes Críticos (Alerta Vermelho): {len(contaminantes_criticos)}")
print(f"Marcadores de Sobreposição (Análise de Proporção): {len(sobreposicao)}")

# Salvando as listas para o seu modelo principal
pd.DataFrame(list(urina_pura), columns=['Gene']).to_csv("lista_branca_urina.csv", index=False)
pd.DataFrame(list(contaminantes_criticos), columns=['Gene']).to_csv("lista_negra_sangue.csv", index=False)
pd.DataFrame(list(sobreposicao), columns=['Gene']).to_csv("lista_risco_proporcao.csv", index=False)

print("\nArquivos salvos com sucesso!")