# electoral-roll-analysis
Analysis of electoral roll data (800 MB+ CSV hosted on Google Drive, processed via Google Colab).
# Electoral Roll Analysis

Python/Colab project for cleaning, exploring, and analyzing large-scale electoral roll data (~800 MB+ CSV).

## Data Setup (Google Drive)
Because the raw electoral roll CSV exceeds GitHub's 100 MB file limit, it is stored in **Google Drive** rather than this repository.

1. Place the CSV in your Google Drive (e.g., `MyDrive/electoral-roll/electoral_roll.csv`).
2. Open the notebook in **Google Colab**.
3. Run the first cell to mount Google Drive and load the dataset.

## Tech Stack
- **Environment:** Google Colab
- **Data Processing:** `pandas` (recommended: convert to `.parquet` for faster reloads)
