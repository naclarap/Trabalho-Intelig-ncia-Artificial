# Solucionador de Nonogramas — Fase 1 (Backtracking)

Estrutura modular pensada para, na Fase 2, receber também um Algoritmo
Genético sem precisar refazer a base (`board.py` é compartilhável pelos dois
métodos; basta criar um `genetic_solver.py` que reutilize `NonogramBoard`).

## Arquivos

| Arquivo                   | Responsabilidade                                                            |
|----------------------------|------------------------------------------------------------------------------|
| `board.py`                | TAD `NonogramBoard`: estado da grade + geração dos domínios de linha/coluna |
| `backtracking_solver.py`  | Classe `BacktrackingSolver`: busca com poda (MRV + forward checking)        |
| `main.py`                 | CLI: lê um arquivo `.txt`, resolve e imprime resultado + métricas           |
| `test_generator.py`       | Gera instâncias `.txt` de teste (5×5, 10×10, 20×20, 50×50)                  |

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

- **Linha 1**: duas inteiros `R C` — número de linhas e de colunas da grade.
- **Próximas `R` linhas**: a dica de cada linha, na ordem, como inteiros
  separados por espaço (tamanhos dos blocos de células marcadas, na ordem em
  que aparecem). Uma linha totalmente vazia é representada por `0`.
- **Próximas `C` linhas**: a dica de cada coluna, no mesmo formato.

### Exemplo (5×5)

```
5 5
3
3
1 2
1 1
2
1
1 1
3 1
3 1
1 1
```

Isso significa: a linha 0 tem um único bloco de 3 células marcadas; a linha 2
tem um bloco de 1 e depois um bloco de 2 (com pelo menos uma célula vazia
entre eles); a coluna 0 tem um único bloco de 1 célula; etc.

## Como usar

```bash
# 1. Gerar o conjunto padrão de instâncias de teste (5x5, 10x10, 20x20, 50x50)
python3 test_generator.py

# 2. Resolver uma instância específica
python3 main.py instancias/nonogram_10x10.txt
```

A saída traz a grade resolvida (`#` = marcada, `.` = vazia) e três métricas
para a análise de desempenho exigida na especificação (item 2.f): tempo de
execução, número de nós visitados e número de backtracks.

## Como o Backtracking funciona aqui (resumo)

1. **Domínios pré-computados**: para cada linha/coluna, `generate_line_possibilities`
   gera todas as configurações binárias compatíveis com a dica (backtracking
   sobre a posição inicial de cada bloco).
2. **MRV (Minimum Remaining Values)**: a cada passo, escolhe-se para decidir
   a linha ainda não atribuída com o **menor** número de configurações
   viáveis — falha (ou confirma) mais rápido.
3. **Forward checking nos dois sentidos**:
   - ao atribuir uma linha, filtra-se o domínio de cada coluna (linha → coluna);
   - antes de tentar uma linha, descarta-se dela qualquer configuração que
     já se saiba impossível dado o que as colunas aprenderam (coluna → linha).
4. Se algum domínio fica vazio, a tentativa é cortada imediatamente (poda);
   caso contrário, recursão até todas as linhas serem atribuídas.

## Observação importante sobre as instâncias de estresse (5×5 a 50×50)

As instâncias geradas por `test_generator.py` usam grades **aleatórias**
(densidade configurável) como solução de referência. Isso é proposital para
o teste de estresse, mas é importante ter em mente para a análise crítica do
relatório (item 2.f):

- Nonogramas "de desenho" (imagens reais, como os comerciais) têm dicas com
  bem menos ambiguidade entre si, e por isso tendem a ser resolvidos quase
  instantaneamente mesmo em grades grandes (50×50).
- Grades **puramente aleatórias** com densidade ~0.5, como as geradas aqui,
  estão entre as instâncias mais difíceis combinatorialmente que existem
  para esse problema (Nonograma é NP-completo em geral), pois maximizam a
  ambiguidade entre configurações de linha/coluna. Por isso o Backtracking
  resolve 5×5, 10×10 e 20×20 rapidamente, mas pode não terminar em tempo
  hábil em instâncias 30×30/50×50 igualmente aleatórias.
- Isso **não é um bug**: é exatamente o tipo de limitação (explosão
  combinatória / sensibilidade à estrutura da instância) que a especificação
  pede para discutir na etapa de "Desvantagens e limitações" (2.c) e na
  "Análise Crítica" (2.f) — e é também um ótimo ponto de comparação para a
  Fase 2, com o Algoritmo Genético.
- Se quiser instâncias 30×30/50×50 mais tratáveis para demonstração, gere com
  `density` mais baixa (ex.: 0.1–0.2) via `generate_test_case(...)`, ou crie
  manualmente uma instância "desenho" (poucos blocos grandes e bem definidos).
