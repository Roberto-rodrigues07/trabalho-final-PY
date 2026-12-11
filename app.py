import csv
import io
import os
import uuid
from datetime import datetime
from flask import Flask, flash, redirect, render_template, request, send_file, url_for
from modelos.produto import criar_objeto_produto
from servicos.operacoes import buscar_produtos_por_termo, contar_total_itens
from servicos.persistencia import carregar_catalogo, guardar_catalogo

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_ESTOQUE = os.path.join(BASE_DIR, "dados", "estoque.json")

app = Flask(__name__)
app.secret_key = "amanda_mimos_e_makes_chave_local"


@app.route("/")
def index():
    metadados, secoes_objetos = carregar_catalogo(ARQUIVO_ESTOQUE)
    secao_filtro = request.args.get("secao", "todas").strip().lower()
    termo_busca = request.args.get("busca", "").strip()

    nomes_secoes = list(secoes_objetos.keys())
    produtos_exibidos = []

    if termo_busca:
        encontrados = buscar_produtos_por_termo(secoes_objetos, termo_busca)
        produtos_exibidos = encontrados
    else:
        for secao, lista in secoes_objetos.items():
            if secao_filtro in ("", "todas") or secao.lower() == secao_filtro:
                for prod in lista:
                    produtos_exibidos.append((secao, prod))

    valor_total = sum(p.valor_total_estoque for _, p in produtos_exibidos)
    unidades_totais = sum(p.quantidade_estoque for _, p in produtos_exibidos)
    total_alerta = sum(
        1 for lista in secoes_objetos.values() for p in lista if p.esta_em_alerta
    )

    return render_template(
        "index.html",
        loja=metadados["loja"],
        total_catalogo=contar_total_itens(secoes_objetos),
        nomes_secoes=nomes_secoes,
        secao_filtro=secao_filtro,
        termo_busca=termo_busca,
        produtos_exibidos=produtos_exibidos,
        valor_total=valor_total,
        unidades_totais=unidades_totais,
        total_alerta=total_alerta,
    )


@app.route("/movimentar", methods=["POST"])
def movimentar_estoque():
    metadados, secoes_objetos = carregar_catalogo(ARQUIVO_ESTOQUE)
    codigo = request.form.get("codigo", "").strip()
    tipo = request.form.get("tipo", "").strip()
    quantidade_str = request.form.get("quantidade", "1").strip()

    try:
        quantidade = int(quantidade_str)
        if quantidade <= 0:
            raise ValueError
    except ValueError:
        flash("Quantidade inválida. Insira um número inteiro maior que zero.", "erro")
        return redirect(url_for("index"))

    encontrados = buscar_produtos_por_termo(secoes_objetos, codigo)
    if not encontrados:
        flash("Produto não encontrado.", "erro")
        return redirect(url_for("index"))

    _, produto = encontrados[0]
    if tipo == "saida":
        produto.registar_saida(quantidade)
        flash(
            f"Venda registada: -{quantidade} un. de '{produto.nome}' "
            f"(Total: {round(produto.preco_eur * quantidade, 2):.2f} €).",
            "sucesso",
        )
    elif tipo == "entrada":
        produto.registar_entrada(quantidade)
        flash(
            f"Reposição registada: +{quantidade} un. de '{produto.nome}' "
            f"(Novo stock: {produto.quantidade_estoque} un.).",
            "sucesso",
        )

    guardar_catalogo(ARQUIVO_ESTOQUE, metadados, secoes_objetos)
    return redirect(url_for("index"))


@app.route("/cadastrar", methods=["POST"])
def cadastrar():
    metadados, secoes_objetos = carregar_catalogo(ARQUIVO_ESTOQUE)
    secao = request.form.get("secao", "").strip().lower() or "geral"
    codigo_barras = request.form.get("codigo_barras", "").strip()
    nome = request.form.get("nome", "").strip()
    categoria = request.form.get("categoria", "").strip()
    preco_str = request.form.get("preco_eur", "0").strip().replace(",", ".")
    qtd_str = request.form.get("quantidade_estoque", "0").strip()

    if not nome:
        flash("O nome do produto é obrigatório.", "erro")
        return redirect(url_for("index"))

    if codigo_barras and buscar_produtos_por_termo(secoes_objetos, codigo_barras):
        flash("Já existe um produto registado com esse código de barras.", "erro")
        return redirect(url_for("index"))

    try:
        preco_eur = float(preco_str)
        qtd_inicial = int(qtd_str) if qtd_str else 0
        if preco_eur < 0 or qtd_inicial < 0:
            raise ValueError
    except ValueError:
        flash("Preço ou quantidade inicial inválidos.", "erro")
        return redirect(url_for("index"))

    dados_novo = {
        "codigo": uuid.uuid4().hex[:8],
        "codigo_barras": codigo_barras,
        "nome": nome,
        "secao": secao,
        "categoria_original": categoria,
        "preco_eur": preco_eur,
        "quantidade_estoque": qtd_inicial,
        "imagem_url": f"produtos_Images/{codigo_barras}.jpg" if codigo_barras else "",
        "detalhe_extra": f"Linha: {categoria}" if categoria else "",
        "tipo_tratamento": categoria if secao == "cabelo" else "",
        "tipo": "ProdutoCapilar" if secao == "cabelo" else "ProdutoCosmetico",
    }

    novo_produto = criar_objeto_produto(dados_novo)
    secoes_objetos.setdefault(secao, []).append(novo_produto)
    guardar_catalogo(ARQUIVO_ESTOQUE, metadados, secoes_objetos)
    flash(f"Produto '{nome}' adicionado à secção '{secao}'!", "sucesso")
    return redirect(url_for("index"))


@app.route("/exportar-csv")
def exportar_csv():
    _, secoes_objetos = carregar_catalogo(ARQUIVO_ESTOQUE)
    limite_str = request.args.get("limite", "2").strip()
    try:
        limite = int(limite_str)
    except ValueError:
        limite = 2

    itens_criticos = []
    for secao, lista_objetos in secoes_objetos.items():
        for produto in lista_objetos:
            if produto.quantidade_estoque <= limite:
                estado = "ESGOTADO" if produto.quantidade_estoque <= 0 else "STOCK BAIXO"
                saidas = produto.historico_movimento.get("saidas_registradas", 0)
                itens_criticos.append([
                    secao,
                    produto.tipo,
                    produto.codigo,
                    produto.codigo_barras,
                    produto.nome,
                    produto.obter_detalhe_especifico(),
                    produto.quantidade_estoque,
                    saidas,
                    f"{produto.preco_eur:.2f}".replace(".", ","),
                    estado,
                ])

    itens_criticos.sort(key=lambda item: (item[6], item[0], item[4]))

    buffer_texto = io.StringIO()
    escritor = csv.writer(buffer_texto, delimiter=";")
    escritor.writerow([
        "Secção",
        "Classe",
        "Código Interno",
        "Código de Barras",
        "Produto",
        "Detalhe",
        "Stock Atual",
        "Saídas Registadas",
        "Preço Unitário (€)",
        "Estado",
    ])
    escritor.writerows(itens_criticos)

    buffer_bytes = io.BytesIO(buffer_texto.getvalue().encode("utf-8-sig"))
    nome_ficheiro = f"relatorio_stock_baixo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return send_file(
        buffer_bytes,
        mimetype="text/csv",
        as_attachment=True,
        download_name=nome_ficheiro,
    )


if __name__ == "__main__":
    app.run(debug=True)
