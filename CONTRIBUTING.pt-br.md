# Como contribuir

[English](CONTRIBUTING.md) · [Español](CONTRIBUTING.es.md) · [README PT-BR](README.pt-br.md)

## Adicionar uma versão ou um modelo

Use seu próprio firmware oficial. Endereços de versões diferentes podem variar mesmo quando os componentes parecem semelhantes. Não copie uma tabela de uma versão para outra.

1. Registre o hash SHA-256 do RCX oficial em `data/firmware-manifest.json`.
2. Confira a estrutura com os dois inspetores independentes.
3. Identifique a rotina de inicialização e de sincronização de cache; a execução real requer confirmação por hardware.
4. Localize o subsistema CSIC e confira cada opcode original antes de gerar uma especificação.
5. Crie uma tabela sob `data/patches/<familia>/<versao>.json`.
6. Cumpra as verificações do [AGENTS.md](AGENTS.md) e mantenha a classificação experimental até validar a instalação.

Não relaxe a verificação de hashes. Para MF22QA, use o [guia específico](docs/pt-br/XP241.md) e conserve o bloqueio de geração experimental.

## Relatar um resultado

Informe modelo, versão, SHA-256 do RCX original, alterações observadas, resultado após reiniciar, testes de impressão realizados somente com tinta suficiente, erros do atualizador e itens não verificados. Consulte [modelo de relatório original (EN)](docs/en/result-template.md) e [exemplo XP-241 em PT-BR](docs/pt-br/resultado-xp241-mf22qa.md).

## O que não é aceito

Firmware binário, chaves, ativadores, emuladores de licença, dumps de EEPROM de terceiros, dados privados ou patches sem verificação dos hashes e opcodes.

## Traduções

A documentação do projeto original está em inglês e espanhol; este fork acrescenta README, guia de contribuição e material específico da XP-241 em português brasileiro. Traduções adicionais são bem-vindas. Preserve atribuição, licenças e distinção entre evidências e hipóteses.

Adaptado do CONTRIBUTING.md original do projeto de TSCNEO (CC BY-SA 4.0).
