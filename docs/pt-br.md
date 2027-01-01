# SatoshiLab AI — visão geral

Laboratório de pesquisa offline para avaliar implementações equivalentes de SHA-256 e SHA256d. O MVP produz código a partir de um conjunto limitado de 48 combinações, rejeita implementações incorretas, compara o desempenho e exporta a melhor candidata e o relatório com medições reais.

Execute na raiz do projeto:

```bash
python -m unittest discover -s tests -v
python -m satoshilab.evolve --seed 42 --output results/meu-experimento
```

Não há serviços pagos, modelo externo, mineração, conexão à rede Bitcoin ou carteira. O projeto implementa evolução de código por seleção e mutação de parâmetros; AlphaEvolve e OpenEvolve são referências, não serviços integrados nesta versão. Uma melhoria local em Python não demonstra vantagem sobre ASIC, redução de consumo ou falha criptográfica. A energia não foi medida.

O relatório documenta o código escolhido, os resultados de validação, a velocidade de cada variante, o comparativo em uma amostra independente e as limitações. Veja [metodologia](methodology.md).
