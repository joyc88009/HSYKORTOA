# Gratis og enkel deling

Beste gratisvalg for denne appen: **Streamlit Community Cloud**.

Hvorfor:

- Streamlit er allerede brukt i prosjektet.
- Du far en delbar `https://...streamlit.app`-lenke.
- Ingen lokal PC, port forwarding eller tunnel ma sta pa.
- Offisiell Streamlit-dokumentasjon beskriver Community Cloud som gratis for deploy og deling av Streamlit-apper.

Viktig: Gratis offentlig hosting er ikke egnet for ekte pasientidentifiserbare data uten personvernvurdering, databehandleravtale, tilgangsstyring og logging.

## Slik gjor du

1. Lag en GitHub-konto hvis du ikke har det.
2. Lag et nytt GitHub-repo, for eksempel `kneartrose-decision-support`.
3. Last opp disse prosjektfilene til repoet:
   - `app.py`
   - `requirements.txt`
   - `model/`
   - `utils/`
   - `data/`
   - `reports/.gitkeep`
   - `README.md`
4. Ga til:

```text
https://share.streamlit.io
```

5. Velg **New app** / **Deploy an app**.
6. Velg GitHub-repoet ditt.
7. Sett main file path til:

```text
app.py
```

8. Under **Advanced settings** / **Secrets**, legg inn:

```toml
APP_PASSWORD = "hsykort2026"
```

9. Trykk **Deploy**.

Du far en lenke som ligner:

```text
https://dittnavn-kneartrose-decision-support-app-xxxxx.streamlit.app
```

## Hvis appen sover

Gratis apper kan bruke litt tid pa a starte etter inaktivitet. Vent 30-90 sekunder og refresh.

## Alternativ gratis hosting

Hugging Face Spaces kan ogsa kjore Streamlit gratis, men Streamlit Community Cloud er enklest for akkurat denne kodebasen.
