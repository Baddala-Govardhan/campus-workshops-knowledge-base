# TikTok Analytics Pipeline

End-to-end TikTok influencer data collection and analysis using Azure AI.

## Setup

1. Create a virtual environment (Python 3.10+):
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Copy env example and fill credentials:
```bash
cp .env.example .env
```

3. Run mock mode (no TikTok/Azure calls):
```bash
USE_MOCK=true python -m tiktok_analytics.pipeline.run --handle somehandle --platform tiktok
```

## Usage

```bash
python -m tiktok_analytics.pipeline.run --handle <tiktok_handle> --platform tiktok --out outputs/report.json
```

Or via console script after installing the package:
```bash
pip install -e .
tiktok-report --handle <handle> --platform tiktok --out outputs/report.json
```

