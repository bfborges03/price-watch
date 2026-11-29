# price-watch

Monitor automático de **taxas de maquininhas de cartão**. O projeto coleta as taxas publicadas por provedores de pagamento, guarda o histórico em CSV, compara cada coleta com a anterior e **avisa por e-mail** quando algo muda.

Hoje o projeto acompanha o **PagBank**, a primeira fonte implementada. A estrutura foi pensada para receber outras maquininhas no futuro.

## O que ele faz

1. **Coleta** as tabelas de taxas direto da página pública do provedor.
2. **Guarda** cada coleta num histórico (`price_history.csv`), com data e hora.
3. **Compara** com a coleta anterior e identifica quais taxas mudaram.
4. **Avisa por e-mail**: taxas alteradas, sem mudanças ou primeira coleta.
5. **Roda sozinho** toda segunda-feira, pelo GitHub Actions.

## Fontes de dados

| Provedor | Tabelas acompanhadas | Status |
|---|---|---|
| PagBank | Promocional, até R$ 2.000, acima de R$ 2.000 | Ativo |
| Outras maquininhas | A definir | Planejado |

Cada coleta guarda 84 taxas do PagBank: 14 formas de pagamento (Pix, débito, crédito à vista e parcelado de 2x a 12x) por 2 grupos de bandeiras, em 3 tabelas.

## Como funciona

```
GitHub Actions (toda segunda, 08:17)
        |
     main.py  --->  src/collector.py   coleta as taxas do site
        |      --->  src/storage.py     compara e guarda o histórico
        |      --->  src/notifier.py    monta e envia o e-mail
        v
   branch "data"  (price_history.csv)
```

- O **código** fica na branch `main`.
- O **histórico** fica numa branch separada, a `data`, gravada pelo próprio robô.
- Logins e senhas ficam nos **Secrets** do GitHub, nunca no código.

## Estrutura do projeto

```
price-watch/
├── .github/workflows/monitor.yml   # agendamento no GitHub Actions
├── src/
│   ├── collector.py                # coleta das taxas
│   ├── storage.py                  # histórico e comparação
│   └── notifier.py                 # envio de e-mail
├── main.py                         # ponto de entrada
└── requirements.txt                # dependências
```

## Como rodar no seu computador

Requisitos: Python 3.10 ou superior.

```bash
git clone https://github.com/bfborges03/price-watch.git
cd price-watch
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows (PowerShell)
# source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
python main.py
```

Sem configurar o e-mail, o programa coleta, guarda o histórico em `data/price_history.csv` e mostra o resultado na tela.

### Enviar e-mail

O envio lê estas variáveis de ambiente:

| Variável | Conteúdo |
|---|---|
| `EMAIL_USER` | Gmail que envia os avisos |
| `EMAIL_PASSWORD` | Senha de app desse Gmail |
| `EMAIL_TO` | Destinatários, separados por vírgula |

No GitHub Actions, elas são configuradas em **Settings → Secrets and variables → Actions**.

## Onde está o histórico

O histórico completo fica na branch [`data`](https://github.com/bfborges03/price-watch/tree/data), no arquivo `price_history.csv`. Cada coleta acrescenta linhas com estas colunas:

`tabela`, `descricao`, `metodo_pagamento`, `grupo_bandeira`, `taxa_percentual`, `collected_at`, `source_url`

## Roadmap

- [x] Coleta das taxas do PagBank
- [x] Histórico em CSV e comparação com a coleta anterior
- [x] Aviso por e-mail
- [x] Execução semanal automática (GitHub Actions)
- [ ] Anexo em CSV no e-mail quando houver mudanças
- [ ] Dashboard com a evolução das taxas
- [ ] Aviso por WhatsApp
- [ ] Suporte a outras maquininhas (um coletor por provedor)
- [ ] Testes automáticos

## Aviso

Projeto de estudo e portfólio. Os dados vêm de páginas públicas dos provedores e podem mudar de estrutura sem aviso. O projeto não tem vínculo com nenhum dos provedores monitorados. Consulte sempre a fonte oficial para valores atualizados e respeite os termos de uso de cada site.