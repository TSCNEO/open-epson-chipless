# Open Epson Chipless

[English](README.md) · [Español](README.es.md) · [Como contribuir](CONTRIBUTING.pt-br.md)

## Escolha como deseja implementar

- **[Eu mesmo vou implementar](docs/pt-br/XP241.md#eu-mesmo-vou-implementar)** — guia técnico para a XP-241, formatos, dependências, hashes e testes.
- **[Quero implementar com IA](docs/pt-br/XP241.md#quero-implementar-com-ia)** — instruções para agentes de código, verificações obrigatórias e limites.
- [Relatório do ensaio da XP-241](docs/pt-br/resultado-xp241-mf22qa.md) · [AGENTS.md](AGENTS.md)

Este fork do [Open Epson Chipless de TSCNEO](https://github.com/TSCNEO/open-epson-chipless) acrescenta uma extensão experimental para a Epson XP-241 / XP-240 Series com MF22QA. O firmware é gerado **a partir do seu próprio pacote oficial Epson**. Não distribuímos imagens de firmware, chaves, ativadores ou servidores de licença.

## Compatibilidade e evidências

| Família / firmware | Situação |
|---|---|
| XP-247 — 20.25.EF20J9 | Validado pelo projeto original em hardware, inclusive com o chip de um cartucho coberto |
| XP-243 / XP-245 — EF20J9 | Família-alvo do projeto original; consulte as evidências específicas antes de usar |
| XP-241 — 20.26.MF22QA | Evidência física positiva em uma unidade no Brasil; instalação experimental, recuperação não validada |
| Outros modelos/versões | Não presumir compatibilidade; usar análise e verificações de versão |

**XP-241:** após a tentativa de atualização, a impressora voltou a aceitar impressão, imprimiu ciano e amarelo e, após reiniciar, apresentou todos os indicadores cheios e estado Pronta. A versão interna continua MF22QA. O atualizador reportou erro aos 99% e a tentativa seguinte travou aos 28%. A combinação desses sinais é consistente com o mecanismo chipless, mas não demonstra a causa exata do erro, a completa imagem gravada ou um processo de instalação reproduzível. Consulte [o relatório em português](docs/pt-br/resultado-xp241-mf22qa.md).

**XP-247:** o mantenedor original documentou uma impressão concluída com um chip fisicamente coberto e indicadores que permaneceram cheios. Consulte [a evidência original (inglês)](docs/en/verificado.md) ou [em espanhol](docs/verificado.md).

## O que faz e o que não faz

O projeto modifica rotinas de leitura e validação dos chips durante a inicialização. Não repara cabeçotes, não cria tinta e não desbloqueia software comercial. Os indicadores podem deixar de representar níveis reais: acompanhe fisicamente a tinta e nunca imprima nem limpe o cabeçote enquanto houver um canal seco.

## Requisitos

- Python 3.10 ou superior (biblioteca padrão para construir, inspecionar e verificar).
- Capstone para descoberta e análise avançada; Unicorn para emulação opcional da extensão MF.
- Pacote oficial correspondente ao modelo e à versão exatos, fornecido por você.
- Para experimentos físicos, energia estável, USB e um plano de recuperação confirmado.

## Início rápido: XP-241 / MF22QA

No Windows, dentro da raiz do projeto, usando sua cópia exata do EXE oficial:

```powershell
py -3 preparar_local.py .\FWF732TL_MF22QA.exe --out-dir .\build-xp241
```

O gerador confere a identidade do arquivo e verifica a saída; não executa o atualizador nem acessa a impressora. Consulte [o guia completo](docs/pt-br/XP241.md) para formatos, hashes, dependências, arquivos oficiais, testes e limites.

## Início rápido: família original EF20J9

Estes comandos são do projeto original; não use os números do EF20J9 para MF22QA.

```bash
python3 tools/inspeccionar.py FWF731TL.efu --resumen
python3 tools/construir.py FWF731TL.efu --out-dir build
python3 tools/verificar.py FWF731TL.efu build/FWF731TL.efu
```

Se a versão ou o hash não corresponderem, pare. Para outra versão, a descoberta produz candidatos, não autorização para gravar:

```bash
python3 tools/descubrir.py FW.efu
```

São necessárias análise dos candidatos de inicialização/cache, validação dos opcodes originais e revisão da tabela. Consulte [metodologia original (EN)](docs/en/metodologia.md).

## Verificação técnica

Dois inspetores independentes conferem a estrutura do pacote. A comparação e a emulação comprovam determinados aspectos do código, não substituem o teste real. Na extensão MF22QA, 15 pontos passaram na comparação de contexto, o hook foi emulado em RAM virtual e os componentes do firmware foram preservados. A área inicial de 64 KiB não integra a imagem gerada. O resultado não garante que a recuperação funcione no seu equipamento.

## Instalação e segurança

Firmware modificado pode impedir o funcionamento da impressora. Preserve seu pacote original, confirme a recuperação do modelo e não interrompa uma gravação ativa. O [procedimento original (EN)](docs/en/flasheo.md) refere-se à família original. Nosso ensaio USB na XP-241 não estabeleceu um fluxo de gravação plenamente validado. Consulte também o [suporte oficial Epson XP-241](https://epson.com.br/Suporte/Impressoras/Impressoras-multifuncionais/Epson-XP/Epson-XP-241/s/SPT_C11CF29301).

## Contribua

Veja [como contribuir em português](CONTRIBUTING.pt-br.md). Envie modelo, versão, hashes, testes e limitações. Não anexe firmware, chaves, dados pessoais ou identificadores do dispositivo.

## Estrutura

- `tools/`: inspeção, construção, verificação e descoberta.
- `data/`: hashes de versões oficiais e especificações.
- `tests/`: regressão e emulação da extensão MF.
- `docs/`: documentação original em espanhol.
- `docs/en/`: documentação em inglês.
- `docs/pt-br/`: guias e relatório da extensão em português brasileiro.
- `AGENTS.md`: protocolo técnico para agentes.

## Licença e atribuição

Código sob **0BSD**, documentação sob **CC BY-SA 4.0**. Este README é uma versão PT-BR derivada e adaptada do README do projeto original de TSCNEO, com os resultados experimentais da XP-241 acrescentados. Sem garantia de funcionamento. Leia [o enquadramento legal e ético original (EN)](LEGAL_AND_ETHICS.md); a distribuição pública de tecnologias de modificação pode estar sujeita a restrições locais. Não é orientação jurídica.
