# MakerWorld to Anycubic

**[Instalar pela Chrome Web Store / Install from the Chrome Web Store](https://chromewebstore.google.com/detail/makerworld-to-anycubic-ko/jmnknoldhaoolkgnmjmdfjifdbpkielh)**

Extensão para Chrome (e outros navegadores Chromium) que converte os perfis de
impressão do **MakerWorld** e projetos do **Bambu Studio** em projetos nativos do
**Anycubic Slicer Next** para impressoras **Anycubic**: **Kobra X, Kobra 4, Kobra S1, Kobra S1 Max, Kobra 3, Kobra 3 Max e Kobra 3 Max V2**.

> Esta é a continuação da **MakerWorld to Anycubic Kobra X**: a partir da versão 2.0.0 a mesma
> extensão atende vários modelos da marca. Quem já tinha instalado continua com
> o modelo de antes (Kobra X) e só ganha a lista para trocar.

No MakerWorld aparece um botão com o nome da impressora (por exemplo
**Anycubic Kobra S1 ▾**) logo abaixo dos filtros "Todas as impressoras" e "Cores de
impressão". Clique nele, **escolha o seu modelo** na lista, e o botão de download
vira **Converter para Anycubic Kobra S1**. Um clique baixa o arquivo `-KobraS1.3mf`, pronto
para abrir no Anycubic Slicer Next. A escolha fica salva.

> Derivada da [MakerWorld to Snapmaker U1](https://github.com/Dragon2203/makerworld-to-snapmaker-u1)
> (Dragon2203, gwmeek, thadius83). Gratuito e sem fins comerciais.

## O que a conversão faz

| Parte do projeto | O que acontece |
| --- | --- |
| Peças, pintura de cores, placas, objetos, modificadores, ajustes por objeto | Copiados como estão |
| Texto 3D criado pelo autor no Bambu Studio | Continua igual e abre na ferramenta de texto do Anycubic Slicer Next para editar |
| Impressora | O modelo escolhido, com o mesmo bico do projeto quando o modelo tem esse bico (senão 0.4) |
| Perfil de processo | Perfil Standard do modelo com a altura de camada mais próxima da do autor |
| Ajustes do autor (qualidade, paredes, preenchimento, suporte, topo/fundo, velocidades, costura…) | Aplicados por cima do perfil de fábrica |
| Temperaturas, ventoinhas, retração, torre de purga, acelerações | **Ficam de fábrica do modelo** (são calibrados para a máquina) |
| Filamentos | Cor do autor + perfil do mesmo material (PLA, PLA Silk, PETG, TPU…) |
| Volumes de purga entre cores | Os do autor |
| Mesa diferente (A1 mini, H2D, H2S…) | Cada placa é levada para a mesa do modelo escolhido |
| G-code já fatiado para a Bambu | Removido |

O arquivo gerado tem a mesma estrutura de um projeto salvo pelo próprio
Anycubic Slicer Next, inclusive a lista de ajustes alterados
(`different_settings_to_system`).

Tudo roda **no seu navegador**: nenhum arquivo é enviado para servidor nenhum,
não precisa de conta nem de programa extra.

## Instalação

O jeito mais fácil é pela [Chrome Web Store](https://chromewebstore.google.com/detail/makerworld-to-anycubic-ko/jmnknoldhaoolkgnmjmdfjifdbpkielh): um clique em
**Usar no Chrome** e as atualizações chegam sozinhas.

Manual (para testar uma versão antes da loja):

1. Baixe o `.zip` da [última versão](https://github.com/Dilermas/makerworld-to-anycubic-kobra-x/releases/latest) e descompacte.
2. No Chrome, abra `chrome://extensions` e ligue **Modo do desenvolvedor**.
3. Clique em **Carregar sem compactação** e escolha a pasta que tem o `manifest.json`.

Convive com as outras extensões "MakerWorld to …" na mesma página: ligar o
botão de uma desliga o das outras.

## Como usar

### Direto no MakerWorld

1. Entre na sua conta do MakerWorld e abra um modelo.
2. Em **Arquivos de impressão**, clique no botão **Anycubic … ▾** e escolha o
   modelo da sua impressora (só na primeira vez; para trocar, clique de novo).
3. Escolha o perfil de impressão que quer converter.
4. Clique em **Converter para …** (o botão mostra o modelo escolhido).
5. O arquivo convertido vai para a pasta Downloads.
6. Abra no Anycubic Slicer Next, troque os filamentos pelos seus e fatie.

O modelo também pode ser trocado clicando no ícone da extensão na barra do
navegador. Em **Mais opções** ficam o bico, o perfil de impressão e a conversão
de um `.3mf` que já está no computador.

## Avisos que podem aparecer

- **Mais de 4 cores:** um ACE tem 4 entradas.
- **Temperaturas incompatíveis:** o fatiador recusa misturar materiais de
  temperaturas muito diferentes; troque os filamentos pelos que vai usar.
- **Mesa de origem maior que a do modelo:** confira se as peças cabem.

Sempre confira o projeto no Anycubic Slicer Next antes de imprimir.

## Para quem quer mexer no código

```
manifest.json            extensão (Chrome/Edge/Brave)
content.js, injected.js  integração com o MakerWorld (herdado do U1)
converter.js             etapas, diagnóstico e erros
kx_engine.js             motor de conversão (sem DOM; roda no navegador e no Node)
mw_text.js               texto 3D do Bambu Studio -> texto editável no fatiador
kx_settings.js           configurações padrão e a lista de modelos (KX_BRAND)
options.*, popup.*       configurações, escolha do modelo e conversão local
assets/kx/<família>/     perfis de fábrica de cada família de modelos, no formato de projeto do Anycubic Slicer Next
tools/                   regenera os perfis e os ícones usando o Anycubic Slicer Next instalado
tests/convert.cjs        converte um 3MF pela linha de comando (Node)
```

Converter um arquivo no terminal:

```bash
node tests/convert.cjs "/caminho/modelo.3mf" --modelo "Anycubic Kobra 4"
```

Quando o Anycubic Slicer Next for atualizado, regenere os perfis:

```bash
python3 tools/gerar_perfis.py --todos
```

## Testes

Conferida com 83 projetos reais (Bambu A1, A1 mini, P1S, P2S, X1C, X2D, H2C,
H2D e H2S, Anycubic, FlashForge, Creality e Prusa; de 1 a 32 cores; bicos 0.4 e
0.6; PLA, PETG, ABS e fibra de carbono). Todos converteram para os sete
modelos. Fatiaram no Anycubic Slicer Next 2.0.0.7:

| Modelo | Fatiaram | Observação |
| --- | --- | --- |
| Kobra X | 79 de 83 | |
| Kobra 4 | 79 de 83 | |
| Kobra S1 Max | 79 de 83 | |
| Kobra 3 Max | 79 de 83 | |
| Kobra 3 Max V2 | 79 de 83 | |
| Kobra 3 | 72 de 83 | 7 têm peças maiores que a mesa de 255 × 255 mm ou perto demais da borda |
| Kobra S1 | 70 de 83 | 9 têm peças maiores que a mesa de 250 × 250 mm |

Os 4 que não fatiam em nenhum modelo têm problema no projeto de origem (mistura
de materiais de temperaturas diferentes e falhas da linha de comando do
fatiador).

Na Kobra X e na Kobra 4 o arquivo convertido é idêntico ao das versões
anteriores (1.1.0 e 1.0.0) em 82 dos 83 projetos; o que mudou é a correção de um
ajuste de suporte em árvore. A Kobra 3 V2 ficou de fora por um defeito no
perfil de fábrica dela.

Só a Kobra X foi testada em impressão de verdade; nos outros modelos, se algo
sair estranho, abra uma issue com o link do modelo.

Perfis gerados com o Anycubic Slicer Next 2.0.0.7 (perfis 1.3.2611.15).

Licenças: MIT (`LICENSE`) e PolyForm Noncommercial para as partes derivadas
(`LICENSE-POLYFORM`). Veja `THIRD_PARTY_NOTICES.md`.
