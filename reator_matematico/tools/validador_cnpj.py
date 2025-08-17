
class ValidadorCNPJ(object):
    def __init__(self):
        pass

    # coleta o cnpj de uma description
    # faz a coleta de 14 digitos para testar a presenca de um cnpj valido
    def find_cnpj_description(self, description):
        c_lista = []
        for c in description:
            if c.isdigit():
                c_lista.append(c)

            if len(c_lista) == 14:
                cnpj_teste = ''.join(c_lista)
                valido = self.cnpj_verificador_digito(cnpj_teste)

                if valido:
                    return cnpj_teste, True
                else:
                    c_lista = c_lista[1:]
        return None, False

        # testa se a string corresponde a um cnpj valido


    @staticmethod
    def cnpj_verificador_digito(String):
        # digito verificador 1
        peso1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        peso2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        i = 0
        soma1 = 0
        for n in String:

            if i == 12:
                break
            else:
                soma1 += int(n) * peso1[i]
            i += 1

        resto1 = soma1 % 11
        if resto1 == 0 or resto1 == 1:
            d1 = 0
        else:
            d1 = 11 - resto1

        String2 = String[0:12] + str(d1)

        j = 0
        soma2 = 0

        for n in String2:
            if j == 13:
                break
            else:
                soma2 += int(n) * peso2[j]
            j += 1

        resto2 = soma2 % 11
        if resto2 == 0 or resto2 == 1:
            d2 = 0
        else:
            d2 = 11 - resto2
        String3 = String2 + str(d2)
        if String3 == String:
            return True
        else:
            return False

