# Integrated Fraud Detection & Investigation System
<img width="1600" height="900" alt="ss" src="https://github.com/user-attachments/assets/d7c7fe54-a7a7-4e7c-b037-ba87fffc4e77" />
A resource-aware investigator-facing prototype combining:
- ELA + ResNet18 for document forgery detection
- PaySim-compatible transaction fraud scoring with XGBoost
- NetworkX graph-derived relational features
- SHAP case-level explanations
- Sentence Transformers + FAISS RAG for RBI/KYC/AML investigation support
- Streamlit investigator dashboard
<img width="1600" height="900" alt="ss2" src="https://github.com/user-attachments/assets/9996458d-a9fa-4015-887a-f2bea87293fe" />
<br>
<img width="1600" height="900" alt="ss4" src="https://github.com/user-attachments/assets/6e986ddd-9b06-490f-bda2-182e2ec02959" />
> **Important:** The included bootstrap/demo data is synthetic and is only for software demonstration. It must not be reported as research performance. Replace it with the project datasets and real evaluation splits before making research claims.

## 1. Create environment

Python 3.10+ is recommended.

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows CMD

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Bootstrap a local demo

This creates small synthetic datasets and trains lightweight local models so the application can be opened immediately.

```bash
python scripts/bootstrap_demo.py
```

The demo is deliberately labelled synthetic/demo. Do not use its metrics in the paper.

## 3. Start Streamlit

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, normally http://localhost:8501.

## 4. Run the real research pipeline

### Document data

Put MIDV-2020 or your legally obtained document data under `data/raw/documents/`.
Create synthetic tampering samples with:

```bash
python scripts/create_document_dataset.py
```

Train:

```bash
python scripts/train_document.py --epochs 5
```

### PaySim

Put the PaySim CSV under:

`data/raw/transactions/PS_20174392719_1491204439457_log.csv`

Then:

```bash
python scripts/train_transaction.py
```

### RBI / KYC / AML knowledge base

Place legally obtained source documents/text under:

`data/knowledge_base/`

Then:

```bash
python scripts/build_rag_index.py
```

If you use an LLM API, create `.env` from `.env.example`.

## 5. Project architecture

```text
Input
 ├── ID image → ELA → ResNet18 → forgery probability/evidence
 ├── transaction → NetworkX → graph features → XGBoost → risk/SHAP
 └── investigation question → embeddings → FAISS → grounded context → LLM

                         ↓

                  Case Orchestrator

                         ↓

                 Streamlit Investigator
                         ↓
            Evidence + explanation + report
```

## 6. Research discipline

The UI intentionally distinguishes:

- `DEMO / SYNTHETIC`
- `MODEL OUTPUT`
- `RETRIEVED SOURCE`
- `TARGET`
- `MEASURED RESULT`

Never change a demo metric into a claimed research result.

## 7. Troubleshooting

If PyTorch/torchvision installation fails on Windows, install the compatible PyTorch build from the official PyTorch installation selector, then run `pip install -r requirements.txt` again.

If the RAG model cannot download, run the dashboard in demo mode and add an internet-enabled environment before building the real embedding index.

If no trained model exists, the UI tells you which training command to run rather than inventing a prediction.
