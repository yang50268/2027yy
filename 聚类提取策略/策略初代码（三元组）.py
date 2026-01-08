import pandas as pd

# Load the Excel files
files = [

    'D:\桌面\大创\各数据来源三元组\relation_data(经济参考局).xlsx'
]

# Load the data into a list of DataFrames
dataframes = [pd.read_excel(f'/mnt/data/{file}') for file in files]

# Combine all the data into one DataFrame
combined_df = pd.concat(dataframes, ignore_index=True)

# Display the combined DataFrame to the user
import ace_tools as tools;
tools.display_dataframe_to_user(name="Combined Triplets Data", dataframe=combined_df)

# Show the first few rows of the combined dataframe
combined_df.head()
