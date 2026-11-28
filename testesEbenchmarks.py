'''
----------------------------------------------------
BATERIA DE TESTES E BENCHMARKS (TASK 6)
----------------------------------------------------
1. Geração dos 4 tipos de grafos de teste (n = 40 nós).
2. Medição de tempo de execução (segundos) e pico de memória RAM (MB).
3. Validação do reuso do MEMO (Tabela de Transposição entre partidas).
4. Validação de Invalidação do CACHE (Limpeza do cache ao alterar o mapa).'''

import random
import time
import tracemalloc

import networkx as nx

# Integração com a clemente-v
# Tenta importar a função principal da IA e os dicionários globais de Cache.
# O bloco try/except garante que, se o arquivo 'estrategia.py' ainda não estiver no mesmo diretório, o código não quebra e ativa uma estratégia teste.
try:
    from estrategia import CACHE, MEMO, estrategia as estrategia_real
except ImportError:
    estrategia_real = None
    CACHE = {}
    MEMO = {}

# OBS: o numéro escolhido para a seed garante que os números "aleatórios" sejam sempre os mesmos em cada teste.

#-----------------------------------------------------------------------------------
# 1. FUNÇÕES AUXILIARES E GERADORAS DE GRAFOS DE TESTE (N = 40)
#-----------------------------------------------------------------------------------


def inicializarGrafo (G, pesoMIN = 1, pesoMAX = 10, seed=42):
    # Garantir que todos os nós não tenham time ('time' = 0) e pesos aleatórios gerados.

    random.seed(seed)
    for v in G.nodes():
        G.nodes[v]["time"] = 0   # 0 = Livre, 1 = Jogador 1, 2 = Jogador 2
        G.nodes[v]["peso"] = random.randint(pesoMIN, pesoMAX)
    return G

def gerarGRAFO_anel (n = 40):
    '''Grafo ciclo(anel): cada nó possui exatamente 2 viinhos.

    Estrutura simples para gerar simetria e escolhas de longas distâncias.'''

    G = nx.cycle_graph(n) # Gerar um grafo em ciclo com n vértices.
    return inicializarGrafo(G) #Preenche os atributos (pesos e "time" = 0) e retorna o grafo.

def gerarGRAFO_grid (linhas = 5, colunas = 8):

    '''Grafo em grade (Grid 5x8 = 40 nós): Representa um mapa 2D estruturado.

    (*)Converte os rótulos de coordenadas (x,y) para inteiros (0 a 39).'''

    G = nx.grid_2d_graph(linhas, colunas)

    G = nx.convert_node_labels_to_integers(G)  # (*)

    return inicializarGrafo(G)  #Preenche os atributos (pesos e "time" = 0) e retorna o grafo.

def gerarGRAFO_arvore (n = 40, seed = 42):

    G = nx.random_labeled_tree(n, seed = seed) # Vai gerar um grafo de árvore aleatório com n nós.

    return inicializarGrafo(G)  #inicializa o grafo

def gerarGRAFO_denso (n = 40, p = 0.4, seed = 42):

    '''Grafo Denso (Erdös-Rényi com probabilidade 40% de arestas).

    Representa mapas altamente conectados, exigindo alto esforço do Minimax. Garante que o grafo final seja 100% conexo.'''

    G = nx.erdos_renyi_graph(n, p, seed = seed) # Vai gerar um gavo aleatório denso (com muitas conexões, com probabilidade p de arestas (40%))

    if not nx.is_connected(G): # Verifica se o grafo é desconexo
        maiorCOMP = max(nx.connected_components(G), key = len) # Se for desconexo, ele analisa o tamanho de cada componente conexo e escolhe o maior.
        G = G.subgraph(maiorCOMP).copy() # Extrai apenas o maior componente para ser o mapa.
        G = nx.convert_node_labels_to_integers(G) # Reenumera para que os nós sejam inteiros sequenciais contínuos novamente.

    return inicializarGrafo(G) # Inicializa o grafo denso preenchendo seus atributos.

#------------------------------------------------------------------
# 2. SISTEMA DE MEDIÇÃO DE PERFORMANCE (BENCHMARK)
#------------------------------------------------------------------

