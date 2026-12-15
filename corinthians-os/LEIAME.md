# Corinthians OS

Distro baseada no Debian 13 + XFCE, em português, fuso de Brasília.

## O que vem
- Central do Timão: placar (30 s durante jogos), alerta de gol, títulos, história e ídolos
- Comando `timao` no terminal
- 3 papéis de parede originais (listras, fiel, timao)
- Firefox, rede, tela de boas-vindas do terminal

## Gerar a ISO
**No Debian 13:** `sudo ./build.sh` (precisa de internet e uns 15 GB livres).

**Sem Linux:** suba esta pasta para um repositório no GitHub (incluindo `.github`),
abra Actions > Gerar ISO > Run workflow e baixe o artefato.

## Testar
Abra a ISO no VirtualBox (4 GB de RAM) ou grave num pendrive com balenaEtcher.
Usuário live: `fiel` (senha padrão do Debian live: `live`).

## Observações
- O placar usa uma API não oficial da ESPN, que pode mudar.
- O alerta de gol só funciona com a Central aberta.
- Projeto de torcedor, sem vínculo com o clube. Não inclui escudo nem mascote oficiais.
- Para usar outra imagem: `corinthians-wallpaper /caminho/da/imagem.jpg`
