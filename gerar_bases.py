import csv
import random
from datetime import datetime, timedelta
import os

# Caminho fixo para salvar as bases
pasta_bases = r"C:\Users\pedro\OneDrive\Área de Trabalho\validar_bases\Bases"
os.makedirs(pasta_bases, exist_ok=True)

# Colunas fixas
colunas = ["PERNR", "ENAME", "ORGEH", "STELL", "BEGDA", "ENDDA"]

# Valores possíveis
nomes = ["João Silva","João-Silva", "Maria    Souza", "Carlos_Lima", "    Ana Costa", "Pedro Rocha",
         "Luiza#Alves","Luiza Alves", "Ricardo Gomes    ","Ricardo Gomes", "_Paula_Mendes_","Paula Mendes", "Fernando,Reis","Fernando Reis" "Carla.Nunes"]
departamentos = ["RH", "TI", "Financeiro", "Jurídico", "Marketing"]
cargos = ["Analista", "Desenvolvedor", "Coordenador", "Advogada", "Consultora",
          "Gerente", "Assistente", "Estagiário", "Coordenadora"]

def gerar_data_inicio():
    inicio = datetime(2018, 1, 1)
    delta = timedelta(days=random.randint(0, 2000))
    return (inicio + delta).strftime("%Y-%m-%d")

def gerar_data_fim():
    return "9999-12-31"

def gerar_base(nome_prefixo, quantidade_registros, alterar=False, timestamp=None):
    nome_arquivo = f"{nome_prefixo}_{timestamp}_{quantidade_registros}.csv"
    caminho = os.path.join(pasta_bases, nome_arquivo)

    with open(caminho, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(colunas)
        for i in range(1001, 1001 + quantidade_registros):
            nome = random.choice(nomes)
            depto = random.choice(departamentos)
            cargo = random.choice(cargos)
            begda = gerar_data_inicio()
            endda = gerar_data_fim()

            if alterar and random.random() < 0.05:
                if random.random() < 0.5:
                    begda = begda.replace("-", "/")  # diferença de formato (conformidade)
                else:
                    cargo = cargo + " Jr"  # diferença de conteúdo (integridade)

            writer.writerow([i, nome, depto, cargo, begda, endda])

    print(f"Base gerada: {caminho}")

# 🔹 Função principal para gerar as duas bases com quantidades diferentes
def gerar_bases(qtd_ecc, qtd_hana):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    gerar_base("ECC_base", qtd_ecc, alterar=False, timestamp=timestamp)
    gerar_base("HANA_base", qtd_hana, alterar=True, timestamp=timestamp)
    print(f"✅ Bases ECC ({qtd_ecc} registros) e HANA ({qtd_hana} registros) geradas!")

# Exemplo: ECC com 1500 registros e HANA com 1800 registros
gerar_bases(1000000, 1000000)