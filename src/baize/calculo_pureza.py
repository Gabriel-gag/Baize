import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages
from pandas import ExcelWriter

# --- NOVAS FUNÇÕES DE APOIO ---

def load_urine_markers():
    """Carrega as listas geradas pelo comparador de mzid"""
    try:
        white = pd.read_csv("lista_branca_urina.csv")['Gene'].tolist()
        black = pd.read_csv("lista_negra_sangue.csv")['Gene'].tolist()
        return white, black
    except FileNotFoundError:
        print("Erro: Arquivos de lista branca/negra não encontrados. Rode o script de filtragem primeiro.")
        return [], []

def run_purity_analysis(pg_matrix, markers, label):
    """Calcula a proporção da intensidade de uma lista específica sobre o total"""
    # Filtra apenas o que existe na matriz para evitar erros
    valid_markers = [m for m in markers if m in pg_matrix.index]
    
    marker_exp = pg_matrix.loc[valid_markers].sum(axis=0)
    total_exp = pg_matrix.sum(axis=0)
    
    res = pd.DataFrame({
        'Sample_ID': pg_matrix.columns,
        'index_value': (marker_exp / total_exp).values
    })
    res.set_index('Sample_ID', inplace=True)
    return res

# --- FUNÇÃO PRINCIPAL ADAPTADA ---

def main_expanded(base_save_dir, input_file):
    # 1. Setup Inicial
    os.makedirs(base_save_dir, exist_ok=True)
    pg_matrix = pd.read_excel(input_file) # Ou read_csv
    pg_matrix.set_index(pg_matrix.columns[0], inplace=True)
    
    # Limpeza básica (remover decoys e strings vazias)
    pg_matrix = pg_matrix[~pg_matrix.index.str.contains('XXX_|Contaminant_', na=False)]
    
    # 2. Carregar Marcadores (Originais + Novos)
    # Plasma (Seus originais)
    platelet_marker = ["LIMS1", "GNAI2", "GP9"] # ... (coloque sua lista completa aqui)
    rbc_marker = ["HBA1", "HBB", "CA1"]       # ... (coloque sua lista completa aqui)
    
    # Urina (Novos marcadores do mzid)
    white_urine, black_blood = load_urine_markers()

    # 3. Definir o que será processado
    # Formato: (Nome_Aba, Lista_Marcadores, Cor, Titulo_Grafico)
    tasks = [
        ("Plasma_Platelet", platelet_marker, "blue", "Plasma: Platelet Contamination"),
        ("Plasma_RBC", rbc_marker, "red", "Plasma: Erythrocyte Contamination"),
        ("Urine_Purity", white_urine, "green", "Urine: Purity Index (White List)"),
        ("Urine_Blood", black_blood, "darkred", "Urine: Blood Contamination (Black List)")
    ]

    results_dict = {}
    
    # 4. Loop de Processamento e Plotagem
    pdf_path = os.path.join(base_save_dir, "Contamination_Report_Full.pdf")
    
    with PdfPages(pdf_path) as pdf:
        for sheet_name, markers, color, title in tasks:
            if not markers: continue
            
            # Cálculo
            df_res = run_purity_analysis(pg_matrix, markers, sheet_name)
            results_dict[sheet_name] = df_res.reset_index()

            # Plotagem
            fig, ax = plt.subplots(figsize=(10, 5))
            sns.barplot(x=df_res.index, y='index_value', data=df_res, color=color, ax=ax)
            
            mean_val = df_res['index_value'].mean()
            ax.axhline(mean_val, color='black', linestyle='--', label=f'Mean: {mean_val:.4f}')
            
            ax.set_title(title)
            ax.legend()
            plt.xticks(rotation=90)
            plt.tight_layout()
            
            pdf.savefig(fig)
            plt.close(fig)

    # 5. Salvar Excel com Múltiplas Abas
    excel_path = os.path.join(base_save_dir, "Contamination_Analysis_Full.xlsx")
    with pd.ExcelWriter(excel_path) as writer:
        for sheet_name, df in results_dict.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)

    print(f"Sucesso! Relatório PDF e Excel (com abas de Plasma e Urina) gerados em {base_save_dir}")

# Para rodar:
# main_expanded('Resultados_Combinados', 'seu_arquivo.xlsx')