# Vibe Coding Homework - 1 (LLM API)

## Zadání
Tvé zadání zní: \
👉 Python skript pro LLM API \
📍 Napiš Python skript, který zavolá LLM API, použije nástroj (např. výpočetní funkci) a vrátí odpověď zpět LLM.

---

## Realizace
Sada Python skriptů pro interakci s LLM API (OpenAI, HuggingFace) s funkcí volání nástrojů (tool calling).

## 📋 Zahrnuté skripty

### 1. **Calculator** (`main-calculator.py`)
🧮 Interaktivní matematická kalkulačka s AI pomocníkem

**Dostupné nástroje:**
- `calculate_expression` – výpočet matematických výrazů (√, sin, cos, tan, log, exp atd.)
- `solve_quadratic` – řešení kvadratické rovnice ax² + bx + c = 0
- `calculate_percentage` – výpočet procent
- `calculate_compound_interest` – výpočet složeného úroku

**Příklady dotazů:**
```
- Spočti 2 + 3 * 4
- Jaký je sqrt(144)?
- Vyřeš rovnici x² + 5x + 6 = 0
- Kolik je 25% z 800?
- Kolik vyroste 1000 EUR za 5 let při 3% úroku?
```

### 2. **Currency Converter** (`main-currency.py`)
💱 Konvertor měn s aktuálními směnnými kurzy

**Dostupné nástroje:**
- `get_exchange_rate` – aktuální směnný kurz mezi měnami
- `convert_currency` – konverze částky z jedné měny na druhou
- `get_major_rates` – kurzy hlavních měn vůči zvolené měně

**Příklady dotazů:**
```
- Kolik je 100 EUR v USD?
- Převeď 500 CZK na EUR
- Jaký je kurz EUR na GBP?
- Ukaž mi kurzy hlavních měn pro EUR
```

---

## 🚀 Požadavky

- **Python 3.10+**
- **uv** – ultra-rychlý Python balíčkovací manažer
  - Instalace: https://docs.astral.sh/uv/

## 📦 Instalace

1. **Klonuj nebo stáhni projekt:**
```bash
cd 01-LLM-API
```

2. **Nainstaluj závislosti:**
```bash
uv sync
```

## 🔧 Konfigurace

1. **Vytvoř soubor `.env`** (šablona je přiložena):
```env
# HuggingFace API Token (povinný)
HF_TOKEN=hf_xxxxxxxxxxxxxxxx

# Výběr modelu
HF_MODEL=google/gemma-4-26B-A4B-it:novita
```

2. **Jak získat tokeny:**
   - **HuggingFace token:** https://huggingface.co/settings/tokens

## ▶️ Spuštění

### Calculator (Kalkulačka)
```bash
uv run --env-file .env main-calculator.py
```

### Currency Converter (Konvertor měn)
```bash
uv run --env-file .env main-currency.py
```

## 🧪 Testování skriptů

### Calculator – Testovací dotazy

```
1. Kolik je 4 - 2 * 3?
   ✓ Výpočet pořadí operací

2. Jaká je odmocnina z 16?
   ✓ Funkce sqrt()

3. Kolik je (4 - 2 * 3) plus odmocnina z 16?
   ✓ Kombinované výrazy

4. O kolik procent budou mé úspory větší za pět let, když je roční úrok 7%?
   ✓ Výpočet složeného úroku (compound interest)
```

### Currency Converter – Testovací dotazy

```
1. Kolik eur koupím za 500 Kč?
   ✓ Jednoduchost konverze (CZK → EUR)

2. Budu-li mít 20 dolarů a 30 eur, kolik je to korun?
   ✓ Vícekanálový výpočet (USD → CZK, EUR → CZK)
   ✓ Sumace více měn
```

## 🎯 Jak funguje

### Flow s tool calling:

```
1. Uživatel → Položí otázku
2. Python skript → Pošle dotaz LLM
3. LLM → Rozhodne se zavolat nástroj
4. Python → Spustí nástroj (kalkulátor, API pro kurzy atd.)
5. Python → Pošle výsledek zpět LLM
6. LLM → Formuluje odpověď
7. Uživatel ← Dostane finální odpověď
```

## 📁 Architektura

```
01-LLM-API/
├── main-calculator.py       # Kalkulačka s AI
├── main-currency.py         # Konvertor měn
├── pyproject.toml          # Konfigurace balíčku
├── .env                    # Proměnné prostředí (gitignore)
├── .gitignore              # Git ignore pravidla
└── README.md               # Tato dokumentace
```





## 📚 Závislosti

| Balíček | Verze | Důvod |
|---------|-------|-------|
| `openai` | ≥1.40.0 | OpenAI API klient (kompatibilní s HF) |
| `requests` | ≥2.31.0 | HTTP požadavky pro Currency API |
| `python-dotenv` | ≥1.0.0 | Načítání .env souborů |

## 🐍 Práce s virtuálním prostředím

**Aktivace prostředí (bez uv):**
```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

**Deaktivace:**
```bash
deactivate
```

**Ruční instalace bez uv:**
```bash
pip install openai requests python-dotenv
```

## ❌ Troubleshooting

### `ModuleNotFoundError: No module named 'openai'`
```bash
uv sync
# nebo
pip install openai requests python-dotenv
```

### `RuntimeError: Neni nastavena promenna HF_TOKEN`
- Ověř, že `.env` obsahuje správný `HF_TOKEN`
- Ujisti se, že spouštíš skript s `--env-file .env`

### `requests.exceptions.ConnectionError`
- Zkontroluj internetové připojení
- Ověř, že API je dostupné (exchangerate-api.com pro měny)

### Model není dostupný
- Ověř, že máš správný HuggingFace token
- Zkus jiný model: `meta-llama/Llama-3.2-3B-Instruct`

---

**Verze:** 0.1.0 | Duben 2026
