class MaxHeap:
    def __init__(self):
        self.heap = []

    def inserir(self, value):
        self.heap.append(value)
        self._subir(len(self.heap) - 1)

    def remover(self):
        if len(self.heap) == 0:
            return None

        if len(self.heap) == 1:
            return self.heap.pop()

        root = self.heap[0]

        self.heap[0] = self.heap.pop()
        self._descer(0)

        return root

    def _subir(self, index):
        pai = (index - 1) // 2

        while index > 0 and self.heap[index] > self.heap[pai]:
            self.heap[index], self.heap[pai] = (
                self.heap[pai],
                self.heap[index]
            )

            index = pai
            pai = (index - 1) // 2

    def _descer(self, index):
        tamanho = len(self.heap)

        while True:
            maior = index

            esquerda = 2 * index + 1
            direita = 2 * index + 2

            if (
                esquerda < tamanho and
                self.heap[esquerda] > self.heap[maior]
            ):
                maior = esquerda

            if (
                direita < tamanho and
                self.heap[direita] > self.heap[maior]
            ):
                maior = direita

            if maior == index:
                break

            self.heap[index], self.heap[maior] = (
                self.heap[maior],
                self.heap[index]
            )

            index = maior

VMS_SOLICITADAS = [
 48, 12, 35, 22, 17, 65, 8, 42, 53, 29,
 14, 38, 47, 19, 25, 61, 33, 9, 55, 23,
 44, 16, 50, 31, 11, 28, 58, 41, 13, 37,
 62, 21, 45, 18, 26, 52, 34, 7, 49, 20,
 39, 15, 57, 32, 12, 27, 54, 43, 10, 36,
 60, 24, 46, 16, 22, 51, 30, 8, 40, 25
]

def novo_servidor():
    return {}
def nex_fit(vms:list):
    servidores = []

    for vm in vms:
        if len(servidores) == 0:
            servidores.append({'vms':[vm], 'tamanho':vm})
            continue

        if (servidores[-1]['tamanho'] + vm) > 100:
            servidores.append({'vms':[vm], 'tamanho':vm})
            continue

        servidores[-1]['vms'].append(vm)
        servidores[-1]['tamanho'] += vm
    
    print('[Heurística Next-Fit]')
    print(f'- Servidores utilizados: {len(servidores)} servidores')
    print(f'- Exemplo de ocupação do Servidor 1: {servidores[0]['vms']} (Total: {servidores[0]['tamanho']}/100 GB)')

    return len(servidores)


def first_fit(vms:list, num_servidores:int):
    vms_decrescente = sorted(vms, reverse=True)

    servidores = [{'vms':[], 'tamanho':0} for i in range(num_servidores)]

    for vm in vms_decrescente:
        alocado = False

        for servidor in servidores:
            if (servidor["tamanho"] + vm) <= 100:
                servidor['vms'].append(vm)
                servidor['tamanho'] += vm
                alocado = True
                break
            
        if not alocado:
            servidores.append({'vms':[vm], "tamanho":vm})

    print('\n[Heurística First-Fit]')
    print(f'- Servidores utilizados: {len(servidores)} servidores')
    print(f'- Exemplo de ocupação do Servidor 1: {servidores[0]['vms']} (Total: {servidores[0]['tamanho']}/100 GB)')
    
    return len(servidores)

print("=== RESULTADO DA ALOCAÇÃO (HEURÍSTICAS) ===")
x = nex_fit(VMS_SOLICITADAS)
y = first_fit(VMS_SOLICITADAS, 3)
print(f'\nConclusão: A heurística First-Fit Decreasing economizou ({x - y}) servidores em relação à Next-Fit.')