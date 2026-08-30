# Solucionador de Nonogramas

Projeto completo de resolução de Nonogramas (Picross) usando três estratégias
de Inteligência Artificial: **Backtracking** com poda heurística, **Algoritmo
Genético** e um método **Híbrido** (AG para aproximação rápida + Backtracking
para refinamento).

## Arquivos

| Arquivo          | Responsabilidade                                                                 |
|-------------------|----------------------------------------------------------------------------------|
| `tabuleiro.py`    | Impressão colorida do tabuleiro no terminal, leitura de comandos e utilitários   |
| `metodos.py`      | Os três solvers: `resolver_backtracking`, `resolver_genetico`, `resolver_hibrido` |
| `metricas.py`     | Classe `Metrics`: monta o dicionário de métricas de desempenho de cada execução |
| `main.py`         | CLI: lê um arquivo `.txt`, exibe o menu e roda o método escolhido               |
| `generator.py`    | Gera instâncias `.txt` de teste (5×5 até 100×100)                                |
| `instancias/`     | Conjunto de instâncias geradas para testes de estresse                          |

## Formato do arquivo `.txt` de instância

```
R C
<dica da linha 1>
<dica da linha 2>
...
<dica da linha R>
<dica da coluna 1>
<dica da coluna 2>
...
<dica da coluna C>
```

- **Linha 1**: dois inteiros `R C` — número de linhas e de colunas da grade.
- **Próximas `R` linhas**: a dica de cada linha, como inteiros separados por
  espaço (tamanhos dos blocos de células marcadas, na ordem em que aparecem).
  Uma linha totalmente vazia é representada por `0`.
- **Próximas `C` linhas**: a dica de cada coluna, no mesmo formato.

## Como usar

```bash
# 1. (Opcional) Gerar o conjunto de instâncias de teste (5x5 até 100x100)
python3 generator.py

# 2. Rodar o solucionador com uma instância específica
python3 main.py instancias/nonogram_10x10.txt

# ou, sem argumento, o programa pergunta o caminho do arquivo:
python3 main.py
```

O programa exibe um menu para escolher o algoritmo:

1. **Backtracking** — busca exata recursiva com MRV (Minimum Remaining
   Values) e forward checking nos dois sentidos (linha ↔ coluna).
2. **Algoritmo Genético** — busca estocástica populacional, útil quando o
   backtracking se torna inviável em instâncias muito grandes.
3. **Método Híbrido** — roda o Algoritmo Genético para obter uma aproximação
   rápida e usa Backtracking para refinar/completar a solução.

Ao final, é exibido um relatório de métricas (tempo de execução, acurácia,
linhas/colunas satisfeitas e métricas específicas de cada algoritmo, como
nós explorados e backtracks no BT, ou melhor fitness e geração no AG).

## Observação sobre as instâncias de estresse

As instâncias geradas por `generator.py` usam grades **aleatórias**
(densidade ~0.5) como solução de referência. Grades puramente aleatórias
estão entre as instâncias mais difíceis combinatorialmente para esse
problema (Nonograma é NP-completo em geral), pois maximizam a ambiguidade
entre configurações de linha/coluna. Por isso o Backtracking resolve
instâncias pequenas e médias rapidamente, mas pode se tornar lento em
grades grandes (50×50 em diante) — cenário em que o Algoritmo Genético e o
método Híbrido se tornam alternativas viáveis.