def benchmark_daJOGADA (funcao_estrategia, G):  # Mede o tempo de reposta e o pico de memória RAM ao executar a estratégia.

    '''
    - tracemalloc : Biblioteca nativa do Python para monitorar alocação de memória.
    - time.perf_counter() : Cronômetro de alta precisão (em frações de segundo).
    '''

    tracemalloc.start() # Iniciar a medição da memória

    tempoINICIO = time.perf_counter()  # 2. Iniciar o cronômetro

    vertice_escolhido = funcao_estrategia(G) # 3. Executar a jogada da estratégia passando o grafo teste

    tempoFIM = time.perf_counter() # 4. Parar o cronômetro

    _, picoBYTES = tracemalloc.get_traced_memory() # 5. Captura o consumo de memória atual e o pico de memória (para nós o único que importa será o pico - memoria atual vai para "_" que será descartado)
    tracemalloc.stop() # Encerra o rastreador

    tempoTOTAL = tempoFIM - tempoINICIO # Calculando a duração em segundos.
    picoMB = picoBYTES / (1024 ** 2) # Converte o pico de bytes para Megabytes.

    return vertice_escolhido, tempoTOTAL, picoMB

def estrategiaTESTE (G):
    '''
    Estratégia de contingência: escolhe o primeiro nó livre.
    '''

    for no in G.nodes():
        if G.nodes[no]["time"] == 0:
            return no
        return None

#---------------------------------------------------------------
# 3. VALIDAÇÃO DA REUTILIZAÇÃO DO MEMO (TABELA DE TRANSPOSIÇÃO)
#---------------------------------------------------------------

def validarREUTILIZACAO_memo(estrategia,  G, funcaoLIMPAR_memo = None): # Valida se o reuso da tabela MEMO reduz o tempo de resposta sem corromper a tomada de decisão.
    print("\nTESTE DE VALIDAÇÃO DA MEMORIZÇÃO (MEMO)\n")

    # 1. Execução partida 1.
    # Garante estado limpo antes do primeiro teste
    if funcaoLIMPAR_memo:
        funcaoLIMPAR_memo()

    p1_JOGADA, p1_TEMPO, p1_MEMORIA = benchmark_daJOGADA(estrategia, G)

    print("\nPartida 1 (MEMO inicial):")
    print(f"\nJogada: {p1_JOGADA} | Tempo: {p1_TEMPO:.6f}s | RAM: {p1_MEMORIA:.4f}MB")

    #2. execução partida 2 (reutilizando a MEMO acumulado da partida 1)
    p2_JOGADA, p2_TEMPO, p2_MEMORIA = benchmark_daJOGADA(estrategia, G)

    print("\nPartida 2 (Reusando MEMO):")
    print(f"Jogada: {p2_JOGADA} | Tempo: {p2_TEMPO:.6f}s | Memória: {p2_MEMORIA:.4f}MB")

    # 3. Execução de controle (MEMO limpo novamente para comparar jogadas)

    if funcaoLIMPAR_memo:
        funcaoLIMPAR_memo()

    jogadaCONTROLE, _, _ = benchmark_daJOGADA(estrategia, G)

    # 4. Verificar integridade e calculo de ganho de velocidade
    jogada_valida  = p2_JOGADA == jogadaCONTROLE

    tempoGANHO = (
        ((p1_TEMPO - p2_TEMPO) / p1_TEMPO) * 100 if p1_TEMPO > 0 else 0
    )

    print("\n RESULTADO DA VALIDAÇÃO:")

    if jogada_valida:
        print("\nSUCESSO: A jogada com MEMO reutilizado é 100% consistente!")
    else:
        print(f"\nERRO: Corrupção detectada. Jogada com MEMO ({p2_JOGADA}) != Controle ({jogadaCONTROLE})")

    print(f"\nGanho de velocidade no reuso: {tempoGANHO:.2f}% de redução de tempo ")

    return jogada_valida

#-------------------------------------------------------------------------------
# 4. VALIDAÇÃO DE INVALIDAÇÃO DO CACHE ESTÁTICO (MUDANÇA DE MAPA)
#-------------------------------------------------------------------------------

