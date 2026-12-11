import json
import os
from datetime import datetime
from modelos.produto import criar_objeto_produto


def carregar_catalogo(caminho_json):
    """Lê o estoque.json e devolve metadados e objetos instanciados por secção."""
    metadados = {
        "loja": "Amanda Mimos e Makes",
        "moeda": "EUR",
        "atualizado_em": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    }
    secoes_objetos = {}

    if not os.path.exists(caminho_json):
        os.makedirs(os.path.dirname(caminho_json), exist_ok=True)
        guardar_catalogo(caminho_json, metadados, secoes_objetos)
        return metadados, secoes_objetos

    try:
        with open(caminho_json, "r", encoding="utf-8") as ficheiro:
            conteudo = json.load(ficheiro)
        metadados["loja"] = conteudo.get("loja", metadados["loja"])
        metadados["moeda"] = conteudo.get("moeda", metadados["moeda"])
        metadados["atualizado_em"] = conteudo.get("atualizado_em", metadados["atualizado_em"])

        for nome_secao, lista_registos in conteudo.get("secoes_mobile", {}).items():
            secoes_objetos[nome_secao] = [
                criar_objeto_produto(registo) for registo in lista_registos
            ]
    except (json.JSONDecodeError, IOError) as erro:
        print(f"Erro ao ler o ficheiro JSON: {erro}")

    return metadados, secoes_objetos


def guardar_catalogo(caminho_json, metadados, secoes_objetos):
    """Serializa os objetos para manter a compatibilidade com a app mobile."""
    secoes_serializadas = {}
    total_itens = 0

    for nome_secao, lista_objetos in secoes_objetos.items():
        secoes_serializadas[nome_secao] = [
            produto.converter_para_dicionario() for produto in lista_objetos
        ]
        total_itens += len(lista_objetos)

    metadados["atualizado_em"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    estrutura_final = {
        "loja": metadados["loja"],
        "moeda": metadados["moeda"],
        "atualizado_em": metadados["atualizado_em"],
        "total_itens_cadastrados": total_itens,
        "secoes_mobile": secoes_serializadas,
    }

    with open(caminho_json, "w", encoding="utf-8") as ficheiro:
        json.dump(estrutura_final, ficheiro, ensure_ascii=False, indent=4)
