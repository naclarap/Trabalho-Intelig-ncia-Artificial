"""
board.py

Modulo responsavel pela representacao do tabuleiro (grade) de um Nonograma,
bem como pela geracao dos dominios (configuracoes de linha/coluna possiveis)
usados pelo solver. Implementa o Tipo Abstrato de Dados (TAD) NonogramBoard.
"""

from typing import List, Optional, Tuple


class NonogramBoard:
    """Representa o tabuleiro de um Nonograma e suas restricoes (dicas).

    O Nonograma e modelado como um Problema de Satisfacao de Restricoes (CSP):
        - Variaveis: cada celula (linha, coluna) da grade.
        - Dominio: {0, 1}, em que 1 = celula marcada e 0 = celula vazia.
        - Restricoes: as dicas (clues) de cada linha e de cada coluna, que
          definem o tamanho e a ordem dos blocos de celulas marcadas
          consecutivas.

    Em vez de tratar cada celula isoladamente, este TAD trabalha no nivel de
    "linha"/"coluna" (tecnica classica para Nonogramas): gera-se diretamente
    o conjunto de configuracoes binarias compativeis com uma dica, o que
    reduz drasticamente o espaco de busca em relacao a um backtracking
    celula-a-celula ingenuo (essencial para instancias maiores, como 50x50).
    """

    MARKED = 1
    EMPTY = 0
    UNKNOWN = None

    def __init__(self, row_clues: List[List[int]], col_clues: List[List[int]]) -> None:
        """Inicializa o tabuleiro a partir das dicas de linhas e colunas.

        Args:
            row_clues: dica de cada linha (lista de tamanhos de blocos).
            col_clues: dica de cada coluna (lista de tamanhos de blocos).
        """
        self.row_clues: List[List[int]] = row_clues
        self.col_clues: List[List[int]] = col_clues
        self.num_rows: int = len(row_clues)
        self.num_cols: int = len(col_clues)
        self.grid: List[List[Optional[int]]] = [
            [self.UNKNOWN for _ in range(self.num_cols)] for _ in range(self.num_rows)
        ]

    # Manipulacao do estado do tabuleiro
    def set_row(self, row_index: int, line: Tuple[int, ...]) -> None:
        """Atribui uma configuracao completa (0s e 1s) a uma linha."""
        self.grid[row_index] = list(line)

    def clear_row(self, row_index: int) -> None:
        """Desfaz a atribuicao de uma linha (volta para UNKNOWN)."""
        self.grid[row_index] = [self.UNKNOWN for _ in range(self.num_cols)]

    def get_cell(self, row_index: int, col_index: int) -> Optional[int]:
        """Retorna o valor atual de uma celula (ou None se ainda indefinida)."""
        return self.grid[row_index][col_index]

    def is_fully_assigned(self) -> bool:
        """Verifica se todas as celulas ja receberam um valor."""
        return all(value is not None for row in self.grid for value in row)

    # Geracao de dominios (possibilidades de linha/coluna)
    @staticmethod
    def generate_line_possibilities(clue: List[int], length: int) -> List[Tuple[int, ...]]:
        """Gera todas as configuracoes binarias de tamanho `length` que
        satisfazem a dica `clue`.

        A dica e uma lista com os tamanhos dos blocos de celulas marcadas
        que devem aparecer, nessa ordem, separados por pelo menos uma
        celula vazia. Exemplo: clue = [2, 1] em uma linha de tamanho 5
        admite, entre outras, as configuracoes 11010, 11001, 10110, 01101,
        01011 (apenas as que respeitam ordem e separacao minima).

        O algoritmo faz backtracking sobre a posicao inicial de cada bloco:
        para cada bloco, calcula-se o intervalo de posicoes de inicio
        validas considerando o espaco minimo exigido pelos blocos
        restantes (tamanho + separador obrigatorio). Isso evita gerar e
        depois descartar configuracoes invalidas (poda antecipada).

        Args:
            clue: lista de tamanhos de blocos (vazia ou [0] para linha
                totalmente vazia).
            length: tamanho (numero de celulas) da linha/coluna.

        Returns:
            Lista de tuplas de 0s e 1s, cada uma representando uma
            configuracao valida.
        """
        if not clue or clue == [0]:
            return [tuple([0] * length)]

        num_blocks = len(clue)
        possibilities: List[Tuple[int, ...]] = []

        def backtrack(block_index: int, start_pos: int, current_line: List[int]) -> None:
            if block_index == num_blocks:
                remainder = [0] * (length - len(current_line))
                possibilities.append(tuple(current_line + remainder))
                return

            block_size = clue[block_index]
            # espaco minimo exigido pelos blocos seguintes (tamanho + 1 separador cada)
            remaining_min = sum(clue[block_index + 1:]) + (num_blocks - block_index - 1)
            max_start = length - remaining_min - block_size

            for pos in range(start_pos, max_start + 1):
                zeros_needed = pos - len(current_line)
                new_line = current_line + [0] * zeros_needed + [1] * block_size
                next_start = pos + block_size + 1  # +1 = separador obrigatorio
                backtrack(block_index + 1, next_start, new_line)

        backtrack(0, 0, [])
        return possibilities

    # Utilidades de visualizacao
    def to_string(self, marked_char: str = "x", empty_char: str = ".") -> str:
        """Retorna uma representacao textual simples do tabuleiro (sem dicas)."""
        lines = []
        for row in self.grid:
            symbols = [
                marked_char if value == self.MARKED else (empty_char if value == self.EMPTY else "?")
                for value in row
            ]
            lines.append("".join(symbols))
        return "\n".join(lines)
    # impressão/ saída
    def render_with_clues(self, marked_char: str = "x", empty_char: str = ".") -> str:

        row_labels = self._make_labels(self.num_rows)
        col_labels = self._make_labels(self.num_cols)

        row_clue_strings = [self._format_clue(clue) for clue in self.row_clues]
        row_clue_width = max((len(text) for text in row_clue_strings), default=1)
        row_label_width = max((len(label) for label in row_labels), default=1)

        # largura de cada coluna da grade: precisa caber o maior numero de
        # dica daquela coluna, o rotulo da coluna e os caracteres da grade.
        col_widths = []
        for col_index, clue in enumerate(self.col_clues):
            widths = [len(str(n)) for n in clue]
            widths.append(len(col_labels[col_index]))
            widths.append(len(marked_char))
            widths.append(len(empty_char))
            col_widths.append(max(widths, default=1))

        left_margin = " " * (row_clue_width + 1 + row_label_width + 1)

        # cabecalho: dicas das colunas
        max_blocks = max((len(clue) for clue in self.col_clues), default=0)
        header_lines = []
        for level in range(max_blocks):
            cells = []
            for col_index, clue in enumerate(self.col_clues):
                padding_top = max_blocks - len(clue)
                if level < padding_top:
                    symbol = ""
                else:
                    symbol = str(clue[level - padding_top])
                cells.append(symbol.rjust(col_widths[col_index]))
            header_lines.append(left_margin + " ".join(cells))

        # linha de rotulos das colunas (A B C...)
        label_cells = [
            col_labels[col_index].rjust(col_widths[col_index])
            for col_index in range(self.num_cols)
        ]
        header_lines.append(left_margin + " ".join(label_cells))

        # linhas da grade, com dica + rotulo a esquerda
        body_lines = []
        for row_index in range(self.num_rows):
            clue_text = row_clue_strings[row_index].rjust(row_clue_width)
            label_text = row_labels[row_index].ljust(row_label_width)
            cells = []
            for col_index in range(self.num_cols):
                value = self.grid[row_index][col_index]
                symbol = marked_char if value == self.MARKED else (empty_char if value == self.EMPTY else "?")
                cells.append(symbol.rjust(col_widths[col_index]))
            body_lines.append(f"{clue_text} {label_text} " + " ".join(cells))

        return "\n".join(header_lines + body_lines)

    @staticmethod
    def _format_clue(clue: List[int]) -> str:
        """Formata uma dica para exibicao (lista vazia -> '0')."""
        return " ".join(map(str, clue)) if clue else "0"

    @staticmethod
    def _make_labels(count: int) -> List[str]:
        """Rotulos para linhas/colunas: letras A, B, C, ... Z, AA, AB, para qualquer quantidade, garantindo rotulos para tabuleiros maiores que 26 linhas/colunas."""
        labels = []
        for index in range(count):
            label = ""
            n = index
            while True:
                label = chr(ord("A") + n % 26) + label
                n = n // 26 - 1
                if n < 0:
                    break
            labels.append(label)
        return labels

    def __repr__(self) -> str:
        return f"NonogramBoard({self.num_rows}x{self.num_cols})"