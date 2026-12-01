"""Relatório do scanner em papel: os checks ajudam? Dá para ganhar depois dos custos?

Só usa a biblioteca padrão do Python (roda no mesmo container do scanner).
Custo assumido por operação completa (compra + venda): 3% (taxas da DEX + slippage em pool pequeno).
É uma ESTIMATIVA: em pools muito rasos o slippage real pode ser bem maior.

Uso:  python memecoin/relatorio.py
Saída: imprime na tela e grava em user_data/memecoin/RELATORIO.md
"""
import os, re, sqlite3, statistics
from collections import Counter
from pathlib import Path

DB = Path(os.environ.get("MEMECOIN_DB", "user_data/memecoin/scanner.sqlite"))
SAIDA = DB.parent / "RELATORIO.md"
CUSTO = 0.03

con = sqlite3.connect(DB)
tot, aprov = con.execute("SELECT COUNT(*), COALESCE(SUM(aprovado),0) FROM tokens").fetchone()
linhas = ["# Scanner de memecoins em papel: resultado\n",
          f"Tokens observados: {tot} (aprovados: {aprov}). Custo assumido: {CUSTO:.0%} por compra+venda. **Nenhuma compra real.**\n",
          "| Grupo | Horizonte | Tokens | Mediana (após custo) | Média (após custo) | % caiu ≥50% | % subiu ≥100% | % positivos |",
          "|---|---|---|---|---|---|---|---|"]
for h in ["15m", "1h", "6h", "24h"]:
    for nome, flag in (("Aprovados", 1), ("Reprovados (controle)", 0)):
        rs = [p / p0 * (1 - CUSTO) - 1 for p, p0 in con.execute(
            "SELECT p.preco, t.preco0 FROM precos p JOIN tokens t USING(mint) WHERE p.horizonte=? AND t.aprovado=? AND t.preco0>0",
            (h, flag))]
        if not rs:
            linhas.append(f"| {nome} | {h} | 0 | — | — | — | — | — |")
            continue
        n = len(rs)
        linhas.append(f"| {nome} | {h} | {n} | {statistics.median(rs):+.1%} | {statistics.mean(rs):+.1%} | "
                      f"{sum(r <= -0.5 for r in rs)/n:.0%} | {sum(r >= 1 for r in rs)/n:.0%} | {sum(r > 0 for r in rs)/n:.0%} |")
motivos = Counter()
for (m,) in con.execute("SELECT motivos FROM tokens WHERE aprovado=0"):
    for x in (m or "").split("; "):
        if x:
            motivos[re.sub(r"[\d,.%$ ]+$", "", x).replace("US", "").strip()] += 1
linhas.append("\n## Por que os reprovados foram barrados\n")
linhas += [f"- {k}: {v}" for k, v in motivos.most_common(10)]
linhas.append("\n## Como ler\n- **Média** é puxada por poucos foguetes, e a **mediana** mostra o caso típico."
              "\n- Se os aprovados não forem claramente melhores que o controle, os checks não estão ajudando."
              "\n- Amostras pequenas (menos de 100 tokens por horizonte) não permitem conclusão.")
texto = "\n".join(linhas) + "\n"
print(texto)
SAIDA.write_text(texto)
