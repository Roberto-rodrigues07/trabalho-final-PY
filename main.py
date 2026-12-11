import os
from servicos.operacoes import (
    cadastrar_novo_produto,
    consultar_inventario,
    contar_total_itens,
    exportar_relatorio_stock_baixo,
    procurar_produto,
    registar_venda,
    repor_estoque,
)
from servicos.persistencia import carregar_catalogo

# Resolve caminhos relativos à raiz do projeto independentemente de onde o terminal abrir
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_ESTOQUE = os.path.join(BASE_DIR, "dados", "estoque.json")
PASTA_RELATORIOS = os.path.join(BASE_DIR, "relatorios")


def executar_menu_recursivo(caminho_json, pasta_relatorios, metadados, secoes_objetos):
    """Escolhe a opção e chama a função correspondente; termina apenas na opção 0."""
    print("\n====================================================")
    print(f"   {metadados['loja'].upper()} | {contar_total_itens(secoes_objetos)} PRODUTOS")
    print("====================================================")
    print("1. Consultar Inventário")
    print("2. Registar Venda (Baixa de Stock)")
    print("3. Repor Stock (Entrada de Produto)")
    print("4. Cadastrar Novo Produto")
    print("5. Procurar Produto")
    print("6. Exportar Relatório de Stock Baixo / Zerado (CSV)")
    print("0. Sair")

    opcao = input("\nEscolha uma opção: ").strip()

    if opcao == "0":
        print("Sistema encerrado.")
        return

    if opcao == "1":
        consultar_inventario(secoes_objetos)
    elif opcao == "2":
        registar_venda(caminho_json, metadados, secoes_objetos)
    elif opcao == "3":
        repor_estoque(caminho_json, metadados, secoes_objetos)
    elif opcao == "4":
        cadastrar_novo_produto(caminho_json, metadados, secoes_objetos)
    elif opcao == "5":
        procurar_produto(secoes_objetos)
    elif opcao == "6":
        exportar_relatorio_stock_baixo(secoes_objetos, pasta_relatorios)
    else:
        print("Opção inválida.")

    executar_menu_recursivo(caminho_json, pasta_relatorios, metadados, secoes_objetos)


def iniciar_sistema():
    metadados, secoes_objetos = carregar_catalogo(ARQUIVO_ESTOQUE)
    executar_menu_recursivo(ARQUIVO_ESTOQUE, PASTA_RELATORIOS, metadados, secoes_objetos)


if __name__ == "__main__":
    iniciar_sistema()
