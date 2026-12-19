# MCB-VISION

MCB-VISION is a software prototype for virtual miniature circuit breaker (MCB) short-circuit testing and analysis. It brings the Python electrical simulation, test workflow assessment, XGBoost screening model, waveform analysis, test history, PDF report, and interactive 3D digital twin into one Streamlit application.

**This is a virtual engineering demonstrator, not a certified physical high-current test machine.** Its current and trip values are simulated. The workflow assessment is not IEC certification, and AI screening does not control physical equipment.

## Problem addressed

Short-circuit testing requires specialist equipment and a controlled laboratory. MCB-VISION provides a repeatable software model for demonstrating the test sequence, calculated electrical parameters, simulated response, data analysis, and reporting in one interface.

## Architecture

```text
Streamlit UI (app.py; dashboard.py compatibility entry point)
  ├─ test_engine.py → electrical_model.py + waveform.py
  ├─ iec_engine.py → prototype engineering workflow assessment
  ├─ XGBoost bundle → encoded class labels + probabilities
  ├─ history_store.py → append-only data/test_history_v2.csv
  ├─ report_generator.py → downloadable PDF
  └─ digital_twin.py → embedded Three.js component
```

Python is the source of truth for test calculations, classifications, and the ordered machine event stream. The embedded Three.js view renders those Python events; its JavaScript does not simulate a second test. The `digital_twin/` static page is retained as a read-only legacy state mirror. Use the embedded twin in the Streamlit app for the complete experience.

The Cirkit Designer ESP32-S3 demonstration remains a separate embedded-control layer with the conceptual architecture **ESP32-S3 → relay → K1 contactor → MCB test path**. It is not the source of simulated high-current, voltage, or trip measurements. No physical wiring procedure is included.

## Virtual electrical model

The engineering reference values use:

- `XL = 2πfL`
- `Z = √(R² + XL²)`
- `PF = R/Z`
- `Itest = Irated × M` (with the existing prototype characteristic factor applied by `test_engine.py`)
- `Ipeak = max(|i(t)|)` and `Irms = √mean(i(t)²)` measured from the generated waveform
- `I²t = ∫ i(t)² dt` over the simulated waveform window

The UI shows the ideal test-current target separately from waveform-derived RMS and peak measurements. Scenario rules and characteristic multipliers are prototype simulation behavior, not certified trip curves.

## XGBoost diagnostics

The original `models/mcb_anomaly_model.pkl` RandomForest artifact is preserved. `train_xgboost_model.py` trains a separate `models/mcb_xgboost_model.pkl` bundle from the included dataset, with its LabelEncoder, ordered 14-feature schema, class labels, and stratified holdout metrics. The dashboard uses this XGBoost model and decodes its predicted class through the saved encoder. Class probabilities are the model's real `predict_proba` outputs. Feature importance is model-wide and is not presented as a causal explanation for an individual prediction.

The dataset is a prototype dataset. The displayed validation score describes a stratified holdout from that dataset; it does not establish laboratory accuracy or field performance.

## Install and launch

Python 3.10 or later is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirement.txt
```

The trained XGBoost bundle is included in `models/`. To rebuild it from the included CSV while leaving the original RandomForest model intact, run:

```powershell
python train_xgboost_model.py
```

Launch the unified application:

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`. `streamlit run dashboard.py` remains supported and launches the same application. The 3D view loads Three.js r160 from jsDelivr in the browser, so the browser needs access to that CDN for WebGL rendering.

## Demonstration flow

1. In the sidebar, choose the MCB rating, characteristic, poles, voltage, frequency, R, L, current multiplier, and scenario.
2. Open **MCB test configuration** to review validation and calculated R–L values. Power factor is derived from R and impedance.
3. Open **Live testing & 3D twin**, select **Start virtual test**, and watch the 3D event playback, K1 state, MCB trip/timeout state, and current path. Use mouse drag and wheel to rotate and zoom; select components to inspect them.
4. Review **Electrical analysis**, **Waveform analysis**, and **AI diagnostics**. The engineering workflow assessment and AI screening are separate outputs.
5. Use **Test history** to search, filter, sort, compare, and download records. New results are appended to `data/test_history_v2.csv`; the existing mixed-format `data/test_history.csv` is read without modification.
6. Open **Reports** to download a PDF for the latest result. Reports include the waveform, electrical readings, workflow result, AI classes and probabilities, final assessment, and prototype limitations.
7. **Reset station** returns the in-app twin to READY without deleting the test record.

## Technology stack

Python, Streamlit, NumPy, pandas, Plotly, scikit-learn, XGBoost, joblib, ReportLab, Matplotlib, and Three.js.

## Project map

- `app.py` — unified navigation and engineering platform.
- `dashboard.py` — compatibility launcher for `app.py`.
- `test_engine.py`, `electrical_model.py`, `waveform.py` — simulation and measurements.
- `iec_engine.py` — transparent prototype workflow checks.
- `train_xgboost_model.py`, `models/mcb_xgboost_model.pkl` — model training and encoded classifier bundle.
- `controller.py`, `digital_twin.py` — shared state and embedded 3D twin.
- `history_store.py` — append-only new history and legacy history reader.
- `report_generator.py` — PDF report creation.
- `digital_twin/` — retained legacy state mirror assets.
- `backup_pre_upgrade_20261219/` — source backup captured before the platform upgrade.

## Limitations and future work

- All tests are virtual. The application does not operate relays, contactors, or high-current test equipment.
- The workflow checks are simplified demonstration rules and do not implement a complete IEC test program.
- The data and model are for a prototype demonstration. Independent measurements, traceable calibration, validated trip curves, and external validation are needed before engineering use.
- Three.js is loaded from a browser CDN; an offline deployment should vendor the library locally.
- Future work could add calibrated waveform models, richer event playback, authenticated multi-user history, signed reports, and validated hardware-in-the-loop interfaces.

## Screenshots

No screenshots are included yet. The fastest demo is to launch Streamlit and open the **Live testing & 3D twin** page.
