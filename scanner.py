"""Scanner de portas TCP simples, usando apenas a biblioteca padrão."""

import argparse
import json
import socket
import sys
from concurrent.futures import ThreadPoolExecutor


def ler_portas(texto):
    """Converte '22,80,8000-8010' em uma lista ordenada de portas."""
    portas = set()
    for parte in texto.split(","):
        if "-" in parte:
            inicio, fim = parte.split("-")
            inicio, fim = int(inicio), int(fim)
        else:
            inicio = fim = int(parte)

        if inicio < 1 or fim > 65535 or inicio > fim:
            raise ValueError(f"faixa de portas inválida: {parte}")
        portas.update(range(inicio, fim + 1))
    return sorted(portas)


def nome_do_servico(porta):
    """Nome do serviço que costuma usar a porta (não confirma qual está rodando)."""
    try:
        return socket.getservbyport(porta, "tcp")
    except OSError:
        return "desconhecido"


def ler_banner(conexao):
    """Lê a mensagem inicial que alguns serviços enviam, como SSH e FTP."""
    try:
        dados = conexao.recv(1024)
    except OSError:
        return ""
    texto = dados.decode("utf-8", errors="replace").strip()
    # O banner vem de outra máquina: remove caracteres de controle do terminal.
    return "".join(c for c in texto if c.isprintable())


def testar_porta(ip, porta, timeout):
    """Tenta uma conexão TCP e devolve o estado da porta."""
    resultado = {"porta": porta, "servico": nome_do_servico(porta), "banner": ""}
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as conexao:
        conexao.settimeout(timeout)
        try:
            conexao.connect((ip, porta))
            resultado["estado"] = "aberta"
            resultado["banner"] = ler_banner(conexao)
        except ConnectionRefusedError:
            resultado["estado"] = "fechada"
        except OSError:
            # Sem resposta: pode haver um firewall descartando os pacotes.
            resultado["estado"] = "sem resposta"
    return resultado


def escanear(ip, portas, timeout=1.0, threads=50):
    """Testa várias portas ao mesmo tempo e mantém a ordem dos resultados."""
    with ThreadPoolExecutor(max_workers=threads) as executor:
        return list(executor.map(lambda p: testar_porta(ip, p, timeout), portas))


def mostrar(alvo, ip, resultados):
    abertas = [r for r in resultados if r["estado"] == "aberta"]
    fechadas = sum(r["estado"] == "fechada" for r in resultados)
    sem_resposta = sum(r["estado"] == "sem resposta" for r in resultados)

    print(f"Alvo: {alvo} ({ip})")
    if abertas:
        print(f"{'PORTA':<8}{'SERVIÇO':<16}BANNER")
        for r in abertas:
            print(f"{r['porta']:<8}{r['servico']:<16}{r['banner']}")
    print(f"Abertas: {len(abertas)} | Fechadas: {fechadas} | Sem resposta: {sem_resposta}")


def main():
    parser = argparse.ArgumentParser(description="Scanner de portas TCP")
    parser.add_argument("alvo", help="IP ou nome da máquina")
    parser.add_argument("-p", "--portas", default="1-1024", help="ex.: 22,80,8000-8010")
    parser.add_argument("-t", "--timeout", type=float, default=1.0, help="segundos por porta")
    parser.add_argument("--threads", type=int, default=50, help="conexões simultâneas")
    parser.add_argument("--json", metavar="ARQUIVO", help="salva o resultado em JSON")
    args = parser.parse_args()

    if args.timeout <= 0 or args.threads < 1:
        parser.error("timeout e threads devem ser maiores que zero")
    try:
        portas = ler_portas(args.portas)
    except ValueError:
        parser.error("portas inválidas. Use, por exemplo, 22,80 ou 1-1024")
    try:
        ip = socket.gethostbyname(args.alvo)
    except OSError:
        sys.exit(f"Não foi possível encontrar o endereço de {args.alvo}")

    resultados = escanear(ip, portas, args.timeout, args.threads)
    mostrar(args.alvo, ip, resultados)

    if args.json:
        with open(args.json, "w", encoding="utf-8") as arquivo:
            json.dump({"alvo": args.alvo, "ip": ip, "resultados": resultados},
                      arquivo, indent=2, ensure_ascii=False)
        print(f"Resultado salvo em {args.json}")


if __name__ == "__main__":
    main()
