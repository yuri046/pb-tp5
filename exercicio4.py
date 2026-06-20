from scapy.all import ARP, Ether, srp, sniff, scapy
from collections import defaultdict

def scan_rede(rede):
    """
    Descobre dispositivos ativos na rede.
    Exemplo:
    scan_rede("192.168.1.0/24")
    """

    print(f"\nEscaneando {rede}...\n")

    arp_request = ARP(pdst=rede)
    broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")

    pacote = broadcast / arp_request

    respostas = srp(pacote, timeout=2, verbose=False)[0]

    tabela = {}

    print("IP\t\t\tMAC")
    print("-" * 50)

    for enviado, recebido in respostas:
        tabela[recebido.psrc] = recebido.hwsrc
        print(f"{recebido.psrc}\t\t{recebido.hwsrc}")

    return tabela


class DetectorARP:

    def __init__(self, tabela_verdade, gateway_ip):
        self.tabela = tabela_verdade
        self.gateway_ip = gateway_ip

        self.gateway_mac = tabela_verdade.get(gateway_ip)

        self.mac_para_ips = defaultdict(set)

        print("\n==============================")
        print("TABELA DE REFERÊNCIA")
        print("==============================")

        for ip, mac in self.tabela.items():
            print(f"{ip} -> {mac}")

        print("\nGateway:", gateway_ip)
        print("MAC legítimo:", self.gateway_mac)
        print()

    def analisar(self, pacote):

        if not pacote.haslayer(ARP):
            return

        arp = pacote[ARP]

        if arp.op != 2:
            return

        ip = arp.psrc
        mac = arp.hwsrc

        self.mac_para_ips[mac].add(ip)

        if ip == self.gateway_ip:

            if self.gateway_mac and mac.lower() != self.gateway_mac.lower():

                print("\n[ALERTA CRÍTICO]")
                print("Possível ARP Spoofing detectado!")
                print(f"Gateway IP : {ip}")
                print(f"MAC Esperado: {self.gateway_mac}")
                print(f"MAC Recebido: {mac}")

        if len(self.mac_para_ips[mac]) > 1:

            print("\n[ALERTA]")
            print("Mesmo MAC respondendo por múltiplos IPs")
            print("MAC:", mac)
            print("IPs:", ", ".join(sorted(self.mac_para_ips[mac])))


if __name__ == "__main__":

    ip = scapy.get_if_addr(scapy.conf.iface)
    REDE = ip.rsplit(".", 1)[0] + ".0/24"

    tabela = scan_rede(REDE)
    gateway_ip = scapy.conf.route.route("0.0.0.0")[2]
    detector = DetectorARP(tabela, gateway_ip)

    print("\nMonitorando tráfego ARP...\n")

    sniff(
        filter="arp",
        prn=detector.analisar,
        store=False
    )