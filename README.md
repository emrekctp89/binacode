# Kripto Yatırım Asistanı — Faz 0

Binance Spot piyasa verisini okuyan ve yalnızca izin verilen Telegram kullanıcısına yanıt veren güvenli başlangıç iskeleti. Bu fazda gerçek veya sanal emir gönderilmez; `executor.py` bilinçli olarak devre dışıdır.

## Kurulum

Python 3.11+ ile:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` içindeki değerleri doldurun. Bu dosya Git tarafından yok sayılır.

Supabase SQL Editor içinde [`db/schema.sql`](db/schema.sql) dosyasını çalıştırın. Ardından `signals`, `approvals`, `trades` ve `performance` tablolarını boş olarak sorgulayabilirsiniz.

## Çalıştırma

Anonim Binance piyasa verisiyle fiyat kontrolü (API anahtarı gerekmez):

```powershell
python -m src.data.binance_client
```

Telegram botu:

```powershell
python -m src.bot.telegram_bot
```

Testler dış servislere bağlanmadan çalışır:

```powershell
pytest -q
```

## Faz 1 backtest

Son 365 günlük BTC/USDT mumlarını kullanarak indikatör stratejisini çalıştırın:

```powershell
python -m src.backtest.runner --symbol BTC/USDT --timeframe 1d --days 365
```

Parametreleri ilk `%70` üzerinde seçip dokunulmamış son `%30` üzerinde raporlamak için:

```powershell
python -m src.backtest.runner --symbol BTC/USDT --timeframe 1d --days 730 --optimize
```

Optimizer; EMA dönemleri, RSI giriş eşiği, stop-loss, take-profit ve pozisyon büyüklüğünü eğitim bölümünde değerlendirir. Test bölümü seçim sürecine katılmaz. Pozisyon başına varsayılan sermaye kullanımı `%50`, stop-loss `%8` ve take-profit `%20` ile sınırlandırılmıştır. Pozitif eğitim sonucu tek başına paper trading'e geçiş kriteri değildir.

Backtest ayrıca aynı dönemin buy-and-hold getirisini ve stratejinin buna göre fazla getirisini raporlar. Faz 2 kabul kapısı en az iki varlığın ayrılmış test döneminde ayrı ayrı şu koşulları sağlamasını ister: en az 5 işlem, pozitif PnL, pozitif ortalama işlem getirisi ve en fazla `%10` drawdown. Tek bir varlıktaki iyi sonuç geçiş için yeterli değildir.

Beş yıllık BTC ve BNB verisi üzerinde tam kabul raporu üretmek için:

```powershell
python -m src.backtest.validate_runner --symbols BTC/USDT BNB/USDT --days 1825
```

Komut her sembolün eğitim/test metriklerini, elenme nedenlerini ve genel `ready_for_paper_trading` sonucunu JSON olarak verir.

Risk motoru ayrıca ATR yüzdesine göre pozisyonu otomatik küçültür, ADX ile trendsiz piyasaları filtreler ve en yüksek kapanıştan itibaren trailing stop uygular. `optimize_shared` aynı konfigürasyonu birden fazla varlığın eğitim verisinde seçebilir; böylece her coin için ayrı parametre ezberlenmesi engellenir.

Sonuca `total_trades`, `win_rate`, `pnl`, `average_return` ve `max_drawdown` dahildir. Metrikleri Supabase `performance` tablosuna `period=backtest` ile yazmak için `.env` içindeki Supabase değerlerini tanımlayıp `--save` ekleyin. Strateji sinyali bir mum kapanınca hesaplanır ve yalnızca sonraki mumun açılışında uygulanır; böylece ileriye bakma yanlılığı önlenir.

## Güvenlik kontrol listesi

- Binance anahtarında yalnızca **Spot Trading** iznini açın.
- **Enable Withdrawals** iznini kapalı tutun.
- Mümkünse Binance tarafında VPS'in sabit IP adresini whitelist'e alın.
- Secret değerlerini koda veya Git'e eklemeyin; yalnızca `.env` kullanın.
- Canlı emir yürütme Faz 3'e kadar kapalıdır ve kullanıcı onayı olmadan hiçbir zaman etkinleştirilmemelidir.

Binance izinleri kodla doğrulanamaz; bu kontroller Binance panelinde kullanıcı tarafından manuel yapılmalıdır.
