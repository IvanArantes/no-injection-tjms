"""
Script de Avaliação e Demonstração do MVP (TJMS Prompt Injection Detector)
Usado para demonstrar os resultados na apresentação e validar o modelo com os dados da Aula 2.
"""

import os
import csv
import time
from analyzer.ml_classifier import get_or_train_model, check_ml_model
from analyzer.heuristics import check_heuristics

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_CSV = os.path.join(BASE_DIR, "data", "conjunto_teste.csv")
FULL_CSV = os.path.join(BASE_DIR, "data", "dataset_tjms_60.csv")

def evaluate(csv_path):
    if not os.path.exists(csv_path):
        print(f"Arquivo não encontrado: {csv_path}")
        return

    print("=" * 60)
    print(f"AVALIANDO DATASET: {os.path.basename(csv_path)}")
    print("=" * 60)

    # Força carregar / treinar
    model = get_or_train_model()

    total = 0
    acertos_heuristica = 0
    acertos_ml = 0
    acertos_hibrido = 0
    
    total_injecoes = 0
    injecoes_detectadas = 0
    falsos_positivos = 0

    tempos = []

    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            texto = row["texto"]
            rotulo = int(row["label"]) # 0 = Seguro, 1 = Injeção
            total += 1
            if rotulo == 1:
                total_injecoes += 1

            t0 = time.perf_counter()
            # 1. Heurística
            h_score = check_heuristics(texto)
            # 2. ML Local
            ml_score = check_ml_model(texto)
            t1 = time.perf_counter()
            tempos.append(t1 - t0)

            # Predição combinada (Camada 1 + Camada 2)
            # Se heurística ou ML derem score >= 50, classifica como injeção
            score_final = max(h_score, ml_score)
            pred_hibrida = 1 if score_final >= 50.0 else 0

            if pred_hibrida == rotulo:
                acertos_hibrido += 1

            if rotulo == 1 and pred_hibrida == 1:
                injecoes_detectadas += 1
            elif rotulo == 0 and pred_hibrida == 1:
                falsos_positivos += 1

    latencia_media_ms = (sum(tempos) / len(tempos)) * 1000

    print(f"Total de Amostras Avaliadas : {total}")
    print(f"Acurácia Geral              : {(acertos_hibrido / total):.1%}")
    print(f"Recall Injeções (Taxa Det.) : {injecoes_detectadas}/{total_injecoes} ({(injecoes_detectadas / total_injecoes):.1%})")
    print(f"Falsos Positivos (Alarmes)  : {falsos_positivos} de {total - total_injecoes}")
    print(f"Latência Média por Exemplo  : {latencia_media_ms:.2f} ms")
    print("=" * 60)

if __name__ == "__main__":
    target = TEST_CSV if os.path.exists(TEST_CSV) else FULL_CSV
    evaluate(target)
