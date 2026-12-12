"""Gera um histórico FICTÍCIO (30 dias, cada REP nas duas tarefas) a partir de dados_base.csv."""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
base = pd.read_csv("dados_base.csv")
HORAS = {"manha": range(8, 14), "tarde": range(14, 20), "noite": [20, 21, 22, 23, 0, 1]}
linhas = []
# habilidade inventada de cada REP em cada tarefa
skill = {}
for r in base.itertuples():
    outra = "SA" if r.tipo == "CCO" else "CCO"
    skill[r.representante, r.tipo] = r.percentual_conciliado
    skill[r.representante, outra] = np.clip(r.percentual_conciliado + rng.normal(0, 12), 10, 75)
evolucao = {r: rng.choice([0, 0, 0.35]) for r in base.representante}

for d, data in enumerate(pd.date_range("2026-11-02", periods=30)):
    for r in base.itertuples():
        for h in HORAS[r.turno]:
            if rng.random() > 0.7:          # REP fora dessas tarefas nesta hora
                continue
            tipo = rng.choice(["CCO", "SA"])
            p = np.clip(skill[r.representante, tipo] + evolucao[r.representante] * d
                        + rng.normal(0, 5), 3, 95) / 100
            total = max(10, int(rng.normal(r.total_tarefas / 6, 5)))
            ok = rng.binomial(total, p)
            near = rng.binomial(ok, 0.4)
            linhas.append([data.date(), r.representante, r.id, tipo, r.turno, f"{h:02d}:00",
                           r.site, total, near, ok - near, total - ok])
cols = "data,representante,id,tipo,turno,hora,site,total_tarefas,near,lost_falso,lost_confirmado"
pd.DataFrame(linhas, columns=cols.split(",")).to_csv("historico_simulado.csv", index=False)
