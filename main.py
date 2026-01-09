import yfinance as yf
import pandas as pd
import pandas_ta as ta
import os
import requests
from datetime import datetime

# O código vai ler estas informações do "Cofre" do GitHub (Secrets)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def enviar_telegram(mensagem):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": mensagem, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload)
    except:
        print("Erro ao enviar para o Telegram")

def executar_sentinela():
    # Ativos da sua estratégia
    ativos = ["BTC-USD", "SOL-USD"]
    data_hora = datetime.now().strftime('%d/%m/%Y %H:%M')
    
    print(f"--- 🛡️ INICIANDO GESTÃO: {data_hora} ---")
    
    for ticker in ativos:
        # Puxa os dados da Binance/Yahoo
        df = yf.download(ticker, period="150d", interval="1d", progress=False, auto_adjust=True)
        if df.empty: continue

        # Cálculos Técnicos
        df['RSI'] = ta.rsi(df['Close'], length=14)
        df['MA50'] = ta.sma(df['Close'], length=50)
        df['Range'] = df['High'] - df['Low']
        atr = df['Range'].rolling(14).mean().iloc[-1]
        
        preco = float(df['Close'].iloc[-1])
        rsi = float(df['RSI'].fillna(50).iloc[-1])
        ma50 = float(df['MA50'].fillna(preco).iloc[-1])
        stop_loss = preco - (2.5 * atr)
        
        # Regras de Decisão
        diretriz = "⌛ AGUARDAR"
        emoji = "⌛"
        if preco > ma50 and rsi < 65:
            diretriz, emoji = "🚀 COMPRA/MANUTENÇÃO", "🚀"
        elif rsi < 35:
            diretriz, emoji = "💎 ACUMULAÇÃO", "💎"
        elif rsi > 75:
            diretriz, emoji = "⚠️ REALIZAR LUCRO", "⚠️"

        # Mensagem formatada para o seu telemóvel
        msg = (f"{emoji} *SENTINELA 2026: {ticker}*\n\n"
               f"💰 Preço: `${preco:,.2f}`\n"
               f"📈 RSI: `{rsi:.2f}`\n"
               f"🛡️ Suporte (MA50): `${ma50:,.2f}`\n"
               f"🎯 *Ação:* {diretriz}\n"
               f"🛑 *Stop Loss:* `${stop_loss:,.2f}`")
        
        enviar_telegram(msg)

if __name__ == "__main__":
    executar_sentinela()
