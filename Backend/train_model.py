import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib

# =========================
# LOAD DATASET
# =========================

df = pd.read_csv(
    "Body Measurements _ original_CSV.csv"
)

# =========================
# CLEAN COLUMN NAMES
# =========================

df.columns = df.columns.str.strip()

# =========================
# CREATE BODY TYPE LABELS
# =========================

def detect_body_type(row):

    shoulder = row["ShoulderWidth"]

    bust = row["ChestWidth"]

    waist = row["Waist"]

    hips = row["Hips"]

    # HOURGLASS

    if abs(bust - hips) <= 2 and waist < bust * 0.75:
        return "hourglass"

    # PEAR

    elif hips > bust and hips > shoulder:
        return "pear"

    # APPLE

    elif waist >= bust:
        return "apple"

    # INVERTED TRIANGLE

    elif shoulder > hips:
        return "inverted-triangle"

    # RECTANGLE

    return "rectangle"

# =========================
# GENERATE LABELS
# =========================

df["body_type"] = df.apply(
    detect_body_type,
    axis=1
)

# =========================
# FEATURES
# =========================

X = df[[
    "ShoulderWidth",
    "ChestWidth",
    "Waist",
    "Hips"
]]

# =========================
# TARGET
# =========================

y = df["body_type"]

# =========================
# SPLIT
# =========================

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.2,

    random_state=42

)

# =========================
# MODEL
# =========================

model = RandomForestClassifier(

    n_estimators=100,

    random_state=42

)

# =========================
# TRAIN
# =========================

model.fit(

    X_train,
    y_train

)

# =========================
# PREDICTION
# =========================

predictions = model.predict(X_test)

# =========================
# ACCURACY
# =========================

accuracy = accuracy_score(

    y_test,
    predictions

)

print("\n=====================")

print("MODEL ACCURACY:")

print(round(accuracy * 100, 2), "%")

print("=====================\n")

# =========================
# SAVE MODEL
# =========================

joblib.dump(

    model,

    "body_type_model.pkl"

)

print("MODEL SAVED SUCCESSFULLY")

