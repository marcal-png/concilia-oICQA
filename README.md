Conciliação ICQA

Dashboard com Machine Learning para analisar a conciliação dos REPs nas tarefas de Stock Audit e LOST e sugerir trocas hora a hora.

Aviso: o histórico incluído é fictício. Os resultados servem apenas para demonstração.

Funcionalidades
Ranking dos REPs em cada tarefa
Classificação em Destaque, Potencial de melhora ou Precisa de treinamento
Conciliação hora a hora, da equipe e individual
Sugestão de troca de REP quando a conciliação fica abaixo da meta
Tecnologias

Python, Streamlit, pandas, NumPy e scikit-learn (Random Forest).

Como executar

No Linux ou Mac:

bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py

No Windows, use python -m venv .venv e ative com .venv\Scripts\activate.

Depois, acesse http://localhost:8501.

Estrutura
Arquivo	Descrição
app.py	Dashboard, regras e modelo
gerar_dados.py	Gera o histórico fictício (30 dias)
dados_base.csv	Amostra simulada usada como base
historico_simulado.csv	Histórico lido pelo dashboard
requirements.txt	Dependências

Para gerar o histórico novamente: python gerar_dados.py.

Formato dos dados

O CSV enviado pelo menu lateral deve ter uma linha por REP, tarefa, dia e hora, com as colunas:

data, representante, tipo, turno, hora, total_tarefas, near, lost_falso

data: AAAA-MM-DD
tipo: SA (Stock Audit) ou CCO (LOST)
turno: manha, tarde ou noite
hora: HH:00
Como funciona

Conciliação: (near + lost_falso) / total_tarefas × 100

Nota do REP: conciliação por tarefa, puxada para a média da equipe quando há poucos dados.

Classificação:

Destaque: nota pelo menos 3 pontos acima da média
Potencial de melhora: até 5 pontos abaixo da média, ou evoluindo mais de 0,2 ponto por dia
Precisa de treinamento: os demais

Trocas: para quem está abaixo da meta, o modelo procura um REP do mesmo turno, sem registro naquela hora, com ganho previsto de pelo menos 5 pontos. São necessários 7 dias anteriores de histórico.

Limitações
A dificuldade de cada SKU ou endereço não é considerada.
"Sem registro na hora" não garante que o REP esteja disponível.
As sugestões apoiam a decisão do líder e não a substituem.
Próximos passos
Validar o modelo com dados reais
Incluir área e tipo de divergência na análise
Autor

Marçal Oliveira# concilia-oICQA
