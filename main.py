import time

def aviso_legal():
    print("-" * 50)
    print("        AVISO LEGAL - RISCO DE NEGOCIAÇÃO")
    print("-" * 50)
    print("ATENÇÃO: Este bot é apenas uma ferramenta de automação.")
    print("O MERCADO FINANCEIRO ENVOLVE RISCO DE PERDA DE CAPITAL.")
    print("VOCÊ PODE PERDER TODO O DINHEIRO INVESTIDO.")
    print("O desenvolvedor NÃO é um consultor financeiro e NÃO garante lucros.")
    print("Ao continuar, você assume TOTAL RESPONSABILIDADE por suas operações.")
    print("-" * 50)

    # Pausa e exige confirmação
    while True:
        confirmacao = input("Digite 'CONCORDO' para continuar ou 'SAIR' para fechar: ")
        if confirmacao.upper() == "CONCORDO":
            print("Iniciando bot...")
            time.sleep(1)
            break
        elif confirmacao.upper() == "SAIR":
            print("Bot encerrado.")
            exit()
        else:
            print("Resposta inválida. Por favor, digite 'CONCORDO' ou 'SAIR'.")

# Use a função no início do seu script principal
if __name__ == "__main__":
    aviso_legal()
    # O RESTO DO SEU CÓDIGO DO BOT COMEÇA AQUI
import time
import numpy as np
import random
import os
from iqoptionapi.stable_api import IQ_Option

# ==============================
# NOME DO BOT
# ==============================
BOT_NAME = "༄愛ᴇᴄʟɪᴘsᴇﾠ么🌙 "

# ==============================
# LOGIN & CONEXÃO via Replit Secrets
# ==============================
EMAIL = os.environ.get("IQ_EMAIL")
SENHA = os.environ.get("IQ_PASSWORD")

if not EMAIL or not SENHA:
    print(f"[{BOT_NAME}]: ❌ Email ou senha não encontrados nos Secrets!")
    exit(1)

API = IQ_Option(EMAIL, SENHA)
API.connect()
while not API.check_connect():
    print(f"[{BOT_NAME}]: Conexão falhou. Tentando novamente...")
    time.sleep(2)
    API.connect()
print(f"[{BOT_NAME}]: ✅ Conectado com sucesso!")

# Tipo de operação
print("Escolha o tipo de operação:")
print("1 - Forex (não implementado nesta versão)")
print("2 - Opções Binárias / OTC")
tipo_op = input("Digite 1 ou 2: ") or "2"
TIPO = "BINARIAS" if tipo_op != "1" else "FOREX"

# Conta
conta = input("Conta PRACTICE ou REAL? (p/r) ") or "p"
API.change_balance("PRACTICE" if conta.lower().startswith("p") else "REAL")
print(f"[{BOT_NAME}]: 💰 Conta selecionada: {'PRACTICE' if conta.lower().startswith('p') else 'REAL'}")
print(f"[{BOT_NAME}]: Você escolheu {TIPO}")
print(f"[{BOT_NAME}]: 🤖 Mini-Eclipse 💥 iniciado! \n")

# ==============================
# CONFIGURAÇÕES
# ==============================
TIMEFRAME_MIN = 1
MAX_OPERACOES_POR_CICLO = 3

valor_inicial = float(input("💵 Valor da entrada (ex: 2.0): ") or 2.0)
STOP_WIN = float(input("🎯 Stop WIN (lucro em $ para encerrar): ") or 150)
STOP_LOSS = float(input("🛑 Stop LOSS (prejuízo em $ para encerrar): ") or 150) * -1
MAX_MARTINGALE = int(input("Quantos níveis de Gale você quer usar? (ex: 2): ") or 3)

pares = ["EURUSD-OTC","GBPUSD-OTC","USDJPY-OTC","EURJPY-OTC"]
placar = {par: {"win": 0, "loss": 0} for par in pares}
placar_geral = {"win": 0, "loss": 0}
lucro_total = 0.0

# Martingale por par
martingale_count = {par: 0 for par in pares}
valor_martingale = {par: valor_inicial for par in pares}

