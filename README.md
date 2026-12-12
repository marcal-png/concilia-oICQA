cat > README.md << 'EOF'
# Conciliação ICQA

Dashboard com Machine Learning para analisar a conciliação dos REPs em **Stock Audit** e **LOST** e sugerir trocas hora a hora.

> **Aviso:** os dados são fictícios e servem apenas para demonstração.

## Funcionalidades

- Ranking dos REPs em cada tarefa
- Classificação em Destaque, Potencial de melhora ou Precisa de treinamento
- Conciliação hora a hora, da equipe e individual
- Sugestão de troca quando a conciliação fica abaixo da meta

## Tecnologias

Python, Streamlit, pandas, NumPy e scikit-learn (Random Forest).

## Como executar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Como funciona

**Conciliação:** `(near + lost_falso) / total_tarefas × 100`

- **Destaque:** nota pelo menos 3 pontos acima da média
- **Potencial de melhora:** até 5 pontos abaixo da média, ou evoluindo mais de 0,2 ponto por dia
- **Precisa de treinamento:** os demais
- **Trocas:** REP do mesmo turno, sem registro na hora, com ganho previsto de 5 pontos ou mais (exige 7 dias de histórico)

## Limitações

A dificuldade de cada SKU ou endereço não é considerada. As sugestões apoiam o líder, mas não substituem sua decisão.

## Autor

Marçal Oliveira
EOF