import csv
import os
import uuid
from datetime import datetime
from modelos.produto import criar_objeto_produto
from servicos.entradas import (
    ler_decimal_seguro,
    ler_inteiro_seguro,
    ler_texto_com_retorno,
)
from servicos.persistencia import guardar_catalogo


def contar_total_itens(secoes_objetos):
    return sum(len(lista) for lista in secoes_objetos.values())


def buscar_produtos_por_termo(secoes_objetos, termo):
    """Devolve correspondência exata por código ou parcial por nome."""
    termo_normalizado = termo.strip().lower()
    encontrados = []

    for secao, lista_objetos in secoes_objetos.items():
        for produto in lista_objetos:
            if (
                termo_normalizado == produto.codigo_barras.lower()
                or termo_normalizado == produto.codigo.lower()
            ):
                return [(secao, produto)]
            if termo_normalizado in produto.nome.lower():
                encontrados.append((secao, produto))

    return encontrados


def selecionar_produto_interativo(secoes_objetos, termo):
    """Resolve buscas com múltiplos resultados sem duplicar código entre venda e reposição."""
    encontrados = buscar_produtos_por_termo(secoes_objetos, termo)
    if not encontrados:
        print("Nenhum produto encontrado.")
        return None, None

    if len(encontrados) == 1:
        return encontrados[0]

    print("\nVários produtos encontrados:")
    for indice, (secao, produto) in enumerate(encontrados, 1):
        print(
            f"  {indice}. [{secao}] {produto.nome} (Cód: {produto.codigo_barras}) "
            f"- Stock: {produto.quantidade_estoque} | {produto.preco_eur:.2f} €"
        )
    print("  0. Voltar")

    escolha = ler_inteiro_seguro("Número do produto: ")
    if escolha is None or escolha is False:
        return None, None
    if not (1 <= escolha <= len(encontrados)):
        print("Número fora da lista.")
        return None, None

    return encontrados[escolha - 1]


def consultar_inventario(secoes_objetos):
    if not secoes_objetos:
        print("Catálogo vazio.")
        return

    print("\n--- CONSULTAR INVENTÁRIO (0 para Voltar) ---")
    nomes_secoes = list(secoes_objetos.keys())
    for indice, secao in enumerate(nomes_secoes, 1):
        print(f"  {indice}. {secao.capitalize()} ({len(secoes_objetos[secao])} itens)")
    print("  T. Todas as secções")
    print("  0. Voltar")

    escolha = input("\nEscolha uma opção (Enter para todas): ").strip().lower()
    if escolha == "0":
        return

    if escolha in ("", "t"):
        secoes_exibir = nomes_secoes
    elif escolha.isdigit() and 1 <= int(escolha) <= len(nomes_secoes):
        secoes_exibir = [nomes_secoes[int(escolha) - 1]]
    else:
        print("Opção inválida.")
        return

    valor_total_catalogo = 0.0
    unidades_totais = 0

    print(f"\n{'SECÇÃO':<11} | {'CÓD. BARRAS':<14} | {'PRODUTO':<30} | {'DETALHE':<22} | {'QTD':<4} | {'PREÇO'}")
    print("-" * 102)

    for secao in secoes_exibir:
        for produto in secoes_objetos[secao]:
            valor_total_catalogo += produto.valor_total_estoque
            unidades_totais += produto.quantidade_estoque
            print(
                f"{secao[:11]:<11} | {produto.codigo_barras[:14]:<14} | "
                f"{produto.nome[:30]:<30} | {produto.obter_detalhe_especifico()[:22]:<22} | "
                f"{produto.quantidade_estoque:<4} | {produto.preco_eur:>6.2f} €"
            )

    print("-" * 102)
    print(f"Unidades físicas em stock: {unidades_totais} un.")
    print(f"Valor total em stock:     {valor_total_catalogo:.2f} €")


def processar_movimento_estoque(caminho_json, metadados, secoes_objetos, tipo_movimento):
    """Função única para saída e entrada, evitando repetição de lógica."""
    titulo = "REGISTAR VENDA (SAÍDA)" if tipo_movimento == "saida" else "REPOR STOCK (ENTRADA)"
    print(f"\n--- {titulo} (0 para Voltar) ---")

    termo = ler_texto_com_retorno("Código de barras, código interno ou nome: ")
    if not termo:
        return

    secao, produto = selecionar_produto_interativo(secoes_objetos, termo)
    if produto is None:
        return

    print(f"\nProduto: {produto.nome} ({produto.__class__.__name__} | Secção: {secao})")
    print(f"Stock atual: {produto.quantidade_estoque} un. | Preço: {produto.preco_eur:.2f} €")

    quantidade = ler_inteiro_seguro("Quantidade (0 para Voltar): ")
    if quantidade is None or quantidade is False:
        return
    if quantidade <= 0:
        print("A quantidade deve ser maior que zero.")
        return

    if tipo_movimento == "saida":
        if quantidade > produto.quantidade_estoque:
            confirmar = input(
                f"Stock insuficiente ({produto.quantidade_estoque} un.). Continuar? (s/n): "
            ).strip().lower()
            if confirmar != "s":
                print("Operação cancelada.")
                return
        produto.registar_saida(quantidade)
        print(f"Venda registada! Total: {round(produto.preco_eur * quantidade, 2):.2f} €")
    else:
        produto.registar_entrada(quantidade)
        print(f"Reposição concluída! Novo stock: {produto.quantidade_estoque} un.")

    guardar_catalogo(caminho_json, metadados, secoes_objetos)


def registar_venda(caminho_json, metadados, secoes_objetos):
    processar_movimento_estoque(caminho_json, metadados, secoes_objetos, "saida")


