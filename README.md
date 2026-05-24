# Ortopedisk beslutningsstotte for kneartrose

Lokal Streamlit-MVP for vurdering av sannsynlighet for klinisk gevinst ved kirurgi hos pasienter med kneartrose og degenerative kneproblemer.

Verktoyet gir ikke absolutte anbefalinger om operasjon. Det formulerer funn som sannsynlighet for klinisk gevinst basert pa historiske/dummy-kohorter, radiologi, PROMs, objektive funn og en forklarbar prediksjonsmodell.

> Dette verktoyet er kun beslutningsstotte og erstatter ikke klinisk vurdering.

## Innhold

- `app.py` - Streamlit-applikasjon
- `model/train_model.py` - genererer dummydata og trener eksempelmodeller
- `model/predict.py` - prediksjon og SHAP-bidrag
- `utils/rules.py` - AAOS AUC-inspirert regelmotor
- `utils/database.py` - SQLite-lagring av vurderinger
- `utils/reports.py` - PDF-eksport
- `data/` - dummydata og SQLite-database
- `reports/` - eksporterte PDF-rapporter

## Lokal kjoring

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m model.train_model
streamlit run app.py
```

Hvis du bare vil teste raskt, kan appen ogsa starte uten ferdig modell. Den vil da vise en melding om a kjore treningsscriptet.

## Server tilgjengelig utenfor lokalt nettverk

Appen har enkel passordbeskyttelse via miljovariabelen `APP_PASSWORD`. Ikke eksponer appen mot internett uten passord, HTTPS/tunnel og avklaring av personvern/databehandleransvar.

For enklest gratis delbar link, se [FREE_DEPLOYMENT.md](FREE_DEPLOYMENT.md). Anbefalt gratisvalg er Streamlit Community Cloud.

Start serveren slik:

```powershell
.\scripts\start_public.ps1 -Port 8501
```

Skriptet sporer etter passord, setter `APP_PASSWORD`, installerer avhengigheter ved behov, trener modell hvis artefakter mangler, og starter Streamlit pa `0.0.0.0:8501`.

For tilgang fra samme nettverk:

```powershell
ipconfig
```

Finn IPv4-adressen til maskinen og apne:

```text
http://<maskinens-ip>:8501
```

For tilgang utenfor nettverket finnes to vanlige valg:

1. Port forwarding i ruteren fra ekstern port `8501` til denne maskinens interne IP og port `8501`.
2. Tunnel-tjeneste som Cloudflare Tunnel, Tailscale Funnel eller ngrok som peker til `http://127.0.0.1:8501`.

Hvis Windows Firewall blokkerer tilkobling, ma port `8501` tillates inn til Python/Streamlit. Bruk helst VPN/tunnel fremfor apen port-forwarding for kliniske data.

### Enkel delbar link

Nar Streamlit-serveren allerede kjorer, kan du lage en midlertidig HTTPS-lenke:

```powershell
.\scripts\start_share_link.ps1
```

Skriptet laster ned `cloudflared` lokalt til `tools/` hvis det mangler, og skriver ut en `https://...trycloudflare.com`-lenke. Hold prosessen apen sa lenge lenken skal virke. Appen krever fortsatt `APP_PASSWORD`.

## Google Cloud Run-link

For en ekte Google-hostet link (`https://...run.app`) ma appen deployes til din Google Cloud-konto.

1. Installer Google Cloud CLI:

```text
https://cloud.google.com/sdk/docs/install
```

2. Logg inn:

```powershell
gcloud auth login
gcloud auth application-default login
```

3. Deploy appen:

```powershell
.\scripts\deploy_google_cloud_run.ps1 -ProjectId "<DIN-GOOGLE-PROJECT-ID>" -Password "hsykort2026"
```

Skriptet bruker `Dockerfile`, bygger appen i Google Cloud Build og skriver ut den ferdige Google Cloud Run-lenken.

## Referanser implementert som prinsipper

- AAOS OrthoGuidelines-lenken peker til `Management of Osteoarthritis of the Knee (Non-Arthroplasty) AUC (2022)`. MVP-en bruker indikatorprofilen som inspirasjon: funksjonsbegrensende smerte, KL-grad kombinert med ROM, mekaniske symptomer, alignment/PF-artrose og alder/fysiologisk status. TKA/UKA-score er derfor en transparent lokal heuristikk, ikke en gjengivelse av proprietaere AAOS-tabeller.
- PLOS ONE-artikkelen `Simple Scoring System and Artificial Neural Network for Knee Osteoarthritis Risk Prediction` brukes som prinsippgrunnlag for prediktiv modellering, intern validering, diskriminasjonsmal og feature importance. I denne MVP-en er ANN erstattet av XGBoost for enklere forklarbarhet med SHAP.

Dette er en MVP med syntetiske data. Klinisk bruk krever validering pa lokale, representative kohorter, kalibrering, governance, sporbarhet og regulatorisk vurdering.
