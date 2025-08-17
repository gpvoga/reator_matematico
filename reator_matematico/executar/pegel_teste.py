# from forecast.ajuste_exponencial.modelo_pegel import modelo_pegel
#
# g = modelo_pegel()
#
# vetor = {"valor": [11, 22, 33, 44, 55, 66, 77, 66, 55, 54, 44, 33, 37, 45, 48, 56, 60]}

# g = modelo_pegel()
#
# r_a1 = g.media_a1(vetor, pos='valor', Parametros={'alfa': 0.9})
# print(vetor['valor'])
# print('a1', r_a1)
#
# r_a2 = g.media_a2(vetor, pos='valor', Parametros={'alfa': 0.5, 'gama': 0.5, 'periodo': 3})
# print(vetor['valor'])
# print('a2', r_a2)
#
# r_a3 = g.media_a3(vetor, pos='valor', Parametros={'alfa': 0.5, 'beta': 0.5, 'gama': 0.5, 'periodo': 3})
# print(vetor['valor'])
# print('a3', r_a3)
#
# r_b1 = g.media_b1(vetor, pos='valor', Parametros={'alfa': 0.5, 'beta': 0.5, 'gama': 0.5, 'periodo': 3})
# print(vetor['valor'])
# print('b1', r_b1)
#
# r_b2 = g.media_b2(vetor, pos='valor', Parametros={'alfa': 0.5, 'beta': 0.5, 'gama': 0.5, 'periodo': 3})
# print(vetor['valor'])
# print('b2', r_b2)
#
# r_b3 = g.media_b3(vetor, pos='valor', Parametros={'alfa': 0.5, 'beta': 0.5, 'gama': 0.5, 'periodo': 3})
# print(vetor['valor'])
# print('b3', r_b3)
#
#
# r_c1 = g.media_c1(vetor, pos='valor', Parametros={'alfa': 0.5, 'beta': 0.5, 'gama': 0.5, 'periodo': 3})
# print(vetor['valor'])
# print('c1', r_c1)
#
#
# r_c2 = g.media_c2(vetor, pos='valor', Parametros={'alfa': 0.5, 'beta': 0.5, 'gama': 0.5, 'periodo': 3})
# print(vetor['valor'])
# print('c2', r_c2)
#
#
# r_c3 = g.media_c3(vetor, pos='valor', Parametros={'alfa': 0.9, 'beta': 0.5, 'gama': 0.5, 'periodo': 3})
# print(vetor['valor'])
# print('c3', r_c3)
#
#

# r = g.modelo_pegel_lista(
#     vetor,
#     "valor",
#     ["media_a1", "media_a2"],
#     {"media_a1": {"alfa": 0.7}, "media_a2": {"alfa": 0.9, "gama": 0.59}},
# )
# print(r)
# for x in r:
#     print("funcao", r[x]["funcao"])
#     print("erro", x, r[x]["erro"])
#     print("desvio", x, r[x]["desvio"])
#     print("r2", x, r[x]["r2"])
#     print("corr", r[x]["corr"])
#     print("entropia", r[x]["entropia"])
#     print("  ")