def comprovarINVALIDACAO_cache(estrategia, G_original, funcao_invalidarCACHE = None):
    # Comprova se o CACHE estático é limpo corretamente quando o mapa muda.

    print("\nTESTE DE INVALIDAÇÃO DE CACHE (Mudança de mapa)\n")

    # 1. Executar a estratégia no grafo original
    print("Executando no grafo original...\n")

    jogada_g1, _, _ = benchmark_daJOGADA(estrategia, G_original)

    print(f"Jogda no mapa 1: {jogada_g1}")

    # 2. Criar uma cópia modificada do grafo alterando o peso de um nó específico.
    grafoMODIFICADO = G_original.copy()
    noALVO = next(iter(grafoMODIFICADO.nodes()))  # Olha para os nós do gravo e utiliza um ponteiro para pegar o primeiro nó
    grafoMODIFICADO.nodes[noALVO]["peso"] += 1000 # Mudança grande de peso do nó

    # 3. Força a invalidação de cache para  a nova estrutura de mapa
    if funcao_invalidarCACHE:
        funcao_invalidarCACHE()

    # 4. Executar a estratégia no grafo modificado
    print("\nExecutando no grafo modificado (peso alterado)")

    jogada_g2, _, _ = benchmark_daJOGADA(estrategia, grafoMODIFICADO)

    print(f"\nJogada no mapa 2: {jogada_g2}")

    # 5. Validar segurança
    # Se o cache funcionou e foi invalidado, DEVE perceber a alteração e escolher o nó alterado (noALVO)

    cacheVALIDO = jogada_g2 == noALVO

    print("\nRESULTADO DA VALIDAÇÃO DO CACHE:")

    if cacheVALIDO:
        print(f"\n SUCESSO: O cache antigo foi invalidado. Mudança percebida e novo nó supervalorizado ({jogada_g2}).\n")

    else:
        print(f"ERRO DE INVALIDAÇÃO: A jogada antiga continuou retornando ({jogada_g2}), indicando que o cache não foi limpo.\n")

    return cacheVALIDO

#--------------------------------------------------------------------------
# 5. FLUXO PRINCIPAL DE EXECUÇÃO
#--------------------------------------------------------------------------


def executarTESTES():
    print("\nINICIANDO BENCHMARK\n")

    # Define se usará a clemente-v ou a estratégia de contingência
    estrategia_ativa = ( estrategia_real if estrategia_real is not None else estrategiaTESTE )
    funcaoLIMPAR_memo = MEMO.clear if hasattr(MEMO, "clear") else None   # (1)
    funcaoLIMPAR_cache = CACHE.clear if hasattr(CACHE, "clear") else None   # (2)

    '''(1) e (2) checam se os dicionários de cache (MEMO e CACHE ) possuem o método .clear(). Se possuírem, guardam a referência dessa função de limpeza nas variáveis para usá-las nos testes de benchmark. Se não possuírem, None é atribuido para garantir que o script continue rodando sem disparar erros de execução.'''


    # Dicionário com os 4 grafos de teste
    grafosTESTES = {
        "Anel (Ciclo 40)": gerarGRAFO_anel(n = 40),
        "Grid (Grid 5x8)": gerarGRAFO_grid(linhas = 5, colunas = 8),
        "Árvore (40 nós)": gerarGRAFO_arvore(n = 40),
        "Denso (Erdos-Renyi 40)": gerarGRAFO_denso(n = 40, p = 0.4),
    }

    # 1. Medição de tempo e memória nos 4 grafos
    for nomeMapa, grafo in grafosTESTES.items():
        noESCOLHIDO, tempo, memoria = benchmark_daJOGADA(estrategia_ativa, grafo)

        print(f"\nMapa: {nomeMapa}")
        print(f"\nVértice escolhido: {noESCOLHIDO}")
        print(f"\nTempo de resposta: {tempo}")
        print(f"\nPico de memória RAM: {memoria:.4f} MB")

    # 2. Validação de reusabilidade da MEMO
    g_testeMEMO = gerarGRAFO_denso(n = 40)
    validarREUTILIZACAO_memo(estrategia_ativa, g_testeMEMO, funcaoLIMPAR_memo)

    # 3. Validação de invalidação do CACHE estático
    g_testeCACHE = gerarGRAFO_anel(n = 40)
    comprovarINVALIDACAO_cache(estrategia_ativa, g_testeCACHE, funcaoLIMPAR_cache)

    print("\nTodos os testes de geração e medição concluidos.")

if __name__ == "__main__": # Garante que os testes só sejam executados quando o script for chamado diretamente pela pessoa, evitando que rodem acidentalmente caso o arquivo seja importado.
    executarTESTES()
