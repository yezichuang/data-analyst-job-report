import pandas as pd
import re
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(current_dir,'2021-xiamen-positions.csv')
data = pd.read_csv(csv_path)
print(len(data))