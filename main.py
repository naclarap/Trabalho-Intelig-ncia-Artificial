"""
main.py

Ponto de entrada para resolver uma instancia de Nonograma via Backtracking.

Uso:
    python main.py caminho/para/instancia.txt
"""

import sys
from pathlib import Path
from typing import List, Tuple

from board import NonogramBoard
from backtracking_solver import BacktrackingSolver


def parse_instance_file(file_path: str) -> Tuple[List[List[int]], List[List[int]]]:
    """Le um arquivo .txt no formato padrao do projeto e retorna as dicas.

    Formato esperado (ver README.md para detalhes):
        linha 1:            R C
        proximas R linhas:  dica de cada linha   (ex.: "2 1" ou "0")
        proximas C linhas:  dica de cada coluna  (ex.: "3" ou "0")

    Args:
        file_path: caminho do arquivo .txt de entrada.

    Returns:
        Tupla (row_clues, col_clues).
    """
    with open(file_path, "r", encoding="utf-8") as file:
        raw_lines = [line.strip() for line in file if line.strip() != ""]

    num_rows, num_cols = map(int, raw_lines[0].split())

    def parse_clue(text: str) -> List[int]:
        values = list(map(int, text.split()))
        return [] if values == [0] else values

    row_clues = [parse_clue(raw_lines[1 + i]) for i in range(num_rows)]
    col_clues = [parse_clue(raw_lines[1 + num_rows + i]) for i in range(num_cols)]
    return row_clues, col_clues


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python main.py <caminho_para_instancia.txt>")
        sys.exit(1)

    instance_path = sys.argv[1]
    if not Path(instance_path).is_file():
        print(f"Arquivo nao encontrado: {instance_path}")
        sys.exit(1)

    row_clues, col_clues = parse_instance_file(instance_path)
    board = NonogramBoard(row_clues, col_clues)

    print(f"Instancia: {instance_path}")
    print(f"Dimensoes: {board.num_rows}x{board.num_cols}")

    solver = BacktrackingSolver(board)
    solution = solver.solve()

    print("-" * 40)
    if solution is None:
        print("Nenhuma solucao encontrada (instancia insatisfativel).")
    else:
        print("Solucao encontrada:\n")
        print(board.render_with_clues())

    print("-" * 40)
    print(f"Tempo de execucao : {solver.elapsed_time:.6f} s")
    print(f"Nos visitados      : {solver.nodes_visited}")
    print(f"Backtracks         : {solver.backtrack_count}")


if __name__ == "__main__":
    main()