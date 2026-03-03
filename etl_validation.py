import csv
import os
import time
from datetime import datetime

import unicodedata
import re

def normalizar_valor(valor: str) -> str: #valores ficam padronizados
    if valor is None:
        return ""
    # Remove espaços extras e zeros à esquerda
    valor = valor.strip().lstrip("0").upper()
    # Remove acentos (ex.: Á -> A, Ç -> C)
    valor = unicodedata.normalize("NFD", valor)
    valor = valor.encode("ascii", "ignore").decode("utf-8")
    # Remove caracteres especiais (mantém apenas letras e números)
    valor = re.sub(r'[^A-Z0-9]', '', valor)
    return valor

def ler_csv_como_dict(caminho: str, chaves: list[str]):
    registros = {}
    with open(caminho, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for chave in chaves:
            if chave not in reader.fieldnames:
                raise ValueError(f"A coluna '{chave}' não existe no arquivo {caminho}.")
        for row in reader:
            chave_composta = "|".join([row[ch] for ch in chaves])
            registros[chave_composta] = row
    return registros, reader.fieldnames

def validar_migracao_detalhada(caminho_ecc: str, caminho_hana: str, chaves: list[str]):
    inicio = time.time()

    ecc_dict, ecc_cols = ler_csv_como_dict(caminho_ecc, chaves)
    hana_dict, hana_cols = ler_csv_como_dict(caminho_hana, chaves)

    inconsistencias = []
    colunas_comuns = [col for col in ecc_cols if col not in chaves and col in hana_cols]

    # Comparação célula a célula
    for id_registro in set(ecc_dict.keys()) & set(hana_dict.keys()):
        row_ecc = ecc_dict[id_registro]
        row_hana = hana_dict[id_registro]

        # Comparação das chaves
        for chave in chaves:
            if row_ecc[chave] != row_hana[chave]:
                if normalizar_valor(row_ecc[chave]) == normalizar_valor(row_hana[chave]):
                    inconsistencias.append({
                        "ID": id_registro,
                        "Coluna": chave,
                        "ECC_valor": row_ecc[chave],
                        "HANA_valor": row_hana[chave],
                        "Erro": "Diferença de conformidade (formato diferente)"
                    })
                else:
                    inconsistencias.append({
                        "ID": id_registro,
                        "Coluna": chave,
                        "ECC_valor": row_ecc[chave],
                        "HANA_valor": row_hana[chave],
                        "Erro": "Diferença de integridade (conteúdo divergente)"
                    })

        # Comparação das colunas comuns
        for col in colunas_comuns:
            if row_ecc[col] != row_hana[col]:
                if normalizar_valor(row_ecc[col]) == normalizar_valor(row_hana[col]):
                    inconsistencias.append({
                        "ID": id_registro,
                        "Coluna": col,
                        "ECC_valor": row_ecc[col],
                        "HANA_valor": row_hana[col],
                        "Erro": "Diferença de conformidade (formato diferente)"
                    })
                else:
                    inconsistencias.append({
                        "ID": id_registro,
                        "Coluna": col,
                        "ECC_valor": row_ecc[col],
                        "HANA_valor": row_hana[col],
                        "Erro": "Diferença de integridade (conteúdo divergente)"
                    })

    # Ausentes e inesperados
    ausentes = list(set(ecc_dict.keys()) - set(hana_dict.keys()))
    inesperados = list(set(hana_dict.keys()) - set(ecc_dict.keys()))

    # Análise extra - verifica se ausentes e inesperados podem ser equivalentes após normalização
    analise_extra = []
    if len(ausentes) != 0 and len(inesperados) != 0: 
        for i in range(min(len(ausentes), 5)):
            id_ecc = ausentes[i]
            id_hana = inesperados[i]
            row_ecc = ecc_dict[id_ecc]
            row_hana = hana_dict[id_hana]

            iguais_normalizados = True
            for col in colunas_comuns + chaves:
                if normalizar_valor(row_ecc[col]) != normalizar_valor(row_hana[col]):
                    iguais_normalizados = False
                    break

            if iguais_normalizados:
                analise_extra.append({
                    "ECC_ID": id_ecc,
                    "HANA_ID": id_hana,
                    "Resultado": "Erro de conformidade: informação íntegra, formato diferente"
                })
            else:
                analise_extra.append({
                    "ECC_ID": id_ecc,
                    "HANA_ID": id_hana,
                    "Resultado": "Erro de integridade: informação divergente"
                })

    fim = time.time()
    tempo_execucao = round(fim - inicio, 2)
    data_execucao = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return (inconsistencias, len(ecc_dict), len(hana_dict),
            ausentes, inesperados, analise_extra,
            os.path.basename(caminho_ecc), os.path.basename(caminho_hana),
            data_execucao, tempo_execucao)