def repor_estoque(caminho_json, metadados, secoes_objetos):
    processar_movimento_estoque(caminho_json, metadados, secoes_objetos, "entrada")


def cadastrar_novo_produto(caminho_json, metadados, secoes_objetos):
    print("\n--- CADASTRAR NOVO PRODUTO (0 para Voltar) ---")
    if secoes_objetos:
        print("Secções existentes:", ", ".join(secoes_objetos.keys()))

    secao = ler_texto_com_retorno("Secção (ex: cabelo, pele, maquiagem): ")
    if secao is None:
        return
    secao = secao.lower() or "geral"

    codigo_barras = ler_texto_com_retorno("Código de barras: ")
    if codigo_barras is None:
        return
    if codigo_barras and buscar_produtos_por_termo(secoes_objetos, codigo_barras):
        print("Já existe um produto com este código de barras.")
        return

    nome = ler_texto_com_retorno("Nome do produto: ")
    if not nome:
        return

    categoria = ler_texto_com_retorno("Marca / Categoria (ex: Gold spell, Wepink): ")
    if categoria is None:
        return

    preco_eur = ler_decimal_seguro("Preço de venda (€): ")
    if preco_eur is None or preco_eur is False:
        return
    if preco_eur < 0:
        print("O preço não pode ser negativo.")
        return

    quantidade_inicial = ler_inteiro_seguro(
        "Stock inicial (Enter = 0 | 'voltar' = Cancelar): ",
        permitir_vazio=True,
        valor_padrao=0,
        palavra_voltar="voltar",
    )
    if quantidade_inicial is None or quantidade_inicial is False:
        return
    if quantidade_inicial < 0:
        print("A quantidade inicial não pode ser negativa.")
        return

    dados_novo = {
        "codigo": uuid.uuid4().hex[:8],
        "codigo_barras": codigo_barras,
        "nome": nome,
        "secao": secao,
        "categoria_original": categoria,
        "preco_eur": preco_eur,
        "quantidade_estoque": quantidade_inicial,
        "imagem_url": f"produtos_Images/{codigo_barras}.jpg" if codigo_barras else "",
        "detalhe_extra": f"Linha: {categoria}" if categoria else "",
        "tipo_tratamento": categoria if secao == "cabelo" else "",
        "tipo": "ProdutoCapilar" if secao == "cabelo" else "ProdutoCosmetico",
    }

    novo_produto = criar_objeto_produto(dados_novo)
    secoes_objetos.setdefault(secao, []).append(novo_produto)
    guardar_catalogo(caminho_json, metadados, secoes_objetos)
    print(f"Produto '{nome}' ({novo_produto.__class__.__name__}) guardado com sucesso!")


def procurar_produto(secoes_objetos):
    print("\n--- PROCURAR PRODUTO (0 para Voltar) ---")
    termo = ler_texto_com_retorno("Código de barras, código interno ou nome: ")
    if not termo:
        return

    resultados = buscar_produtos_por_termo(secoes_objetos, termo)
    if not resultados:
        print("Nenhum produto encontrado.")
        return

    for secao, produto in resultados:
        estado = "ALERTA" if produto.esta_em_alerta else "OK"
        print(
            f"[{secao}] {produto.nome} ({produto.__class__.__name__}) | "
            f"Cód: {produto.codigo_barras} | Stock: {produto.quantidade_estoque} un. [{estado}] | "
            f"Preço: {produto.preco_eur:.2f} €"
        )


def exportar_relatorio_stock_baixo(secoes_objetos, pasta_relatorios):
    print("\n--- EXPORTAR RELATÓRIO DE STOCK BAIXO / ZERADO ('voltar' para Cancelar) ---")
    limite = ler_inteiro_seguro(
        "Limite máximo de unidades (Enter = 2 | 'voltar' = Menu): ",
        permitir_vazio=True,
        valor_padrao=2,
        palavra_voltar="voltar",
    )
    if limite is None or limite is False:
        return

    itens_criticos = []
    for secao, lista_objetos in secoes_objetos.items():
        for produto in lista_objetos:
            if produto.quantidade_estoque <= limite:
                estado = "ESGOTADO" if produto.quantidade_estoque <= 0 else "STOCK BAIXO"
                saidas = produto.historico_movimento.get("saidas_registradas", 0)
                itens_criticos.append({
                    "secao": secao,
                    "tipo": produto.tipo,
                    "codigo": produto.codigo,
                    "codigo_barras": produto.codigo_barras,
                    "nome": produto.nome,
                    "detalhe": produto.obter_detalhe_especifico(),
                    "quantidade_estoque": produto.quantidade_estoque,
                    "saidas_registradas": saidas,
                    "preco_eur": f"{produto.preco_eur:.2f}".replace(".", ","),
                    "estado": estado,
                })

    if not itens_criticos:
        print(f"Nenhum produto encontrado com stock igual ou inferior a {limite} un.")
        return

    os.makedirs(pasta_relatorios, exist_ok=True)
    itens_criticos.sort(key=lambda item: (item["quantidade_estoque"], item["secao"], item["nome"]))
    nome_ficheiro = f"relatorio_stock_baixo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    caminho_csv = os.path.join(pasta_relatorios, nome_ficheiro)

    colunas = [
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
    ]

    try:
        # utf-8-sig e separador ';' evitam problemas de acentuação e colunas no Excel PT
        with open(caminho_csv, mode="w", newline="", encoding="utf-8-sig") as ficheiro:
            escritor = csv.writer(ficheiro, delimiter=";")
            escritor.writerow(colunas)
            for item in itens_criticos:
                escritor.writerow(list(item.values()))
        print(f"Relatório exportado ({len(itens_criticos)} itens): {caminho_csv}")
    except IOError as erro:
        print(f"Erro ao gravar ficheiro CSV: {erro}")
