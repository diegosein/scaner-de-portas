# Scanner de portas

Scanner de portas TCP em Python, feito para estudar redes, sockets e concorrência. Usa apenas a biblioteca padrão.

## O que faz

- Testa uma lista ou faixa de portas em paralelo
- Separa portas abertas, fechadas e sem resposta
- Lê o banner de serviços que se identificam ao conectar, como SSH e FTP
- Salva o resultado em JSON

## Como usar

Requer Python 3.10 ou mais novo.

```bash
python scanner.py 127.0.0.1 -p 2220-2225,8000 --json resultado.json
```

Saída com dois serviços de teste rodando na própria máquina:

```text
Alvo: 127.0.0.1 (127.0.0.1)
PORTA   SERVIÇO         BANNER
2222    desconhecido    SSH-2.0-OpenSSH_9.6
8000    desconhecido    
Abertas: 2 | Fechadas: 5 | Sem resposta: 0
Resultado salvo em resultado.json
```

Veja todas as opções com `python scanner.py --help`.

## Como funciona

O programa tenta completar uma conexão TCP com cada porta:

| Resposta | Estado |
|---|---|
| Conexão aceita | aberta |
| Conexão recusada | fechada |
| Tempo esgotado ou outro erro de rede | sem resposta (pode haver um firewall) |

As conexões passam a maior parte do tempo esperando a rede. Por isso, usar threads acelera o processo.

## Testes

```bash
python -m unittest
```

## Limitações

- Só IPv4 e TCP
- O nome do serviço é o usual da porta, não uma identificação do que está rodando
- Serviços como HTTP não enviam banner sem receber uma requisição antes

## Uso responsável

Use somente em máquinas suas, em laboratórios ou com autorização de quem administra a rede.
