def ler_texto_com_retorno(mensagem):
    """Centraliza a leitura de texto e permite abortar qualquer etapa com '0'."""
    entrada = input(mensagem).strip()
    if entrada == "0":
        print("A voltar ao menu principal...")
        return None
    return entrada


def ler_inteiro_seguro(mensagem, permitir_vazio=False, valor_padrao=0, palavra_voltar="0"):
    """Converte entrada para inteiro usando try/except e suporta cancelamento."""
    entrada = input(mensagem).strip()
    if entrada.lower() == palavra_voltar.lower():
        print("A voltar ao menu principal...")
        return None
    if permitir_vazio and entrada == "":
        return valor_padrao
    try:
        return int(entrada)
    except ValueError:
        print("Entrada inválida: digite apenas números inteiros.")
        return False


def ler_decimal_seguro(mensagem):
    """Converte entrada para decimal (aceita vírgula ou ponto) usando try/except."""
    entrada = input(mensagem).strip()
    if entrada == "0":
        print("A voltar ao menu principal...")
        return None
    try:
        return float(entrada.replace(",", "."))
    except ValueError:
        print("Entrada inválida: digite um valor numérico (ex: 15.50).")
        return False
