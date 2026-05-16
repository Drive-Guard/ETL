import os
import pandas as pd

class Utils:
    def __init__(self) -> None:
        pass
    def create_dataframe(self,file_path : str) -> pd.DataFrame:
        try:
            df = pd.read_csv(file_path,delimiter=';', encoding='utf-8', low_memory=False)
            df.convert_dtypes()
            df.dropna(inplace=True)
            df.drop_duplicates(inplace=True)
            return df
        except Exception as e:
            print(f"Erro ao criar DataFrame: {e}")
        
    def transform_dataframe_to_csv(self, df : pd.DataFrame, stage: str, filename) -> None:
        if not os.path.exists(f"ETL/assets/{stage}"):
            os.makedirs(f"ETL/assets/{stage}")
        file_name = f"ETL/assets/{stage}/{filename}_{stage}.csv"
        df.to_csv(file_name, index=False,sep=';', encoding='utf-8')
        return file_name
    
    def drop_columns(self, df: pd.DataFrame, columns: list) -> pd.DataFrame:
        return df.drop(columns=columns, inplace=True)
     
    def lowercase_categorical_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        categorical_columns = df.select_dtypes(include=['object']).columns
        for column in categorical_columns:
            df[column] = df[column].str.lower()
        return df
        


