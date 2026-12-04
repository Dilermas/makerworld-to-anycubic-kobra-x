# MakerWorld to Anycubic Kobra X

**[Instalar pela Chrome Web Store / Install from the Chrome Web Store](https://chromewebstore.google.com/detail/makerworld-to-anycubic-ko/jmnknoldhaoolkgnmjmdfjifdbpkielh)**

Extensão para Chrome (e outros navegadores Chromium) que converte os perfis de
impressão do **MakerWorld** e projetos do **Bambu Studio** em projetos nativos do
**Anycubic Slicer Next** para a **Anycubic Kobra X**.

No MakerWorld aparece um botão **Kobra X** logo abaixo dos filtros "Todas as
impressoras" e "Cores de impressão". Ao ligá-lo, o botão de download vira
**Converter para Kobra X**. Um clique baixa o arquivo `-KobraX.3mf`, pronto para
abrir no Anycubic Slicer Next.

> Fork da extensão **MakerWorld to FlashForge C5**, que por sua vez é um fork da
> [MakerWorld to Snapmaker U1](https://github.com/Dragon2203/makerworld-to-snapmaker-u1)
> (Dragon2203, gwmeek, thadius83). Gratuito e sem fins comerciais.

## O que a conversão faz

| Parte do projeto | O que acontece |
| --- | --- |
| Peças, pintura de cores, placas, objetos, modificadores, ajustes por objeto | Copiados como estão |
| Impressora | Kobra X (bico 0.25 / 0.4 / 0.6 / 0.8, igual ao do projeto) |
| Perfil de processo | Perfil Standard da Kobra X com a altura de camada mais próxima da do autor |
| Ajustes do autor (qualidade, paredes, preenchimento, suporte, topo/fundo, velocidades, costura…) | Aplicados por cima do perfil da Kobra X |
| Temperaturas, ventoinhas, retração, torre de purga, acelerações | **Ficam de fábrica da Kobra X** (são calibrados para a máquina) |
| Filamentos | Cor do autor + perfil Anycubic do mesmo material (PLA, PLA Silk, PLA Matte, PETG, TPU…) |
| Volumes de purga entre cores | Os do autor |
| Mesa diferente (A1 mini, H2D, H2S…) | Cada placa é levada para a mesa de 260 × 260 mm |
| G-code já fatiado para a Bambu | Removido |

O arquivo gerado tem a mesma estrutura de um projeto salvo pelo próprio
Anycubic Slicer Next, inclusive a lista de ajustes alterados
(`different_settings_to_system`). É ela que faz o fatiador mostrar os ajustes
do autor como alterações em cima do perfil da Kobra X.

Tudo roda **no seu navegador**: nenhum arquivo é enviado para servidor nenhum,
não precisa de conta nem de programa extra.

## Instalação

O jeito mais fácil é pela [Chrome Web Store](https://chromewebstore.google.com/detail/makerworld-to-anycubic-ko/jmnknoldhaoolkgnmjmdfjifdbpkielh): um clique em
**Usar no Chrome** e as atualizações chegam sozinhas.

### Modo desenvolvedor (a partir do código)

1. Deixe esta pasta num lugar que não vai apagar.
2. No Chrome, abra `chrome://extensions`.
3. Ligue **Modo do desenvolvedor** (canto superior direito).
4. Clique em **Carregar sem compactação** e escolha esta pasta (a que tem o
   `manifest.json`).
5. Fixe o ícone **KX** na barra.

Convive com as extensões do Snapmaker U1 e da FlashForge C5 na mesma página:
ligar o botão de uma desliga o das outras.

## Como usar

### Direto no MakerWorld

1. Entre na sua conta do MakerWorld e abra um modelo.
2. Em **Arquivos de impressão**, clique no botão **Kobra X**.
3. Escolha o perfil de impressão que quer converter.
4. Clique em **Converter para Kobra X**.
5. O arquivo `nome-do-perfil-KobraX.3mf` vai para a pasta Downloads.
6. Abra no Anycubic Slicer Next, troque os filamentos pelos seus e fatie.

### Arquivo que já está no computador

1. Clique no ícone **KX** da extensão.
2. Em **Converter um 3MF que já está no computador**, arraste o `.3mf`.
3. O convertido vai para Downloads e a página mostra o relatório (perfil
   escolhido, filamentos, ajustes do autor aplicados, avisos).

## Avisos que podem aparecer

- **Mais de 4 cores:** um ACE tem 4 entradas.
- **Temperaturas incompatíveis:** o fatiador recusa misturar materiais de
  temperaturas muito diferentes; troque os filamentos pelos que vai usar.
- **Mesa de origem maior que a da Kobra X:** confira se as peças cabem.

Sempre confira o projeto no Anycubic Slicer Next antes de imprimir.

## Para quem quer mexer no código

```
manifest.json            extensão (Chrome/Edge/Brave)
content.js, injected.js  integração com o MakerWorld (herdado do U1)
converter.js             etapas, diagnóstico e erros
kx_engine.js             motor de conversão (sem DOM; roda no navegador e no Node)
kx_settings.js           configurações padrão
options.*                página de configurações e conversão local
assets/kx/               o que o Anycubic Slicer Next grava num projeto novo da Kobra X
tools/gerar_perfis.py    regenera assets/kx usando o Anycubic Slicer Next instalado
tests/convert.cjs        converte um 3MF pela linha de comando (Node)
```

Converter um arquivo no terminal:

```bash
node tests/convert.cjs "/caminho/modelo.3mf"
```

Quando o Anycubic Slicer Next for atualizado, regenere os perfis:

```bash
python3 tools/gerar_perfis.py
```

Gerado e testado com o Anycubic Slicer Next 2.0.0.7 (perfis 1.3.2611.15).

Licenças: MIT (`LICENSE`) e PolyForm Noncommercial para as partes derivadas
(`LICENSE-POLYFORM`). Veja `THIRD_PARTY_NOTICES.md`.
