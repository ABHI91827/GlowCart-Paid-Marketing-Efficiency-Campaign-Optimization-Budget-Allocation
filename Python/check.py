
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

for filename in ["Order_Items.csv", "Refunds.csv", "Orders.csv"]:
    df = pd.read_csv(DATA_DIR / filename)

    print(f"\n{filename}")
    print(df.columns.tolist())
