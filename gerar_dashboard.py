#!/usr/bin/env python3
"""
Gerador automático de Dashboard Financeiro HTML a partir de uma planilha.

Uso:
    python3 gerar_dashboard.py minha_planilha.xlsx
    python3 gerar_dashboard.py minha_planilha.ods

Dependência:
    pip install pandas openpyxl odfpy
"""

import sys
import json
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    print("Erro: instale as dependências com:")
    print("pip install pandas openpyxl odfpy")
    sys.exit(1)


def dinheiro(valor):
    valor = float(valor or 0)
    sinal = "-" if valor < 0 else ""
    valor = abs(valor)
    return f"{sinal}R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def normalizar(texto):
    return (
        str(texto).strip().lower()
        .replace("á", "a").replace("à", "a").replace("ã", "a")
        .replace("â", "a").replace("é", "e").replace("ê", "e")
        .replace("í", "i").replace("ó", "o").replace("ô", "o")
        .replace("õ", "o").replace("ú", "u").replace("ç", "c")
    )


def encontrar_coluna(df, nomes):
    mapa = {normalizar(c): c for c in df.columns}

    for nome in nomes:
        n = normalizar(nome)
        if n in mapa:
            return mapa[n]

    for c in df.columns:
        nc = normalizar(c)
        for nome in nomes:
            if normalizar(nome) in nc or nc in normalizar(nome):
                return c

    return None


def ler_planilha(caminho):
    ext = caminho.suffix.lower()

    if ext == ".xlsx":
        arquivo = pd.ExcelFile(caminho, engine="openpyxl")
    elif ext == ".ods":
        arquivo = pd.ExcelFile(caminho, engine="odf")
    elif ext == ".xls":
        arquivo = pd.ExcelFile(caminho)
    else:
        raise ValueError("Formato não suportado. Use .xlsx, .xls ou .ods.")

    dados = []

    for aba in arquivo.sheet_names:
        try:
            df = pd.read_excel(arquivo, sheet_name=aba)
            if not df.empty:
                dados.append((aba, df))
        except Exception:
            pass

    return dados


def extrair_financas(dados):
    receitas = []
    despesas = []
    ativos = []

    # Tentativa de identificar tabelas estruturadas.
    for nome_aba, df in dados:
        cols = {normalizar(c): c for c in df.columns}

        col_valor = encontrar_coluna(
            df, ["valor", "valor total", "valor (r$)", "preço", "preco", "saldo"]
        )
        col_categoria = encontrar_coluna(
            df, ["categoria", "tipo", "grupo", "classificação", "classificacao"]
        )
        col_descricao = encontrar_coluna(
            df, ["descrição", "descricao", "nome", "item", "lançamento", "lancamento"]
        )
        col_tipo = encontrar_coluna(df, ["tipo", "natureza", "movimentação", "movimentacao"])

        if col_valor is None:
            continue

        for _, linha in df.iterrows():
            valor = pd.to_numeric(linha[col_valor], errors="coerce")
            if pd.isna(valor):
                continue

            descricao = (
                str(linha[col_descricao])
                if col_descricao and not pd.isna(linha[col_descricao])
                else ""
            )
            categoria = (
                str(linha[col_categoria])
                if col_categoria and not pd.isna(linha[col_categoria])
                else nome_aba
            )

            tipo = ""
            if col_tipo and not pd.isna(linha[col_tipo]):
                tipo = normalizar(linha[col_tipo])

            registro = {
                "categoria": categoria,
                "descricao": descricao,
                "valor": abs(float(valor)),
            }

            if any(x in tipo for x in ["receita", "entrada", "renda", "ganho"]):
                receitas.append(registro)
            elif any(x in tipo for x in ["despesa", "saida", "saída", "gasto", "pagamento"]):
                despesas.append(registro)
            elif float(valor) < 0:
                despesas.append(registro)
            elif any(x in normalizar(categoria) for x in ["receita", "renda", "entrada"]):
                receitas.append(registro)
            elif any(x in normalizar(categoria) for x in ["despesa", "gasto", "saida", "pagamento"]):
                despesas.append(registro)

    # Caso a planilha não tenha uma estrutura reconhecível, fazemos uma leitura
    # genérica das abas, preservando os dados encontrados.
    if not receitas and not despesas:
        for nome_aba, df in dados:
            for _, linha in df.iterrows():
                valores = []
                for coluna, valor in linha.items():
                    numero = pd.to_numeric(valor, errors="coerce")
                    if not pd.isna(numero):
                        valores.append((coluna, float(numero)))

                for coluna, numero in valores:
                    c = normalizar(coluna)
                    if any(x in c for x in ["receita", "renda", "entrada"]):
                        receitas.append({
                            "categoria": nome_aba,
                            "descricao": coluna,
                            "valor": abs(numero)
                        })
                    elif any(x in c for x in ["despesa", "gasto", "saida", "pagamento"]):
                        despesas.append({
                            "categoria": nome_aba,
                            "descricao": coluna,
                            "valor": abs(numero)
                        })

    return receitas, despesas, ativos


