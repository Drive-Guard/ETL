from treatments.detran import Detran
def main():
    detran = Detran()
    detran.transform_data()
    print('Dados transformados com sucesso!')

if __name__ == "__main__":
    main()