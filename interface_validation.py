import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import csv
import os
from datetime import datetime
from etl_validation import validar_migracao_detalhada

def escolher_arquivos(output_area, chave_entry):
    chave_texto = chave_entry.get().strip()
    if not chave_texto:
        messagebox.showwarning("Aviso", "Você precisa informar pelo menos uma coluna-chave.")
        return

    chaves = [c.strip() for c in chave_texto.split(",")]

    caminho_ecc = filedialog.askopenfilename(title="Selecione o CSV do ECC", filetypes=[("CSV files", "*.csv")])
    caminho_hana = filedialog.askopenfilename(title="Selecione o CSV do HANA", filetypes=[("CSV files", "*.csv")])
    if caminho_ecc and caminho_hana:
        try:
            (inconsistencias, qtd_ecc, qtd_hana,
             ausentes, inesperados, analise_extra,
             nome_ecc, nome_hana, data_execucao, tempo_execucao) = validar_migracao_detalhada(caminho_ecc, caminho_hana, chaves)

            output_area.delete(1.0, tk.END)
            output_area.insert(tk.END, f"📊 Resumo da Validação\n")
            output_area.insert(tk.END, f"- Arquivo ECC: {nome_ecc}\n")
            output_area.insert(tk.END, f"- Arquivo HANA: {nome_hana}\n")
            output_area.insert(tk.END, f"- Data de execução: {data_execucao}\n")
            output_area.insert(tk.END, f"- Tempo de execução: {tempo_execucao} segundos\n")
            output_area.insert(tk.END, f"- Registros no ECC: {qtd_ecc}\n")
            output_area.insert(tk.END, f"- Registros no HANA: {qtd_hana}\n")
            output_area.insert(tk.END, f"- Registros ausentes (ECC → HANA): {len(ausentes)}\n")
            output_area.insert(tk.END, f"- Registros inesperados (HANA → ECC): {len(inesperados)}\n")
            output_area.insert(tk.END, f"- Total de inconsistências: {len(inconsistencias)}\n")

            if inconsistencias:
                output_area.insert(tk.END, "\n⚠️ Inconsistências encontradas:\n")
                for inc in inconsistencias[:10]:
                    output_area.insert(tk.END, f"ID={inc['ID']} | Coluna={inc['Coluna']} | ECC={inc['ECC_valor']} | HANA={inc['HANA_valor']} | Erro={inc['Erro']}\n")

            if analise_extra:
                output_area.insert(tk.END, "\n🔎 Análise de Ausentes/Inesperados:\n")
                for a in analise_extra:
                    output_area.insert(tk.END, f"ECC_ID={a['ECC_ID']} | HANA_ID={a['HANA_ID']} | Resultado={a['Resultado']}\n")

            # Pasta fixa para relatórios
            pasta_relatorios = r"C:\Users\pedro\OneDrive\Área de Trabalho\validar_bases\Relatorios"
            os.makedirs(pasta_relatorios, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            relatorio = os.path.join(pasta_relatorios, f"relatorio_inconsistencias_{timestamp}.csv")

            with open(relatorio, "w", newline='', encoding="utf-8") as f:
                writer = csv.writer(f)

                # Cabeçalho
                writer.writerow(["Arquivo ECC", nome_ecc])
                writer.writerow(["Arquivo HANA", nome_hana])
                writer.writerow(["Data de execução", data_execucao])
                writer.writerow(["Tempo de execução (s)", tempo_execucao])
                writer.writerow([])

                # Resumo estatístico
                writer.writerow(["Resumo Estatístico"])
                writer.writerow(["Registros no ECC", qtd_ecc])
                writer.writerow(["Registros no HANA", qtd_hana])
                writer.writerow(["Registros ausentes (ECC → HANA)", len(ausentes)])
                writer.writerow(["Registros inesperados (HANA → ECC)", len(inesperados)])
                writer.writerow(["Total de inconsistências", len(inconsistencias)])
                writer.writerow([])

                # Inconsistências detalhadas
                writer.writerow(["ID", "Coluna", "ECC_valor", "HANA_valor", "Erro"])
                for inc in inconsistencias:
                    writer.writerow([inc["ID"], inc["Coluna"], inc["ECC_valor"], inc["HANA_valor"], inc["Erro"]])

                # Análise extra
                if analise_extra:
                    writer.writerow([])
                    writer.writerow(["Análise de Ausentes/Inesperados"])
                    writer.writerow(["ECC_ID", "HANA_ID", "Resultado"])
                    for a in analise_extra:
                        writer.writerow([a["ECC_ID"], a["HANA_ID"], a["Resultado"]])

            output_area.insert(tk.END, f"\n📂 Relatório salvo em: {relatorio}\n")

        except ValueError as e:
            messagebox.showerror("Erro", str(e))
    else:
        messagebox.showwarning("Aviso", "Você precisa selecionar os dois arquivos CSV.")

def criar_interface():
    root = tk.Tk()
    root.title("Validação de Migração ECC → HANA")

    frame = tk.Frame(root)
    frame.pack(pady=10)

    tk.Label(frame, text="Colunas-chave (separadas por vírgula):").pack(side=tk.LEFT, padx=5)
    chave_entry = tk.Entry(frame, width=40)
    chave_entry.pack(side=tk.LEFT, padx=5)

    btn = tk.Button(root, text="Selecionar arquivos e validar", command=lambda: escolher_arquivos(output_area, chave_entry))
    btn.pack(pady=10)

    output_area = scrolledtext.ScrolledText(root, width=100, height=30)
    output_area.pack(padx=10, pady=10)

    root.mainloop()