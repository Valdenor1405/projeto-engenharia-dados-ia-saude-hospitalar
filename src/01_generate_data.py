import numpy as np
import pandas as pd
from pathlib import Path

def generate_hospital_data(n=5000, seed=42):
    rng = np.random.default_rng(seed)
    setores = np.array(['Clínica Médica','Cardiologia','Ortopedia','Pediatria','UTI','Emergência','Oncologia'])
    convenios = np.array(['SUS','Particular','Operadora A','Operadora B','Operadora C'])
    sexo = np.array(['F','M'])
    idade = rng.integers(0, 95, n)
    setor = rng.choice(setores, n, p=[.18,.16,.14,.10,.13,.20,.09])
    dias = np.clip(rng.normal(4.5, 2.5, n), 1, 20).round(0).astype(int)
    uti = ((setor=='UTI') | (rng.random(n)<0.12)).astype(int)
    fc = np.clip(rng.normal(82, 18, n) + uti*8, 45, 160).round(0)
    spo2 = np.clip(rng.normal(96, 3, n) - uti*2 - (idade>70)*1.5, 70, 100).round(1)
    sistolica = np.clip(rng.normal(122, 20, n) + (idade>60)*8, 80, 220).round(0)
    glicose = np.clip(rng.normal(104, 38, n) + (idade>55)*10 + uti*8, 55, 420).round(0)
    creatinina = np.clip(rng.normal(1.0, .35, n) + (idade>70)*.25 + uti*.15, .4, 5).round(2)
    exames = rng.poisson(6, n) + uti*4 + (dias//3)
    custo = 600 + dias*rng.normal(950,180,n) + uti*rng.normal(6500,1400,n) + exames*85 + rng.normal(0,700,n)
    custo = np.clip(custo, 350, None).round(2)
    risco_base = -3.2 + 0.025*idade + 0.10*dias + 0.85*uti + 0.04*(100-spo2) + 0.20*(creatinina>1.4) + 0.25*(glicose>180)
    prob = 1/(1+np.exp(-risco_base))
    readmissao = (rng.random(n)<prob).astype(int)
    estoque = rng.choice(['Normal','Atenção','Crítico'], n, p=[.72,.20,.08])
    df = pd.DataFrame({
        'id_atendimento': np.arange(1, n+1),
        'data_atendimento': pd.date_range('2025-01-01', periods=n, freq='3H'),
        'idade': idade,
        'sexo': rng.choice(sexo, n),
        'setor': setor,
        'convenio': rng.choice(convenios, n),
        'dias_internacao': dias,
        'passou_uti': uti,
        'frequencia_cardiaca': fc,
        'saturacao_o2': spo2,
        'pressao_sistolica': sistolica,
        'glicose': glicose,
        'creatinina': creatinina,
        'qtd_exames': exames,
        'custo_total': custo,
        'status_estoque_medicamentos': estoque,
        'readmissao_30_dias': readmissao
    })
    return df

if __name__ == '__main__':
    out = Path('data/raw'); out.mkdir(parents=True, exist_ok=True)
    df = generate_hospital_data()
    df.to_csv(out/'hospital_raw.csv', index=False)
    print(f'Dataset gerado: {out/"hospital_raw.csv"} | Linhas: {len(df)}')
