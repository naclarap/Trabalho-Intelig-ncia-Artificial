"""
backtracking_solver.py

Implementacao do solucionador de Nonogramas via Backtracking, operando no
nivel de linha (cada passo do backtracking decide a configuracao completa
de uma linha, e nao celula a celula).
"""

import time
from typing import FrozenSet, List, Optional, Set, Tuple

from board import NonogramBoard


class BacktrackingSolver:
    """Resolve um NonogramBoard usando busca em backtracking com poda.

    Estrategia geral:
        1. Para cada linha e cada coluna, pre-computam-se todas as
           configuracoes binarias compativeis com a respectiva dica
           (o "dominio" daquela linha/coluna) -- ver
           NonogramBoard.generate_line_possibilities.
        2. A cada passo do backtracking, escolhe-se dinamicamente a
           proxima linha a decidir usando a heuristica MRV (Minimum
           Remaining Values): entre as linhas ainda nao atribuidas,
           escolhe-se aquela com o MENOR numero de configuracoes ainda
           viaveis (apos descontar o que as colunas ja "sabem"). Isso
           tende a falhar (ou confirmar) ramos muito mais rapido do que
           seguir sempre a ordem natural 0, 1, 2, ...
        3. Poda por checagem antecipada (forward checking) em dois
           sentidos:
           a) Linha -> colunas: ao atribuir uma configuracao a uma
              linha, filtra-se o dominio de cada coluna mantendo apenas
              as configuracoes de coluna compativeis com o valor
              atribuido naquela posicao. Se alguma coluna ficar sem
              nenhuma configuracao possivel, a tentativa e descartada
              imediatamente.
           b) Colunas -> linha: antes de tentar uma linha ainda nao
              atribuida, descarta-se de seu dominio qualquer
              configuracao que exija, em alguma coluna, um valor que
              essa coluna nao consiga mais produzir (dado o que as
              colunas ja aprenderam com as linhas anteriores). Se isso
              esvaziar o dominio da linha, a inconsistencia e detectada
              sem nem precisar descer mais um nivel na arvore de busca.
        4. Se uma configuracao de linha nao levar a uma solucao
           completa, ela e desfeita (backtrack) e a proxima
           configuracao candidata e tentada.

    Essa combinacao de poda bidirecional com MRV e o que torna o metodo
    tratavel mesmo para tabuleiros maiores (20x20, 30x30, ...), pois evita
    explorar ramos da arvore de busca que ja sao localmente inconsistentes
    -- diferentemente de um backtracking ingenuo celula-a-celula ou de um
    backtracking de linha que ignore o que as colunas ja restringem.
    """

    def __init__(self, board: NonogramBoard) -> None:
        self.board = board
        self.row_possibilities: List[List[Tuple[int, ...]]] = [
            NonogramBoard.generate_line_possibilities(clue, board.num_cols)
            for clue in board.row_clues
        ]
        self.col_possibilities: List[List[Tuple[int, ...]]] = [
            NonogramBoard.generate_line_possibilities(clue, board.num_rows)
            for clue in board.col_clues
        ]

        # Metricas para analise de desempenho
        self.nodes_visited: int = 0
        self.backtrack_count: int = 0
        self.elapsed_time: float = 0.0

    def solve(self) -> Optional[List[List[int]]]:
        """Executa o backtracking. Retorna a grade resolvida ou None caso
        a instancia seja insatisfativel."""
        start_time = time.perf_counter()
        unassigned_rows = set(range(self.board.num_rows))
        found = self._backtrack(unassigned_rows, self.col_possibilities)
        self.elapsed_time = time.perf_counter() - start_time
        return self.board.grid if found else None

    def _backtrack(
        self,
        unassigned_rows: Set[int],
        col_domains: List[List[Tuple[int, ...]]],
    ) -> bool:
        """Decide, recursivamente, a configuracao de cada linha ainda nao
        atribuida.

        Args:
            unassigned_rows: conjunto de indices de linha ainda sem
                configuracao definida.
            col_domains: dominios atuais (ja filtrados) de cada coluna,
                consistentes com todas as linhas ja decididas.

        Returns:
            True se uma solucao completa foi encontrada a partir deste
            estado; False caso contrario.
        """
        if not unassigned_rows:
            return True  # todas as linhas foram atribuidas com sucesso

        row_index, candidates = self._select_most_constrained_row(unassigned_rows, col_domains)
        if not candidates:
            return False  # poda: nenhuma configuracao viavel para esta linha

        remaining_rows = unassigned_rows - {row_index}

        for candidate in candidates:
            self.nodes_visited += 1
            filtered_domains = self._filter_column_domains(col_domains, row_index, candidate)

            if filtered_domains is not None:
                self.board.set_row(row_index, candidate)
                if self._backtrack(remaining_rows, filtered_domains):
                    return True
                self.board.clear_row(row_index)
                self.backtrack_count += 1

        return False

    def _select_most_constrained_row(
        self,
        unassigned_rows: Set[int],
        col_domains: List[List[Tuple[int, ...]]],
    ) -> Tuple[int, List[Tuple[int, ...]]]:
        """Aplica a heuristica MRV: entre as linhas nao atribuidas,
        seleciona aquela com o menor numero de configuracoes ainda
        compativeis com os dominios atuais das colunas.

        Retorna o indice da linha escolhida e a lista (ja filtrada) de
        suas configuracoes ainda viaveis. Uma lista vazia indica que a
        instancia/ramo atual e inconsistente.
        """
        best_row_index = -1
        best_candidates: Optional[List[Tuple[int, ...]]] = None

        for row_index in unassigned_rows:
            candidates = self._filter_row_candidates(row_index, col_domains)
            if not candidates:
                return row_index, []  # falha antecipada: linha sem opcao viavel

            if best_candidates is None or len(candidates) < len(best_candidates):
                best_row_index, best_candidates = row_index, candidates
                if len(candidates) == 1:
                    break  # nao ha escolha mais restrita que dominio unitario

        return best_row_index, best_candidates

    def _filter_row_candidates(
        self,
        row_index: int,
        col_domains: List[List[Tuple[int, ...]]],
    ) -> List[Tuple[int, ...]]:
        """Filtra as configuracoes pre-computadas da linha `row_index`,
        mantendo apenas aquelas em que, para cada coluna, o valor exigido
        ainda e alcancavel pelo dominio atual daquela coluna.

        Isso implementa a checagem "colunas -> linha": evita testar uma
        configuracao de linha que, embora valida isoladamente, ja se
        sabe ser impossivel dado o que as colunas restringem.
        """
        achievable_values_per_col: List[FrozenSet[int]] = [
            frozenset(possibility[row_index] for possibility in col_domains[col_index])
            for col_index in range(self.board.num_cols)
        ]
        return [
            candidate
            for candidate in self.row_possibilities[row_index]
            if all(value in achievable_values_per_col[col] for col, value in enumerate(candidate))
        ]

    @staticmethod
    def _filter_column_domains(
        col_domains: List[List[Tuple[int, ...]]],
        row_index: int,
        candidate_row: Tuple[int, ...],
    ) -> Optional[List[List[Tuple[int, ...]]]]:
        """Filtra o dominio de cada coluna mantendo apenas as
        configuracoes compativeis com `candidate_row` na posicao
        `row_index` (este e o "criterio de poda" da etapa 2.b/2.c da
        especificacao: validar a linha atual antes de seguir adiante).

        Returns:
            Os novos dominios filtrados, ou None se alguma coluna ficar
            sem nenhuma configuracao possivel (inconsistencia detectada).
        """
        new_domains: List[List[Tuple[int, ...]]] = []
        for col_index, value in enumerate(candidate_row):
            remaining = [
                possibility
                for possibility in col_domains[col_index]
                if possibility[row_index] == value
            ]
            if not remaining:
                return None
            new_domains.append(remaining)
        return new_domains
