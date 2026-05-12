# Social Emotion Classification

This project explores how social media usage patterns can be used to predict a user's dominant emotion. The current workflow is notebook-based: data is cleaned with `data_utils.py`, experiments are run in `code.ipynb`, and the trained model artifacts are saved as a `joblib` file.

## What this project does

- Loads pre-split social media datasets from `dataset/train.csv`, `dataset/val.csv`, and `dataset/test.csv`
- Repairs common data issues before modeling
- Performs exploratory analysis in Jupyter
- Preprocesses numeric and categorical features
- Trains and compares multiple classifiers
- Saves the best-performing model artifacts for reuse

## Project structure

```text
social/
|-- code.ipynb                    # Main notebook for EDA, preprocessing, training, and evaluation
|-- data_utils.py                 # Dataset loading and row-repair helpers
|-- requirements.txt              # Python dependencies
|-- dataset/
|   |-- train.csv
|   |-- val.csv
|   `-- test.csv
`-- social_emotion_model.joblib   # Generated trained model artifact
```

## Dataset summary

The dataset uses social-media-related behavioral features such as:

- `Age`
- `Gender`
- `Platform`
- `Daily_Usage_Time (minutes)`
- `Posts_Per_Day`
- `Likes_Received_Per_Day`
- `Comments_Received_Per_Day`
- `Messages_Sent_Per_Day`

The prediction target is `Dominant_Emotion`.

From the committed notebook and loader logic, the emotion labels include:

- `Anger`
- `Anxiety`
- `Boredom`
- `Happiness`
- `Neutral`
- `Sadness`

## Data cleaning

`data_utils.py` contains a custom loader, `load_social_dataset(...)`, that cleans rows before they are used in training. It currently handles issues such as:

- Empty extra columns
- Duplicate gender values in malformed rows
- Missing age values in shortened rows
- Inconsistent platform capitalization such as `instagram` -> `Instagram`
- Misspelled emotion labels such as `Agression` -> `Anger`

Rows that cannot be repaired to the expected schema are skipped.

## Modeling workflow

The main notebook performs the following steps:

1. Loads the train, validation, and test CSV files with the custom loader.
2. Encodes the target label with `LabelEncoder`.
3. One-hot encodes `Gender` and `Platform`.
4. Fills missing numeric values using a median `SimpleImputer`.
5. Scales numeric columns with `StandardScaler`.
6. Trains and compares `LogisticRegression`, `RandomForestClassifier`, and `HistGradientBoostingClassifier`.
7. Evaluates the best validation model and saves the artifacts to `social_emotion_model.joblib`.

Based on the saved notebook outputs currently committed in the notebook, a Random Forest model is selected before export.

## Setup

This repository currently targets a local Python workflow.

```powershell
python -m venv .mvenv
.\.mvenv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If you use Jupyter, install and launch it in the same environment:

```powershell
pip install notebook
jupyter notebook
```

Then open `code.ipynb` and run the cells in order.

## Outputs

Running the notebook can produce:

- Evaluation tables and plots inside the notebook
- A saved trained artifact: `social_emotion_model.joblib`

The saved artifact dictionary includes:

- The trained model
- The label encoder
- The numeric imputer
- The scaler
- The final feature column list
- Validation results

## Notes and current limitations

- The committed workflow is notebook-first; there is no committed training script or CLI entry point yet.
- `streamlit` is listed in `requirements.txt`, but no Streamlit app source file is currently present in this folder.
- `xgboost`, `lightgbm`, and `catboost` are included in dependencies for experimentation, but the current notebook code uses scikit-learn models.

## Suggested next improvements

- Move training and inference steps from the notebook into reusable Python scripts
- Add a prediction script or API for loading `social_emotion_model.joblib`
- Add a Streamlit interface if you want an interactive frontend
- Add tests for dataset cleaning and feature preprocessing behavior
