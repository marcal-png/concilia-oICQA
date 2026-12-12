import numpy as np, pandas as pd, streamlit as st
from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

NOMES = {"SA": "Stock Audit", "CCO": "Lost"}   # CONFIRA: assumi que CCO = Lost
X = ["representante", "tarefa", "turno", "hora"]

def preparar(arquivo):
    df = pd.read_csv(arquivo)
    df["tarefa"] = df.tipo.map(NOMES)
    df["ok"] = df.near + df.lost_falso
    df["conc"] = 100 * df.ok / df.total_tarefas
    return df

def pct(g):  # conciliação ponderada pelo volume
    return 100 * g.ok.sum() / g.total_tarefas.sum()

def ranking(df):
    linhas = []
    for tarefa, t in df.groupby("tarefa"):
        media = pct(t)
        for rep, g in t.groupby("representante"):
            # poucos dados puxam a nota para a média da equipe
            nota = 100 * (g.ok.sum() + 50 * media / 100) / (g.total_tarefas.sum() + 50)
            dia = g.groupby("data")[["ok", "total_tarefas"]].sum()
            trend = np.polyfit(pd.to_datetime(dia.index).map(pd.Timestamp.toordinal),
                               100 * dia.ok / dia.total_tarefas, 1)[0] if len(dia) >= 5 else 0
            if nota >= media + 3: status = "Destaque"
            elif nota >= media - 5 or trend > 0.2: status = "Potencial de melhora"
            else: status = "Precisa de treinamento"
            linhas.append([tarefa, rep, round(nota, 1), round(media, 1), round(trend, 2),
                           int(g.total_tarefas.sum()), status])
    cols = ["tarefa", "representante", "nota", "media_equipe", "evolucao_pp_dia", "volume", "status"]
    return pd.DataFrame(linhas, columns=cols).sort_values(["tarefa", "nota"], ascending=[True, False])

def treinar(df):
    d = df.assign(hora=df.hora.str[:2].astype(int))
    modelo = make_pipeline(
        make_column_transformer((OneHotEncoder(handle_unknown="ignore"), X[:3]), remainder="passthrough"),
        RandomForestRegressor(n_estimators=200, min_samples_leaf=8, random_state=0))
    return modelo.fit(d[X], d.conc, randomforestregressor__sample_weight=d.total_tarefas)

def trocas(df, data, hora, meta):
    passado = df[df.data < data]                       # sem espiar o futuro
    if passado.data.nunique() < 7:
        return None
    modelo = treinar(passado)
    agora = df[(df.data == data) & (df.hora == hora)]
    turno_reps = df[df.turno == agora.turno.iloc[0]].representante.unique()
    livres = set(turno_reps) - set(agora.representante)
    saida = []
    for r in agora[agora.conc < meta].sort_values("conc").itertuples():
        if not livres: break
        c = pd.DataFrame({"representante": sorted(livres), "tarefa": r.tarefa,
                          "turno": r.turno, "hora": int(hora[:2])})
        c["prev"] = modelo.predict(c[X])
        atual = modelo.predict(pd.DataFrame([[r.representante, r.tarefa, r.turno, int(hora[:2])]], columns=X))[0]
        melhor = c.loc[c.prev.idxmax()]
        if melhor.prev - atual >= 5:
            saida.append([r.tarefa, r.representante, round(r.conc, 1), melhor.representante,
                          round(melhor.prev, 1), round(melhor.prev - atual, 1)])
            livres.remove(melhor.representante)
    return pd.DataFrame(saida, columns=["tarefa", "tirar", "conciliação atual", "colocar",
                                        "previsão", "ganho previsto (pp)"])

st.set_page_config(page_title="Conciliação ICQA", layout="wide")
st.title("Conciliação ICQA")
up = st.sidebar.file_uploader("Histórico (CSV)", type="csv")
df = preparar(up or "historico_simulado.csv")
if not up:
    st.warning("Usando histórico simulado. Os resultados são só demonstração.")
meta = st.sidebar.slider("Meta de conciliação (%)", 10, 90, int(pct(df)))

aba1, aba2 = st.tabs(["Desempenho dos REPs", "Hora a hora"])
with aba1:
    rk = ranking(df)
    for col, (tarefa, t) in zip(st.columns(2), rk.groupby("tarefa")):
        col.subheader(tarefa)
        col.metric("Melhor REP", t.iloc[0].representante, f"{t.iloc[0].nota}%", delta_color="off")
        col.bar_chart(t.set_index("representante").nota, horizontal=True)
        col.dataframe(t.drop(columns="tarefa"), hide_index=True)
with aba2:
    data = st.selectbox("Dia", sorted(df.data.unique(), reverse=True))
    dia = df[df.data == data]
    horas = list(dia.sort_values(["turno", "hora"]).hora.unique())
    soma = dia.groupby(["hora", "tarefa"])[["ok", "total_tarefas"]].sum()
    st.subheader("Equipe (%)")
    st.line_chart((100 * soma.ok / soma.total_tarefas).unstack())
    st.subheader("Individual (%)")
    tarefa = st.radio("Tarefa", list(NOMES.values()), horizontal=True)
    tab = dia[dia.tarefa == tarefa].pivot_table(index="representante", columns="hora", values="conc")
    st.dataframe(tab.style.format("{:.0f}", na_rep="").map(
        lambda v: "" if pd.isna(v) else f"background-color: {'#c8e6c9' if v >= meta else '#ffcdd2'}; color: black"))
    st.subheader("Trocas sugeridas")
    hora = st.selectbox("Hora", horas, index=len(horas) - 1)
    sug = trocas(df, data, hora, meta)
    if sug is None: st.info("São necessários pelo menos 7 dias anteriores para sugerir trocas.")
    elif sug.empty: st.success("Nenhuma troca com ganho de 5 pontos ou mais.")
    else: st.dataframe(sug, hide_index=True)