def criar_html(caminho_planilha, receitas, despesas):
    total_receitas = sum(x["valor"] for x in receitas)
    total_despesas = sum(x["valor"] for x in despesas)
    saldo = total_receitas - total_despesas

    categorias = {}
    for item in despesas:
        categoria = item["categoria"]
        categorias[categoria] = categorias.get(categoria, 0) + item["valor"]

    categorias = sorted(categorias.items(), key=lambda x: x[1], reverse=True)

    linhas_despesas = "".join(
        f"""
        <tr>
            <td>{item['categoria']}</td>
            <td>{item['descricao']}</td>
            <td>{dinheiro(item['valor'])}</td>
        </tr>
        """
        for item in despesas
    )

    linhas_receitas = "".join(
        f"""
        <tr>
            <td>{item['categoria']}</td>
            <td>{item['descricao']}</td>
            <td>{dinheiro(item['valor'])}</td>
        </tr>
        """
        for item in receitas
    )

    barras = ""
    for categoria, valor in categorias[:10]:
        percentual = (valor / total_receitas * 100) if total_receitas else 0
        largura = min(percentual, 100)
        barras += f"""
        <div class="category">
            <div class="category-head">
                <strong>{categoria}</strong>
                <span>{dinheiro(valor)} · {percentual:.1f}%</span>
            </div>
            <div class="bar">
                <div class="fill" style="width:{largura:.1f}%"></div>
            </div>
        </div>
        """

    status = "positivo" if saldo >= 0 else "negativo"
    diagnostico = (
        "O orçamento apresenta saldo positivo."
        if saldo >= 0
        else f"As despesas superam as receitas em {dinheiro(abs(saldo))}."
    )

    payload = {
        "arquivo": caminho_planilha.name,
        "receitas": receitas,
        "despesas": despesas,
        "totais": {
            "receitas": total_receitas,
            "despesas": total_despesas,
            "saldo": saldo
        },
        "categorias": categorias
    }

    dados_json = json.dumps(payload, ensure_ascii=False, indent=2)

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dashboard Financeiro</title>

<style>
:root {{
    --bg:#0b1020;
    --panel:#121a2d;
    --panel2:#18233a;
    --text:#edf2f7;
    --muted:#9aa8bd;
    --green:#42d392;
    --red:#ff5c70;
    --blue:#6ea8fe;
    --border:#273550;
}}

* {{ box-sizing:border-box; }}

