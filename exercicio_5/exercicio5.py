import dns.resolver
import nmap
import socket
import json
from datetime import datetime

def resolver_ip(host):
    try:
        return socket.gethostbyname(host)
    except:
        return None


def executar_dns(alvo, wordlist):
    print("\n[+] Executando ENUMERAÇÃO DNS (dnspython)...")

    resultado = {
        "registros": {},
        "subdominios": []
    }

    tipos = ["A", "AAAA", "MX", "TXT", "NS"]

    for tipo in tipos:
        try:
            respostas = dns.resolver.resolve(alvo, tipo)
            resultado["registros"][tipo] = [str(r) for r in respostas]
        except Exception as e:
            resultado["registros"][tipo] = f"erro: {str(e)}"

    print("[+] Executando brute force de subdomínios...")

    try:
        with open(wordlist, "r", encoding="utf-8", errors="ignore") as f:
            palavras = f.read().splitlines()

        for sub in palavras[:200]:  
            host = f"{sub}.{alvo}"

            try:
                ip = dns.resolver.resolve(host, "A")
                resultado["subdominios"].append({
                    "host": host,
                    "ip": str(ip[0])
                })
            except:
                pass

    except Exception as e:
        print(f"[ERRO WORDLIST]: {e}")

    return resultado

def executar_nmap(alvos):
    print("\n[+] Executando Nmap...")

    scanner = nmap.PortScanner()
    resultados = {}

    for host in alvos:
        try:
            scanner.scan(host, arguments="-Pn -F -sV --script=vuln")

            if host not in scanner.all_hosts():
                continue

            resultados[host] = {
                "estado": scanner[host].state(),
                "portas": []
            }

            for proto in scanner[host].all_protocols():
                for porta in scanner[host][proto]:
                    info = scanner[host][proto][porta]

                    resultados[host]["portas"].append({
                        "porta": porta,
                        "protocolo": proto,
                        "estado": info.get("state"),
                        "servico": info.get("product", ""),
                        "versao": info.get("version", ""),
                        "script": info.get("script", {})
                    })

        except Exception as e:
            print(f"[ERRO NMAP {host}] {e}")

    return resultados

def gerar_relatorio(alvo, dns_data, nmap_data):
    relatorio = {
        "data": str(datetime.now()),
        "alvo": alvo,
        "dns": dns_data,
        "nmap": nmap_data
    }

    with open("relatorio_recon.json", "w", encoding="utf-8") as f:
        json.dump(relatorio, f, indent=4, ensure_ascii=False)

    print("\n" + "=" * 50)
    print(" RELATÓRIO AUTOMATIZADO DE SUPERFÍCIE DE ATAQUE")
    print("=" * 50)

    print(f"\n[+] Alvo analisado: {alvo}")

    print("\n[1] RESULTADOS DNS")

    for tipo, valores in dns_data["registros"].items():
        print(f"\n{tipo}:")
        if isinstance(valores, list):
            for v in valores:
                print(" -", v)
        else:
            print(" -", valores)

    print("\nSubdomínios encontrados:")

    for sub in dns_data["subdominios"]:
        print(f" * {sub['host']} [IP: {sub['ip']}]")

    print("\n[2] RESULTADOS NMAP")

    for host, data in nmap_data.items():
        print("\n-----------------------------")
        print(f"Hospedeiro: {host}")
        print("-----------------------------")

        for p in data["portas"]:
            print(
                f"Porta: {p['porta']}/{p['protocolo'].upper()} "
                f"-> {p['estado']} | {p['servico']} {p['versao']}"
            )

            if p["script"]:
                for k, v in p["script"].items():
                    print(f"  ↳ NSE {k}: {str(v)[:120]}")

    print("\n[+] Arquivo salvo: relatorio_recon.json")

def main():
    alvo = input("Domínio alvo: ").strip()
    wordlist = input("Wordlist: ").strip()

    dns_data = executar_dns(alvo, wordlist)

    hosts = []

    ip = resolver_ip(alvo)
    if ip:
        hosts.append(ip)

    for s in dns_data["subdominios"]:
        if s["ip"]:
            hosts.append(s["ip"])

    hosts = list(set(hosts))

    nmap_data = executar_nmap(hosts)

    gerar_relatorio(alvo, dns_data, nmap_data)


if __name__ == "__main__":
    main()