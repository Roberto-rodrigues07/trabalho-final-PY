import uuid


class Produto:
    """Classe mãe que representa a estrutura base de um item no catálogo."""

    def __init__(
        self,
        codigo,
        codigo_barras,
        nome,
        secao,
        categoria_original,
        preco_eur,
        quantidade_estoque,
        historico_movimento=None,
        imagem_url="",
        detalhe_extra="",
        tipo="ProdutoGeral",
    ):
        self.tipo = tipo
        self.codigo = codigo
        self.codigo_barras = str(codigo_barras)
        self.nome = nome
        self.secao = secao
        self.categoria_original = categoria_original
        self.preco_eur = round(float(preco_eur), 2)
        self.quantidade_estoque = int(quantidade_estoque)
        self.historico_movimento = self._normalizar_historico(historico_movimento)
        self.imagem_url = imagem_url
        self.detalhe_extra = detalhe_extra

    @property
    def valor_total_estoque(self):
        """Calcula o valor financeiro imobilizado neste produto."""
        return round(self.preco_eur * self.quantidade_estoque, 2)

    @property
    def esta_em_alerta(self):
        """Indica se o produto precisa de reposição urgente (2 ou menos unidades)."""
        return self.quantidade_estoque <= 2

    def _normalizar_historico(self, historico):
        if isinstance(historico, dict):
            return historico
        return {
            "entradas_registradas": self.quantidade_estoque,
            "saidas_registradas": 0,
            "saldo_calculado": self.quantidade_estoque,
        }

    def registar_entrada(self, quantidade):
        self.quantidade_estoque += quantidade
        entradas = self.historico_movimento.get("entradas_registradas", 0) + quantidade
        self.historico_movimento["entradas_registradas"] = entradas
        self._atualizar_saldo()

    def registar_saida(self, quantidade):
        self.quantidade_estoque -= quantidade
        saidas = self.historico_movimento.get("saidas_registradas", 0) + quantidade
        self.historico_movimento["saidas_registradas"] = saidas
        self._atualizar_saldo()

    def _atualizar_saldo(self):
        entradas = self.historico_movimento.get("entradas_registradas", 0)
        saidas = self.historico_movimento.get("saidas_registradas", 0)
        self.historico_movimento["saldo_calculado"] = entradas - saidas

    def obter_detalhe_especifico(self):
        return self.categoria_original or "-"

    def converter_para_dicionario(self):
        return {
            "tipo": self.tipo,
            "codigo": self.codigo,
            "codigo_barras": self.codigo_barras,
            "nome": self.nome,
            "secao": self.secao,
            "categoria_original": self.categoria_original,
            "preco_eur": self.preco_eur,
            "quantidade_estoque": self.quantidade_estoque,
            "historico_movimento": self.historico_movimento,
            "imagem_url": self.imagem_url,
            "detalhe_extra": self.detalhe_extra,
        }


class ProdutoCapilar(Produto):
    """Classe filha especializada em tratamentos capilares."""

    def __init__(self, *args, tipo_tratamento="", **kwargs):
        super().__init__(*args, tipo="ProdutoCapilar", **kwargs)
        self.tipo_tratamento = tipo_tratamento or self.categoria_original

    def obter_detalhe_especifico(self):
        if self.tipo_tratamento:
            return f"Tratamento: {self.tipo_tratamento}"
        return super().obter_detalhe_especifico()

    def converter_para_dicionario(self):
        dados = super().converter_para_dicionario()
        dados["tipo_tratamento"] = self.tipo_tratamento
        return dados


class ProdutoCosmetico(Produto):
    """Classe filha especializada em cosméticos, perfumaria e maquilhagem."""

    def __init__(self, *args, linha_cosmetica="", **kwargs):
        super().__init__(*args, tipo="ProdutoCosmetico", **kwargs)
        self.linha_cosmetica = linha_cosmetica or self.categoria_original

    def obter_detalhe_especifico(self):
        if self.linha_cosmetica:
            return f"Linha: {self.linha_cosmetica}"
        return super().obter_detalhe_especifico()

    def converter_para_dicionario(self):
        dados = super().converter_para_dicionario()
        if self.linha_cosmetica:
            dados["detalhe_extra"] = f"Linha: {self.linha_cosmetica}"
        return dados


def criar_objeto_produto(dados_item):
    """Instancia a subclasse adequada conforme o tipo ou secção do registo JSON."""
    tipo_item = dados_item.get("tipo", "ProdutoGeral")
    atributos_comuns = {
        "codigo": dados_item.get("codigo", uuid.uuid4().hex[:8]),
        "codigo_barras": dados_item.get("codigo_barras", ""),
        "nome": dados_item.get("nome", "Sem Nome"),
        "secao": dados_item.get("secao", "geral"),
        "categoria_original": dados_item.get("categoria_original", ""),
        "preco_eur": dados_item.get("preco_eur", 0.0),
        "quantidade_estoque": dados_item.get("quantidade_estoque", 0),
        "historico_movimento": dados_item.get("historico_movimento"),
        "imagem_url": dados_item.get("imagem_url", ""),
        "detalhe_extra": dados_item.get("detalhe_extra", ""),
    }

    if tipo_item == "ProdutoCapilar" or atributos_comuns["secao"] == "cabelo":
        return ProdutoCapilar(
            tipo_tratamento=dados_item.get("tipo_tratamento", ""),
            **atributos_comuns,
        )
    if tipo_item == "ProdutoCosmetico":
        return ProdutoCosmetico(
            linha_cosmetica=atributos_comuns["categoria_original"],
            **atributos_comuns,
        )
    return Produto(tipo=tipo_item, **atributos_comuns)