# ==============================
# FRASES MOTIVACIONAIS
# ==============================
frases_sincronizacao = [
    "🌑 Eclipse em ação, preparados!",
    "💥 Vamos quebrar essa corretora! ⚡",
    "🔥 Sincronizados e prontos para lucros!"
]

frases_entrada = [
    "💪 Entrando com força!",
    "⚡ Hora de brilhar!",
    "🚀 Preparados para o lucro!",
    "🔥 Foco total nessa operação!"
]

frases_gale = [
    "🔄 Gale nível {nivel}: foco total!",
    "⚡ Recuperando perdas, Gale {nivel}!",
    "🔥 Gale {nivel} em ação!"
]

frases_vitoria = [
    "🏆 Vitória! Estamos arrasando!",
    "🎉 Lucro conquistado!",
    "💎 Operação bem-sucedida!"
]

frases_derrota = [
    "❌ Derrota, mas seguimos firmes!",
    "⚠️ Perdeu, mas vamos voltar!",
    "💥 Não desanime, próxima vem!"
]

frases_stopwin = [
    "🎯 Stop WIN atingido! 🌗 Que orgulho desse bot!",
    "💎 Lucro máximo alcançado! 🌗 Estamos arrasando!"
]

frases_stoploss = [
    "🛑 Stop LOSS atingido! 🌗 Mas seguimos aprendendo!",
    "⚠️ Prejuízo máximo da sessão! 🌗 Vamos melhorar!"
]

# ==============================
# FUNÇÕES
# ==============================
def get_candles(par: str, n_velas: int):
    try:
        candles = API.get_candles(par, TIMEFRAME_MIN * 60, n_velas, time.time())
        return np.array([c['close'] for c in candles], dtype=float)
    except Exception as e:
        print(f"[{BOT_NAME}]: ⚠️ Erro ao obter candles para {par}: {e}")
        return np.array([])

def calcular_rsi(precos: np.ndarray, periodo: int = 14) -> float:
    delta = np.diff(precos)
    up = np.where(delta > 0, delta, 0.0)
    down = np.where(delta < 0, -delta, 0.0)
    media_up = np.mean(up[-periodo:]) if np.any(up) else 0.0
    media_down = np.mean(down[-periodo:]) if np.any(down) else 0.0
    if media_down == 0:
        return 100.0 if media_up > 0 else 50.0
    rs = media_up / media_down
    return 100.0 - (100.0 / (1.0 + rs))

def calcular_bollinger(precos: np.ndarray, periodo: int = 20, desvio: float = 2.0):
    janela = precos[-periodo:] if len(precos) >= periodo else precos
    media = np.mean(janela)
    std = np.std(janela)
    return media - desvio * std, media + desvio * std

def medias_moveis(precos: np.ndarray, curta: int = 5, longa: int = 20):
    if len(precos) < longa:
        return np.mean(precos[-curta:]), np.mean(precos)
    return np.mean(precos[-curta:]), np.mean(precos[-longa:])

def sleep_ate_proximo_candle(tf_min: int):
    agora = time.time()
    resto = agora % (tf_min * 60)
    espera = (tf_min * 60) - resto
    time.sleep(max(0.2, espera + 0.1))

def abrir_ordem_binaria(par: str, direcao: str, valor: float):
    print(f"[{BOT_NAME}]: {par} | {random.choice(frases_entrada)}")
    status, ordem_id = API.buy(valor, par, direcao, TIMEFRAME_MIN)
    if not status:
        print(f"[{BOT_NAME}]: ⚠️ Falha ao abrir ordem em {par} ({direcao}).")
        return None
    print(f"[{BOT_NAME}]: 🎯 Ordem aberta em {par} ({direcao.upper()}) | Valor: {valor:.2f}")
    resultado = None
    while resultado is None:
        try:
            resultado = API.check_win_v3(ordem_id)
        except Exception as e:
            print(f"[{BOT_NAME}]: ⚠️ Erro ao verificar resultado da ordem {ordem_id}: {e}")
            resultado = 0
        time.sleep(0.2)
    if resultado > 0:
        print(f"[{BOT_NAME}]: {random.choice(frases_vitoria)} Lucro: {resultado:.2f}")
    else:
        print(f"[{BOT_NAME}]: {random.choice(frases_derrota)} Resultado: {resultado:.2f}")
    return resultado

