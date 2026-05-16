import os
import zipfile
import gdown
from bs4 import BeautifulSoup
import pandas as pd
import requests
import io
from interfaces.baseTratamento import BaseTratamento 


class Detran(BaseTratamento):
    url:str
    def __init__(self) -> None:
        super().__init__()
        self.nome_base = "detran"
        self.url = "https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf"

    def transform_data(self) -> None:
        self.download_data(self.url)
        df = self.utils.create_dataframe(f"ETL/assets/raw/{self.nome_base}2026_raw.csv")
        df = self.transform_categorical_columns(df)
        df = self.utils.lowercase_categorical_columns(df)
        df = self.transform_date_columns(df)
        df = self.transform_geographic_columns(df)
        self.utils.transform_dataframe_to_csv(df, "trusted", self.nome_base+"2026")

    def download_data(self, url:str) -> None:
        if not os.path.exists(f"ETL/assets/raw/{self.nome_base}2026_raw.csv"):
            try:
                response = requests.get(url=url)
            except requests.exceptions.RequestException as e:
                print(f"Erro ao acessar a página: {e}")

            soup = BeautifulSoup(response.text, 'html.parser')
            current_year = 0
            url_download = None

            lines = soup.find_all('tr')
            for line in lines:
                textline = line.get_text(separator=' ', strip=True)
                if "Todas as causas e tipos de acidentes" in textline and "Agrupados por pessoa" in textline:
                    recent_year = textline.split()[4]
                    if current_year < int(recent_year):
                            link = line.find('a', href=True)
                            if link:
                                current_year = int(recent_year)
                                url_download = link['href']
                                
            file_id = url_download.split('/')[5]
            new_url = f"https://drive.google.com/uc?id={file_id}"
            file_localization = os.path.join("ETL/assets", "raw")
            os.makedirs(file_localization, exist_ok=True)
            
            zip_file = os.path.join(file_localization, f"{self.nome_base}{current_year}.zip")
            try:
                gdown.download(new_url, zip_file, quiet=False)
                with zipfile.ZipFile(zip_file, 'r') as z:
                    csv_file = [f for f in z.namelist() if f.lower().endswith('.csv')]                    
                    if csv_file:
                        file_name = os.path.join(file_localization, f"{self.nome_base}{current_year}_raw.csv")
                        with z.open(csv_file[0]) as c:
                            reader = io.TextIOWrapper(c, encoding='cp1252')
                            with open(file_name, 'w', encoding='utf-8') as output_file:
                                for line in reader:
                                    output_file.write(line)
                            print(f"Sucesso! Arquivo extraído e salvo em: {file_name}")
                    else:
                        print("Nenhum arquivo CSV encontrado dentro do ZIP baixado.")
            except Exception as e:
                print(f"Erro ao processar o arquivo ZIP: {e}")
        else:
            print("O arquivo já existe. Nenhum download necessário.")
        
    def transform_categorical_columns(self,df: pd.DataFrame) -> pd.DataFrame:
        acidente_mapping = {'Sem Vítimas': 0, 'Com Vítimas Feridas': 1, 'Com Vítimas Fatais': 1}
        sentido_via_mapping = {'Decrescente': 0, 'Crescente': 1} 
        day_stage_mapping = {'Amanhecer': 'dia', 'Pleno dia': 'dia', 'Pleno noite': 'noite', 'Anoitecer': 'noite'}
        top_values = df['tracado_via'].value_counts().head(2).index 
        
        df['vitimas'] = df['classificacao_acidente'].map(acidente_mapping).astype(int)
        df['tracado_reta'] = df['tracado_via'].str.contains(top_values[0]).astype(int) 
        df['tracado_curva'] = df['tracado_via'].str.contains(top_values[1]).astype(int)
        df['tracado_outros'] = ~(df['tracado_via'].str.contains(top_values[0]) | df['tracado_via'].str.contains(top_values[1])).astype(int)
        df['tracado_outros'] = df['tracado_outros'].replace([-1, -2], [1, 0]).astype(int)
        
        df['sentido_via'] = df['sentido_via'].map(sentido_via_mapping)
        df['fase_dia'] = df['fase_dia'].map(day_stage_mapping)
        self.utils.drop_columns(df, ['pesid', 'causa_principal','uso_solo','uop','regional','delegacia','idade','sexo','ano_fabricacao_veiculo','id_veiculo','marca','ordem_tipo_acidente','tipo_envolvido','estado_fisico'])
        return df

    def transform_geographic_columns(self,df: pd.DataFrame) -> pd.DataFrame:
        df['latitude'] = df['latitude'].str.replace(',', '.').astype(float)
        df['longitude'] = df['longitude'].str.replace(',', '.').astype(float)
        df['km'] = df['km'].str.replace(',', '.').astype(float)
        return df

    def transform_date_columns(self,df: pd.DataFrame) -> pd.DataFrame:
        dates = df['data_inversa'].tolist()
        days = []
        months = []

        for i in dates:
            info = i.split('-')
            days.append(info[2])
            months.append(info[1])

        df['dia'] = days
        df['mes'] = months
        df['hora'] = pd.to_datetime(df['horario']).dt.strftime('%H:%M')

        self.utils.drop_columns(df,['data_inversa','dia_semana','horario'])

        return df

  