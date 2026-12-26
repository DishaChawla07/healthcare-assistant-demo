# Healthcare Information Assistant

A Streamlit demo that answers questions from the local trusted notes in `data/trusted_docs/`. The app includes 12 example questions and displays retrieved answers as bullet points.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

## Deploy and share

1. Create a GitHub repository and add the files and folders in this project.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. Select **Create app**, choose this repository and its `main` branch, and set the app file to `app.py`.
4. Deploy. Share the resulting `*.streamlit.app` URL with your teacher.

Keep the repository public only if you are comfortable making its code, notes, and included images visible to everyone. Do not upload a `.env` file or private information.

## Project files

- `app.py`: Streamlit interface and local retrieval
- `data/trusted_docs/`: trusted topic notes used for answers
- `assets/conditions/`: local topic illustrations
- `requirements.txt`: Python dependency list
