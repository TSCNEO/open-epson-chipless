# XP-241 / MF22QA — relatório de hardware (19/12/2026)

[Relatório em inglês](../en/xp241-mf22qa-hardware-report.md) · [Guia técnico](XP241.md)

**Resultado:** evidência positiva de funcionamento chipless em uma única impressora XP-241 brasileira; classificação experimental. Não é uma garantia de instalação, recuperação ou compatibilidade com outras unidades.

## Identidade e verificações offline

- Pacote oficial: FWF732TL, versão 20.26.MF22QA.FY16; RCX SHA-256 `142f6a5e60405dcce8689c793225d65c23d248a05fa2de1fdd78e2fed6b869b1`.
- Saída RCX: 9.527.587 bytes, SHA-256 `89c57db4f35023892102857379aacc17f2b61be1d0244a3991c4fb90b85060f0`.
- EFU experimental (ambiente testado): SHA-256 `8d7e1146d226b5a4611eb4404dd448cabaf7d4d226ea468e2f1f4cfd4fee06aa`.
- Verificações independentes de estrutura e componentes aprovadas. Bootloader de 64 KiB excluído. Resultado reproduzido localmente pelo proprietário. Emulação virtual, não simulação física completa.

## Cronologia observada

1. Antes: bloqueio associado à indicação de falta de tinta preta.
2. Primeira tentativa de atualização via USB: o instalador declarou nova versão ZZ99Z9 e acusou falha aos 99%. A impressora puxou e ejetou folhas em branco com marcas.
3. Segunda tentativa: o instalador parou aos 28%. USB normal (04b8:1116) reconhecido e Web Config acessível. O proprietário desconectou o USB durante essa tentativa. **Não reproduza essa interrupção como procedimento.**
4. Após a tentativa, uma impressão foi aceita, inicialmente sem texto visível. A verificação dos jatos produziu ciano e amarelo; preto e magenta não foram observados.
5. Durante a transição/manutenção, o Status Monitor indicou os quatro cartuchos desconhecidos, e a impressora ocupada. Dados como tipo de tinta e data estavam desconhecidos.
6. Após desligar e religar normalmente, apenas a luz verde fixa permaneceu acesa. Status Monitor mostrou Pronta e os quatro indicadores cheios, apesar de o proprietário ter informado falta ou nível muito baixo de preto.
7. Um documento que fora enviado anteriormente saiu com aparência preta. Não há confirmação de que utilizou somente o canal preto (pode ser preto composto).
8. Web Config continuou indicando MF22QA mesmo após reinício e atualização manual da tela.

## Interpretação

O manifesto do pacote experimental contém ZZ99Z9, mas a imagem conserva referências internas à versão MF22QA. O número exibido no Web Config não é uma forma isolada de distinguir os firmwares. O projeto original relata fenômeno semelhante de espera pela versão durante a atualização da XP-247. Uma causa comum é plausível, não comprovada.

O comportamento após reinício e as impressões observadas são compatíveis com a alteração dos controles de tinta, mas não estabelecem leitura integral da flash, execução diretamente observada do hook, funcionamento sem chip físico, impressão completa CMYK, uso prolongado ou bulk ink.

## Limitações e segurança

Não foi testada a recuperação oficial da XP-241, e a rotina de gravação não foi validada de ponta a ponta. Não repetir a instalação somente para verificar o percentual. Manter tinta física adequada antes de novas impressões. A indicação de nível passa a ser não confiável. Nenhum firmware ou identificador privado é publicado.
