# Modelos do plano, do guia e da revisão

Os três arquivos ficam em `docs/avaliacao/<interface>/`, com o nome
da pasta da interface em `interfaces-graficas/` (`reserva-de-passagem`,
`placar-ao-vivo`), versionados, cada um no seu commit (SKILL.md, regra
5; a interface fora da análise fica em `tmp/`, regra 6). Como toda
nota de `docs/`, cada um diz o tipo na primeira linha depois do
título, e abre com a interface, o sha de `interfaces-graficas/` lido e
a data. Markdown que se lê no celular: títulos curtos, listas, trechos
de até umas 8 linhas.

## plano.md

```markdown
# Plano: <Interface>

Plano da avaliação pelas DCs, escrito pelo agente (skill
`avaliacao-pelas-dcs`).

Commit lido: <sha> (<data>). Atividades: a procura, a compreensão
exploratória e a modificação (Blackwell e Green 2003, tabela 5.1, p.
113), as três no código pronto (ADR 0029). Corte (ADR 0029): <vale,
sem o Solid por atribuição | não vale>.

## Implementações
- <Tecnologia> (<orquestração> × <propagação>): <arquivos da notação>.
  Fora: <domínio, estilo, testes, configuração>. Linhas: <n> (<script ou
  provisório>).
- ...

Contrato de responsabilidades (ADR 0048):
`interfaces-graficas/openspec/specs/<interface>/contrato.md`.
Declarado: <cada diferença da seção "Declarado", com a tecnologia | a
interface não tem a seção>.

Perfil ou critério da adequação à atividade: na modificação, a fig. 19
de Green e Blackwell 1998, p. 42, com Blackwell e Green 2003, p. 118,
e a viscosidade só na face de repetição (ADR 0050); na procura e na
compreensão, o critério do trabalho, nas dependências ocultas, na
visibilidade e na expressividade de papel.

## Perguntas de leitura
Fixadas antes da leitura; não mudam depois de ver o código.

1. <exigência de coordenação>: onde cada tecnologia escreve <...>?
   - DC 6 (Courtney 2003, p. 119, adaptadas): o que <evento> faz a
     <estado>? Que partes alteram <estado>? Como <parte> afeta
     <outra parte>?
2. ...

## Viscosidade (ADR 0050)
- Decisão contada: <o que conta como uma mesma decisão nesta
  interface, a mesma em todas as implementações dela (decisão do autor
  de 07/12/2026; SKILL.md, passo 1, item 3)>.
- Padrão do ast-grep: <o padrão, fixado antes da leitura, quando a
  decisão é uma forma do código (decisão do autor de 07/12/2026;
  SKILL.md, passo 1, item 3) | a decisão não é uma forma do código:
  <como se conta>>.

## Comparações
- Células (ADR 0021): <tecnologia> (<orquestração> × <propagação>), ...
- Passos do núcleo (ADR 0013): <WC → Lit | Lit → React | React →
  Solid, que sai com o corte>, nas quatro interfaces; na Reserva de
  Passagem e no Placar ao Vivo (ADR 0029), também <React → React com
  useReducer | React com useReducer → React com RxJS | Solid → Solid com
  mensagem | Solid com mensagem → Solid com RxJS | React com RxJS →
  React com derivados no RxJS>, com o modo que cada passo muda nesta
  interface e o que ele muda além dele. O passo diz como a coluna nova
  se construiu; a leitura é da coluna inteira.
- Leituras sem código novo, na Reserva de Passagem e no Placar ao
  Vivo: o React com useReducer contra o Solid com mensagem, e o React
  com RxJS contra o Solid com RxJS, com as listagens lado a lado.
```

## guia.md

Uma seção por DC, na ordem da `references/dcs.md`, agrupada por sinal
(13/10/2026), com subseções e blocos de várias linhas (14/10/2026) e na
ordem e na largura da revisão de design de 14/10/2026 (SKILL.md, passo
2). Nenhuma frase de juízo.

~~~markdown
# Guia de leitura: <Interface>