body {{
    margin:0;
    background:linear-gradient(135deg,#080d19,#10192b);
    color:var(--text);
    font-family:Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
}}

.container {{
    width:min(1200px,calc(100% - 32px));
    margin:auto;
    padding:30px 0;
}}

header {{
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:20px;
    margin-bottom:24px;
}}

h1 {{
    margin:0;
    font-size:clamp(26px,4vw,40px);
}}

h2 {{ margin-top:0; }}

.muted {{ color:var(--muted); }}

.tag {{
    border:1px solid var(--border);
    background:var(--panel);
    padding:9px 14px;
    border-radius:999px;
    color:var(--blue);
    font-weight:700;
}}

.grid {{
    display:grid;
    gap:16px;
}}

.kpis {{
    grid-template-columns:repeat(4,1fr);
}}

.two {{
    grid-template-columns:1.1fr .9fr;
}}

.card {{
    background:rgba(18,26,45,.94);
    border:1px solid var(--border);
    border-radius:18px;
    padding:20px;
    box-shadow:0 12px 35px rgba(0,0,0,.2);
}}

.label {{
    color:var(--muted);
    font-size:13px;
}}

.value {{
    margin-top:8px;
    font-size:28px;
    font-weight:800;
}}

.positive {{ color:var(--green); }}
.negative {{ color:var(--red); }}

.section {{ margin-top:16px; }}

.category {{ margin:17px 0; }}

.category-head {{
    display:flex;
    justify-content:space-between;
    gap:15px;
    margin-bottom:7px;
}}

.bar {{
    height:11px;
    background:#26334c;
    border-radius:99px;
    overflow:hidden;
}}

.fill {{
    height:100%;
    background:var(--blue);
    border-radius:99px;
}}

table {{
    width:100%;
    border-collapse:collapse;
}}

th,td {{
    padding:12px;
    border-bottom:1px solid var(--border);
    text-align:left;
}}

th {{
    color:var(--muted);
    font-size:13px;
}}

.table-wrap {{
    overflow:auto;
}}

.notice {{
    border-left:4px solid var(--red);
    padding:15px;
    background:rgba(255,92,112,.07);
    border-radius:8px;
}}

footer {{
    color:var(--muted);
    font-size:12px;
    margin-top:20px;
}}

@media(max-width:900px) {{
    .kpis,.two {{ grid-template-columns:1fr 1fr; }}
}}

@media(max-width:600px) {{
    .kpis,.two {{ grid-template-columns:1fr; }}
    header {{ align-items:flex-start; flex-direction:column; }}
}}
</style>
</head>

<body>
<div class="container">

<header>
    <div>
        <h1>Dashboard Financeiro</h1>
        <p class="muted">
            Gerado automaticamente a partir de:
            <strong>{caminho_planilha.name}</strong>
        </p>
    </div>
    <div class="tag">Automático</div>
</header>

<section class="grid kpis">

    <div class="card">
        <div class="label">Receitas Totais</div>
        <div class="value positive">{dinheiro(total_receitas)}</div>
    </div>

    <div class="card">
        <div class="label">Despesas Totais</div>
        <div class="value negative">{dinheiro(total_despesas)}</div>
    </div>

    <div class="card">
        <div class="label">Saldo Líquido</div>
        <div class="value {status}">{dinheiro(saldo)}</div>
    </div>

    <div class="card">
        <div class="label">Quantidade de lançamentos</div>
        <div class="value">{len(receitas) + len(despesas)}</div>
    </div>

</section>

<section class="grid two section">

    <div class="card">
        <h2>Distribuição das despesas</h2>
        {barras if barras else '<p class="muted">Não foram encontradas categorias de despesas na estrutura da planilha.</p>'}
    </div>

    <div class="card">
        <h2>Diagnóstico</h2>
        <div class="notice">
            <strong>{diagnostico}</strong>
        </div>

        <h3>Resumo</h3>
        <p>Receitas: <strong class="positive">{dinheiro(total_receitas)}</strong></p>
        <p>Despesas: <strong class="negative">{dinheiro(total_despesas)}</strong></p>
        <p>Saldo: <strong class="{status}">{dinheiro(saldo)}</strong></p>

        <h3>Leitura automática</h3>
        <p class="muted">
            O dashboard calcula os totais diretamente dos lançamentos identificados
            na planilha e agrupa as despesas por categoria.
        </p>
    </div>

</section>

<section class="card section">
    <h2>Receitas</h2>
    <div class="table-wrap">
        <table>
            <thead>
                <tr>
                    <th>Categoria</th>
                    <th>Descrição</th>
                    <th>Valor</th>
                </tr>
            </thead>
            <tbody>
                {linhas_receitas or '<tr><td colspan="3">Nenhuma receita identificada.</td></tr>'}
            </tbody>
        </table>
    </div>
</section>

<section class="card section">
    <h2>Despesas</h2>
    <div class="table-wrap">
        <table>
            <thead>
                <tr>
                    <th>Categoria</th>
                    <th>Descrição</th>
                    <th>Valor</th>
                </tr>
            </thead>
            <tbody>
                {linhas_despesas or '<tr><td colspan="3">Nenhuma despesa identificada.</td></tr>'}
            </tbody>
        </table>
    </div>
</section>

<section class="card section">
    <h2>Dados processados</h2>
    <p class="muted">
        O JSON abaixo representa os dados extraídos da planilha e pode ser utilizado
        posteriormente para alimentar gráficos, filtros ou uma aplicação React.
    </p>
    <details>
        <summary>Mostrar JSON</summary>
        <pre style="overflow:auto">{dados_json}</pre>
    </details>
</section>

<footer>
    Dashboard gerado automaticamente pelo script.
</footer>

</div>
</body>
</html>
"""


def main():
    if len(sys.argv) < 2:
        print("Uso:")
        print("  python3 gerar_dashboard.py sua_planilha.xlsx")
        print("  python3 gerar_dashboard.py sua_planilha.ods")
        sys.exit(1)

    caminho = Path(sys.argv[1]).expanduser().resolve()

    if not caminho.exists():
        print(f"Erro: arquivo não encontrado: {caminho}")
        sys.exit(1)

    print(f"Lendo: {caminho.name}")

    try:
        dados = ler_planilha(caminho)
        receitas, despesas, ativos = extrair_financas(dados)
        html = criar_html(caminho, receitas, despesas)

        saida = caminho.with_name(caminho.stem + "_dashboard.html")
        saida.write_text(html, encoding="utf-8")

        print()
        print("Dashboard criado com sucesso!")
        print(f"Arquivo: {saida}")
        print(f"Receitas identificadas: {len(receitas)}")
        print(f"Despesas identificadas: {len(despesas)}")

    except Exception as erro:
        print(f"Erro ao processar a planilha: {erro}")
        sys.exit(1)


if __name__ == "__main__":
    main()
