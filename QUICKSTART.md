# Quick Start Guide - Guida Rapida

Guida veloce per iniziare a usare il Multi-Account Calendar Manager.

## Installazione Rapida (5 minuti)

### 1. Setup Python

```bash
# Crea ambiente virtuale
python3 -m venv venv

# Attiva l'ambiente virtuale
source venv/bin/activate  # Linux/Mac
# oppure
venv\Scripts\activate     # Windows

# Installa dipendenze
pip install -r requirements.txt
```

### 2. Configura il primo account

#### Opzione A: Account Google Calendar (Gmail)

1. **Ottieni credenziali OAuth:**
   - Vai su https://console.cloud.google.com/
   - Crea progetto → Abilita "Google Calendar API"
   - Crea credenziali OAuth 2.0 (tipo "Desktop app")
   - Scarica il JSON

2. **Configura:**
   ```bash
   mkdir credentials
   # Copia il JSON scaricato in credentials/gmail.json

   cp config.yaml.example config.yaml
   # Modifica config.yaml con i tuoi dati
   ```

3. **Test:**
   ```bash
   python calendar_cli.py accounts
   # Ti chiederà di autenticarti via browser la prima volta
   ```

#### Opzione B: Account iCloud/CalDAV

1. **Genera password app (iCloud):**
   - Vai su https://appleid.apple.com/
   - Sezione Sicurezza → Genera password per app
   - Copia la password generata

2. **Configura:**
   ```bash
   export ICLOUD_PASSWORD="xxxx-xxxx-xxxx-xxxx"

   cp config.yaml.example config.yaml
   # Modifica la sezione CalDAV con:
   # - url: https://caldav.icloud.com
   # - username: tua.email@icloud.com
   # - password_env: ICLOUD_PASSWORD
   ```

3. **Test:**
   ```bash
   python calendar_cli.py accounts
   ```

### 3. Primi comandi

```bash
# Vedi eventi di oggi
python calendar_cli.py today

# Vedi eventi della settimana
python calendar_cli.py week

# Lista tutti gli eventi
python calendar_cli.py list --days 30

# Cerca eventi
python calendar_cli.py search "meeting"

# Crea un evento
python calendar_cli.py create \
  --account "Gmail Personal" \
  --summary "Test Event" \
  --start "2024-12-25 15:00" \
  --end "2024-12-25 16:00"
```

## Troubleshooting Comuni

### "config.yaml not found"
```bash
cp config.yaml.example config.yaml
# Poi modifica config.yaml con i tuoi dati
```

### "credentials_file not found"
Assicurati di aver scaricato il file JSON da Google Cloud Console e salvato in `credentials/`

### "Environment variable not set"
```bash
export NOME_VARIABILE="password"
```

### Autenticazione Google fallisce
1. Verifica che Google Calendar API sia abilitata
2. Usa credenziali tipo "Desktop app"
3. Cancella il token e riautentica:
   ```bash
   rm credentials/*_token.json
   python calendar_cli.py accounts
   ```

## Configurazione Multi-Account

Per gestire più account contemporaneamente, aggiungi più sezioni in `config.yaml`:

```yaml
accounts:
  # Gmail personale
  - name: "Gmail Personal"
    type: "google"
    enabled: true
    credentials_file: "credentials/gmail_personal.json"
    token_file: "credentials/gmail_personal_token.json"

  # Gmail lavoro
  - name: "Gmail Work"
    type: "google"
    enabled: true
    credentials_file: "credentials/gmail_work.json"
    token_file: "credentials/gmail_work_token.json"

  # iCloud
  - name: "iCloud"
    type: "caldav"
    enabled: true
    url: "https://caldav.icloud.com"
    username: "tuo@email.com"
    password_env: "ICLOUD_PASSWORD"
```

## Prossimi Passi

- Leggi il [README.md](README.md) per la documentazione completa
- Guarda [examples/basic_usage.py](examples/basic_usage.py) per esempi di codice Python
- Esplora tutti i comandi con `python calendar_cli.py --help`

## Supporto

Per problemi o domande, consulta la sezione Troubleshooting nel README.md
