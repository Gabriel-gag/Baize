from pyteomics import mzid
import pandas as pd

file_path = r"C:\Users\gabrielag\Downloads\Prostate_Urine_01_01_27Jun11_Earth_11-04-23_msgfplus.mzid"

def finalize_urine_markers(path):
    reader = mzid.MzIdentML(path)
    clean_markers = []
    
    print("Extraindo e limpando marcadores de urina...")
    
    # Varredura no DBSequence que é onde os nomes estão
    for db_seq in reader.iterfind('DBSequence'):
        acc = db_seq.get('accession')
        if acc:
            # 1. Ignorar decoys (XXX)
            if acc.startswith('XXX_'):
                continue
            
            # 2. Limpar prefixo de contaminantes
            clean_id = acc.replace('Contaminant_', '')
            
            # 3. Remover o sufixo _HUMAN para facilitar busca por Gene Name
            clean_id = clean_id.split('_')[0]
            
            clean_markers.append(clean_id)

    # Remover duplicatas e criar DataFrame
    df = pd.DataFrame(list(set(clean_markers)), columns=['Marker_Name'])
    return df

try:
    df_urine_reference = finalize_urine_markers(file_path)
    print(f"\nSucesso! {len(df_urine_reference)} marcadores únicos de urina extraídos.")
    print("\n--- Exemplos de Marcadores Prontos ---")
    print(df_urine_reference.head(15))
    
    # Salvar para usar no seu programa principal
    df_urine_reference.to_csv("marcadores_referencia_urina.csv", index=False)
except Exception as e:
    print(f"Erro: {e}")