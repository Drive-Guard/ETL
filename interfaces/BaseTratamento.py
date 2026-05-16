from abc import abstractmethod
import pandas as pd 
from utilitaries.utils import Utils

class BaseTratamento:
    nome_base:str

    def __init__(self) -> None:
        self.utils = Utils()
    @abstractmethod
    def transform_data(self) -> None:
        pass
    @abstractmethod
    def transform_categorical_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        pass
    @abstractmethod
    def transform_numeric_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        pass