def mostrar_placar():
    saldo_atual = API.get_balance()
    print(f"[{BOT_NAME}]: 💵 Saldo atual: {saldo_atual:.2f}")
    print("==================================================")
    print("📊 PLACAR ATUAL")
    print("--------------------------------------------------")
    for par in pares:
        win = placar[par]["win"]
        loss = placar[par]["loss"]
        total = win + loss
        acc = (win / total * 100.0) if total > 0 else 0.0
        print(f"{par:<12}  WIN: {win:<3}  LOSS: {loss:<3}  ACC: {acc:5.2f}%")
    total_g = placar_geral["win"] + placar_geral["loss"]
    acc_g = (placar_geral["win"] / total_g * 100.0) if total_g > 0 else 0.0
    print("--------------------------------------------------")
    print(f"GERAL        WIN: {placar_geral['win']:<3}  LOSS: {placar_geral['loss']:<3}  ACC: {acc_g:5.2f}%")
    print(f"💰 Lucro Total da sessão: {lucro_total:.2f}")
    print("==================================================\n")

# ==============================
# LOOP PRINCIPAL
# ==============================
print(f"[{BOT_NAME}]: ⏳ Sincronizando com o próximo candle...")
sleep_ate_proximo_candle(TIMEFRAME_MIN)
print(f"[{BOT_NAME}]: ⏱ Sincronização concluída! Pronto para operar a cada {TIMEFRAME_MIN} minuto(s). ✅")
print(f"[{BOT_NAME}]: {random.choice(frases_sincronizacao)}")

while True:
    if lucro_total >= STOP_WIN:
        print(f"[{BOT_NAME}]: {random.choice(frases_stopwin)}")
        break
    if lucro_total <= STOP_LOSS:
        print(f"[{BOT_NAME}]: {random.choice(frases_stoploss)}")
        break

    operacoes_ativas = 0

    for par in pares:
        if operacoes_ativas >= MAX_OPERACOES_POR_CICLO:
            break
        try:
            dados = get_candles(par, n_velas=60)
            if len(dados) == 0:
                continue

            preco_atual = dados[-1]
            m_curta, m_longa = medias_moveis(dados, curta=5, longa=20)
            direcao = None
            if m_curta > m_longa:
                direcao = "call"
            elif m_curta < m_longa:
                direcao = "put"

            rsi_val = calcular_rsi(dados, periodo=14)
            bb_lower, bb_upper = calcular_bollinger(dados)

            if (direcao == "call" and (rsi_val >= 70 or preco_atual > bb_upper)) or \
               (direcao == "put" and (rsi_val <= 30 or preco_atual < bb_lower)):
                print(f"[{BOT_NAME}]: {par} recebeu sinal mas cancelou por condição do mercado...")
                continue

            # Sequência de Gales
            for nivel in range(martingale_count[par], MAX_MARTINGALE + 1):
                valor_entrada = valor_inicial * (2 ** nivel)
                if nivel > 0:
                    print(f"[{BOT_NAME}]: {random.choice(frases_gale).format(nivel=nivel)} | Valor: {valor_entrada:.2f}")
                resultado = abrir_ordem_binaria(par, direcao, valor_entrada)
                if resultado is None:
                    break
                if resultado > 0:
                    lucro_total += resultado
                    placar[par]["win"] += 1
                    placar_geral["win"] += 1
                    print(f"[{BOT_NAME}]: 🏆 {par} ganhou no nível {nivel}!")
                    martingale_count[par] = 0
                    break
                else:
                    lucro_total += resultado
                    if nivel == MAX_MARTINGALE:
                        placar[par]["loss"] += 1
                        placar_geral["loss"] += 1
                        print(f"[{BOT_NAME}]: ❌ {par} perdeu no nível {nivel}!")
                        martingale_count[par] = 0
                    else:
                        martingale_count[par] += 1

            operacoes_ativas += 1
            mostrar_placar()

        except Exception as e:
            print(f"[{BOT_NAME}]: ⚠️ Erro no par {par}: {e}")

    time.sleep(TIMEFRAME_MIN * 60)
