# Amanda Mimos e Makes — Sistema de Gestão de Inventário

Sistema modular de controlo de stock desenvolvido em **Python**, oferecendo tanto uma interface de **linha de comandos (CLI)** com navegação recursiva quanto um **painel web interativo em Flask + HTML** que partilham a mesma base de dados em JSON.

---

## Funcionalidades Principais

- **Consulta e Pesquisa Inteligente:** Filtragem de produtos por secção (`cabelo`, `pele`, `geral`, etc.) ou pesquisa rápida por nome, código interno ou código de barras.
- **Movimentação de Stock:** Registo imediato de vendas (saídas) e reposições (entradas) com atualização automática das quantidades e do histórico de movimentos.
- **Cadastro de Produtos:** Adição de novos itens ao catálogo com validação rigorosa de entradas e verificação de duplicidade de código de barras.
- **Alertas e Relatórios CSV:** Identificação automática de itens esgotados ou com stock baixo ($\le 2$ unidades) e exportação direta para ficheiro `.csv` compatível com Excel.
- **Dupla Interface (Terminal & Web):** Execução tanto via terminal (`main.py`) como pelo navegador (`app.py`) sem duplicação de regras de negócio.

---

## Arquitetura do Projeto

O código foi organizado seguindo boas práticas de separação de responsabilidades e nomenclatura em `snake_case`:

```text
trabalho-final-PY/
├── main.py                  # Ponto de entrada via terminal (menu recursivo)
├── app.py                   # Servidor web Flask e rotas HTTP
├── templates/
│   └── index.html           # Interface web responsiva em HTML/CSS
├── modelos/
│   └── produto.py           # Classes POO (Produto, ProdutoCapilar, ProdutoCosmetico)
├── servicos/
│   ├── entradas.py          # Leitura e validação segura de inputs (try/except)
│   ├── operacoes.py         # Regras de pesquisa, contagem e manipulação do catálogo
│   └── persistencia.py      # Leitura e gravação de dados em JSON
├── dados/
│   └── estoque.json         # Base de dados persistente partilhada
└── relatorios/              # Diretório de destino para relatórios CSV gerados
```

---

## Conceitos Técnicos Aplicados

- **Programação Orientada a Objetos (POO):**
  - Classe base `Produto` com construtor `__init__` e métodos de movimentação.
  - Especialização através de **herança** e `super()` nas subclasses `ProdutoCapilar` e `ProdutoCosmetico`.
  - Uso de decoradores `@property` para atributos calculados dinamicamente (`valor_total_estoque` e `esta_em_alerta`).
- **Recursividade e Validação:**
  - Menu principal recursivo no modo terminal com opções seguras de retorno.
  - Tratamento de exceções com `try/except` para impedir falhas por entradas inválidas.

---

## Como Executar

### 1. Pré-requisitos
Certifique-se de ter o **Python 3.10+** instalado. Para utilizar a interface web, instale o **Flask**:

```bash
python -m pip install flask
```

### 2. Executar a Versão Web (Navegador)
Na raiz do projeto, inicie o servidor Flask:

```bash
python app.py
```
Aceda no navegador ao endereço: `http://127.0.0.1:5000`

### 3. Executar a Versão de Terminal (CLI)
Para utilizar o menu interativo no terminal:

```bash
python main.py
```

---

## Autor

Desenvolvido por **Roberto Rodrigues** como projeto final de Python.