DCs: [1](#1-nível-de-abstração) · [2](#2-proximidade-de-descrição) ·
… · [14](#14-provisoriedade)

Guia de leitura do agente, entregue antes da leitura do autor (skill
`avaliacao-pelas-dcs`). Commit lido: <sha>. Guia factual, sem
conclusão: as perguntas são para o autor responder ao ditar.
Atividades: a procura, a compreensão exploratória e a modificação, no
código pronto. Objeto: a listagem inteira de cada implementação<, e as
duas leituras sem código novo, com as listagens lado a lado, na
Reserva de Passagem e no Placar ao Vivo>.

Arquivos, a partir de `interfaces-graficas/<interface>/nucleo/`:
- `WC.ts` = `web-component/src/main.ts`
- `React.tsx` = `react/src/main.tsx`
- `ReactReducer.tsx` = `react-reducer/src/main.tsx`
- ...

(As cinco colunas novas, como o `ReactReducer.tsx`, só na Reserva de
Passagem e no Placar ao Vivo.)

## Como cada tecnologia escreve a coordenação
<só nas tecnologias pouco familiares, de três a cinco linhas cada>

## 1. Nível de abstração

Pergunta da DC: <da ficha, numa linha>.

### DC 1 · Para ditar
- **Pergunta:** <presa aos blocos abaixo, sem resposta embutida>
- **Armadilha:** <da ficha>

### <O sinal, em poucas palavras>: <Tecnologias>

```<linguagem>
// <nome curto do arquivo>
<n> <linha, em até 41 colunas com o número>
⋮
<m> <linha que completa o ponto>
      <continuação quebrada, sem número>
```

O que faz: <mecanismo, verificável; balde: orquestração | propagação |
montagem da tela | modelo de componente; fonte: código | documentação,
<endereço>, <data> | a conferir: <o que falta, onde vai aparecer>>.

### <Lista que é o sinal da DC>: <as quatro>
- <Tecnologia>: <contagem ou fato> (`<arquivo>` l. <n>).

### DC 1 · Também
- <Tecnologia>: <ponto menor> (`<arquivo>` l. <n>, `<trecho em linha>`).

(Se nada: "Nenhum trecho achado. Procurou-se: <o quê>.")
~~~

Exemplo de subseção boa (Contador), com as linhas em até 41 colunas:

> ### O valor vai à tela: WC, em um lugar
>
> ```typescript
> // WC.ts
> 11 private contador = 0;
>  ⋮
> 25   this.renderizar();
> 26 }
>  ⋮
> 28 private tratarClique() {
> 29   this.contador = this.contador + 1;
> 30   this.renderizar();
> 31 }
>  ⋮
> 33 private renderizar() {
> 34   this.caixaDoValor.textContent =
>        String(this.contador);
> 35 }
> ```
>
> O que faz: uma atribuição põe o valor na tela (l. 34), no método
> `renderizar`, chamado ao abrir, no fim do `connectedCallback` (l. 25),
> e depois de cada clique (l. 30); o estado é o campo da classe (l. 11).
> Balde: propagação. Fonte: código. No React, o valor se escreve no JSX,
> em um lugar (`React.tsx`, l. 10).

Exemplos de frase que o guia não aceita:

> O Web Component chama a escrita na tela de dois lugares, o que o deixa
> mais viscoso que o Solid.

(Juízo, "mais viscoso", e conclui pelo autor.)

> `validar` não diz quem o chama.

(Embute a resposta da pergunta da dependência oculta; o fato que fica
é a contagem: "chamado em l. 81, 84, 92 e 101".)

## revisao.md

```markdown
# Revisão: <Interface>

Revisão do agente sobre a análise ditada pelo autor (skill
`avaliacao-pelas-dcs`).

Commit lido: <sha>. Texto revisado: `texto/<capítulo>.org`, linhas
<a-b>, no estado de <data e hora> (texto não aprovado, porta fechada).

## <DC>
1. [sinal escrito] l. <n> do .org: "<trecho do ditado>". <Observação
   ou pergunta>. Código: `<arquivo>:<linha>`. Fonte: <armadilha, autor,
   ano, página>.
2. [armadilha: <nome>] ...
3. [contradição] ...
4. [lacuna] ...
5. [camadas] ...
6. [termo] ...

(DC sem apontamento: "nada a apontar".)

## Origem das posições
- <DC>, <modelo de programação>, <exigência>: <posição | dividida
  (<interface>: <posição>; <interface>: <posição>)>, <com a marca
  montagem | modelo de componente, quando houver>; autor | autor,
  depois da revisão (apontamento <n>) | agente, aceito pelo autor.
```

A linha do commit do texto resume a lista: `Origem das posições: autor
em 12 de 14 DCs; autor depois da revisão em viscosidade (2) e
visibilidade (1)`.
