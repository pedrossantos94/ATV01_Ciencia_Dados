// Gerado por src/painel.py. Não edite à mão.
window.VISOES = {
 "mes_atual": "agosto",
 "mes_anterior": "julho",
 "ano": 2026,
 "visao_geral": {
  "cartoes": [
   {
    "metrica": "razao_per_capita",
    "rotulo": "Valor por habitante",
    "explicacao": "pequeno típico (R$ 14,87) ÷ médio (R$ 9,04)",
    "kpi": true,
    "valor": "1,6 vez",
    "variacao": "+0,8%"
   },
   {
    "metrica": "razao_contratos_10mil",
    "rotulo": "Contratos por habitante",
    "explicacao": "pequeno típico (2,98 por 10 mil) ÷ médio (0,40)",
    "kpi": true,
    "valor": "7,4 vezes",
    "variacao": "+5,9%"
   },
   {
    "metrica": "valor_mediano_contrato",
    "rotulo": "Contrato típico",
    "explicacao": "mediana, com empenhos e outros registros",
    "kpi": false,
    "valor": "R$ 2.175",
    "variacao": "+2,6%"
   },
   {
    "metrica": "num_contratos",
    "rotulo": "Contratos de saúde",
    "explicacao": "publicados no mês",
    "kpi": false,
    "valor": "29.919",
    "variacao": "+7,2%"
   },
   {
    "metrica": "municipios_com_contrato",
    "rotulo": "Municípios",
    "explicacao": "com contrato publicado no mês",
    "kpi": false,
    "valor": "1.949",
    "variacao": "-3,6%"
   }
  ],
  "graficos": [
   {
    "titulo": "O município pequeno típico contratou 1,6 vez o valor por habitante do médio",
    "subtitulo": "Valor contratado em saúde por habitante no município típico (mediana), em R$",
    "barras": [
     {
      "grupo": "Pequeno",
      "atual": 14.874572967427547,
      "atual_texto": "R$ 14,87",
      "anterior": 14.531555139427331,
      "anterior_texto": "R$ 14,53"
     },
     {
      "grupo": "Médio",
      "atual": 9.039379888661829,
      "atual_texto": "R$ 9,04",
      "anterior": 8.899406348397587,
      "anterior_texto": "R$ 8,90"
     },
     {
      "grupo": "Grande",
      "atual": 11.72113402875684,
      "atual_texto": "R$ 11,72",
      "anterior": 4.191286626384777,
      "anterior_texto": "R$ 4,19"
     }
    ]
   },
   {
    "titulo": "Por habitante, o pequeno típico fez 7,4 vezes os contratos do médio",
    "subtitulo": "Contratos de saúde por 10 mil habitantes no município típico (mediana)",
    "barras": [
     {
      "grupo": "Pequeno",
      "atual": 2.984526378621608,
      "atual_texto": "2,98",
      "anterior": 2.8635606879980275,
      "anterior_texto": "2,86"
     },
     {
      "grupo": "Médio",
      "atual": 0.40445439102650527,
      "atual_texto": "0,40",
      "anterior": 0.411037992836502,
      "anterior_texto": "0,41"
     },
     {
      "grupo": "Grande",
      "atual": 0.07634879693383231,
      "atual_texto": "0,08",
      "anterior": 0.07681942978473659,
      "anterior_texto": "0,08"
     }
    ]
   }
  ]
 },
 "origem": {
  "quantidade": {
   "titulo": "O pequeno típico fez 3 contratos para 13 mil habitantes; o médio, 4 para 97 mil",
   "subtitulo": "Município típico (mediana) em agosto. Cada quadrado é um contrato; cada ponto, mil habitantes",
   "unidades": [
    {
     "grupo": "Pequeno",
     "contratos": 3,
     "milhares": 13,
     "contratos_texto": "3",
     "habitantes_texto": "12.821"
    },
    {
     "grupo": "Médio",
     "contratos": 4,
     "milhares": 97,
     "contratos_texto": "4",
     "habitantes_texto": "97.139"
    }
   ]
  },
  "valor": {
   "titulo": "O contrato formal típico do pequeno vale menos: R$ 42.000, contra R$ 58.650 no médio",
   "subtitulo": "Valor do contrato típico (mediana), em R$, sem empenhos e outros registros",
   "barras": [
    {
     "grupo": "Pequeno",
     "atual": 42000.0,
     "atual_texto": "R$ 42.000",
     "anterior": 41400.0,
     "anterior_texto": "R$ 41.400"
    },
    {
     "grupo": "Médio",
     "atual": 58650.48,
     "atual_texto": "R$ 58.650",
     "anterior": 65000.215,
     "anterior_texto": "R$ 65.000"
    },
    {
     "grupo": "Grande",
     "atual": 221805.57,
     "atual_texto": "R$ 221.806",
     "anterior": 87000.0,
     "anterior_texto": "R$ 87.000"
    }
   ]
  },
  "portes": [
   "Pequeno",
   "Médio",
   "Grande"
  ],
  "tabela": [
   {
    "metrica": "Valor por habitante no município típico",
    "portes": [
     {
      "valor": "R$ 14,87",
      "variacao": "+2,4%"
     },
     {
      "valor": "R$ 9,04",
      "variacao": "+1,6%"
     },
     {
      "valor": "R$ 11,72",
      "variacao": "+179,7%"
     }
    ]
   },
   {
    "metrica": "Contratos por 10 mil habitantes no município típico",
    "portes": [
     {
      "valor": "2,98",
      "variacao": "+4,2%"
     },
     {
      "valor": "0,40",
      "variacao": "-1,6%"
     },
     {
      "valor": "0,08",
      "variacao": "-0,6%"
     }
    ]
   },
   {
    "metrica": "Contratos no município típico",
    "portes": [
     {
      "valor": "3",
      "variacao": "0,0%"
     },
     {
      "valor": "4",
      "variacao": "0,0%"
     },
     {
      "valor": "9",
      "variacao": "-25,0%"
     }
    ]
   },
   {
    "metrica": "População do município típico",
    "portes": [
     {
      "valor": "12.821",
      "variacao": "-1,2%"
     },
     {
      "valor": "97.139",
      "variacao": "-1,2%"
     },
     {
      "valor": "785.867",
      "variacao": "-3,1%"
     }
    ]
   },
   {
    "metrica": "Valor do contrato típico, só formais",
    "portes": [
     {
      "valor": "R$ 42.000",
      "variacao": "+1,4%"
     },
     {
      "valor": "R$ 58.650",
      "variacao": "-9,8%"
     },
     {
      "valor": "R$ 221.806",
      "variacao": "+154,9%"
     }
    ]
   },
   {
    "metrica": "Valor do contrato típico, com empenhos e outros",
    "portes": [
     {
      "valor": "R$ 1.385",
      "variacao": "+0,7%"
     },
     {
      "valor": "R$ 6.899",
      "variacao": "+5,4%"
     },
     {
      "valor": "R$ 60.378",
      "variacao": "+168,8%"
     }
    ]
   },
   {
    "metrica": "Fatia de Compras no valor",
    "portes": [
     {
      "valor": "43,7%",
      "variacao": "+3,7 p.p."
     },
     {
      "valor": "25,0%",
      "variacao": "+4,7 p.p."
     },
     {
      "valor": "12,9%",
      "variacao": "-46,8 p.p."
     }
    ]
   },
   {
    "metrica": "Contratos de saúde",
    "portes": [
     {
      "valor": "21.496",
      "variacao": "+5,6%"
     },
     {
      "valor": "7.261",
      "variacao": "+9,6%"
     },
     {
      "valor": "1.162",
      "variacao": "+25,6%"
     }
    ]
   },
   {
    "metrica": "Municípios com contrato de saúde",
    "portes": [
     {
      "valor": "1.517",
      "variacao": "-3,0%"
     },
     {
      "valor": "397",
      "variacao": "-6,4%"
     },
     {
      "valor": "35",
      "variacao": "+6,1%"
     }
    ]
   }
  ]
 },
 "estados": {
  "titulo": "Em 7 de 12 estados com dado suficiente, o pequeno superou o médio em julho e em agosto",
  "subtitulo": "Valor por habitante do pequeno típico ÷ o do médio típico. À esquerda da linha de 1, o pequeno contratou menos.",
  "minimo_municipios": 10,
  "inicial": "MA",
  "barras": [
   {
    "grupo": "MG",
    "atual": 4.126802788489738,
    "atual_texto": "4,13",
    "anterior": 2.609918169632086,
    "anterior_texto": "2,61"
   },
   {
    "grupo": "SP",
    "atual": 2.55190827744377,
    "atual_texto": "2,55",
    "anterior": 2.4007973305481385,
    "anterior_texto": "2,40"
   },
   {
    "grupo": "CE",
    "atual": 2.374227313839552,
    "atual_texto": "2,37",
    "anterior": 1.1349981623854504,
    "anterior_texto": "1,13"
   },
   {
    "grupo": "PA",
    "atual": 2.2407730808285655,
    "atual_texto": "2,24",
    "anterior": 1.252850788032239,
    "anterior_texto": "1,25"
   },
   {
    "grupo": "RS",
    "atual": 1.8059638757812653,
    "atual_texto": "1,81",
    "anterior": 1.2075686852452143,
    "anterior_texto": "1,21"
   },
   {
    "grupo": "BA",
    "atual": 1.7924467651222673,
    "atual_texto": "1,79",
    "anterior": 0.9863867156573334,
    "anterior_texto": "0,99"
   },
   {
    "grupo": "RJ",
    "atual": 1.686002353299568,
    "atual_texto": "1,69",
    "anterior": 7.433211159239554,
    "anterior_texto": "7,43"
   },
   {
    "grupo": "PE",
    "atual": 1.389520185806406,
    "atual_texto": "1,39",
    "anterior": 2.033218207068447,
    "anterior_texto": "2,03"
   },
   {
    "grupo": "SC",
    "atual": 0.8841561472727516,
    "atual_texto": "0,88",
    "anterior": 1.131191116320737,
    "anterior_texto": "1,13"
   },
   {
    "grupo": "MA",
    "atual": 0.8539919991776562,
    "atual_texto": "0,85",
    "anterior": 1.9098992699016233,
    "anterior_texto": "1,91"
   },
   {
    "grupo": "GO",
    "atual": 0.8415212254799137,
    "atual_texto": "0,84",
    "anterior": 3.403184781128589,
    "anterior_texto": "3,40"
   },
   {
    "grupo": "PR",
    "atual": 0.6476153617759289,
    "atual_texto": "0,65",
    "anterior": 4.876500186659346,
    "anterior_texto": "4,88"
   }
  ],
  "tabela": [
   {
    "uf": "AC",
    "nome": "Acre",
    "suficiente": false,
    "n_pequeno": 1,
    "n_medio": 1,
    "pequeno": "R$ 2,30",
    "medio": "R$ 3,31",
    "atual": null,
    "atual_texto": "0,69",
    "anterior": null,
    "anterior_texto": "0,45"
   },
   {
    "uf": "AL",
    "nome": "Alagoas",
    "suficiente": false,
    "n_pequeno": 4,
    "n_medio": 2,
    "pequeno": "R$ 2,77",
    "medio": "R$ 113,13",
    "atual": null,
    "atual_texto": "0,02",
    "anterior": null,
    "anterior_texto": "0,53"
   },
   {
    "uf": "AM",
    "nome": "Amazonas",
    "suficiente": false,
    "n_pequeno": 2,
    "n_medio": 2,
    "pequeno": "R$ 51,03",
    "medio": "R$ 20,20",
    "atual": null,
    "atual_texto": "2,53",
    "anterior": null,
    "anterior_texto": "3,47"
   },
   {
    "uf": "AP",
    "nome": "Amapá",
    "suficiente": false,
    "n_pequeno": 1,
    "n_medio": 0,
    "pequeno": "R$ 0,67",
    "medio": "–",
    "atual": null,
    "atual_texto": "–",
    "anterior": null,
    "anterior_texto": "–"
   },
   {
    "uf": "BA",
    "nome": "Bahia",
    "suficiente": true,
    "n_pequeno": 107,
    "n_medio": 28,
    "pequeno": "R$ 13,56",
    "medio": "R$ 7,56",
    "atual": 1.7924467651222673,
    "atual_texto": "1,79",
    "anterior": 0.9863867156573334,
    "anterior_texto": "0,99"
   },
   {
    "uf": "CE",
    "nome": "Ceará",
    "suficiente": true,
    "n_pequeno": 61,
    "n_medio": 28,
    "pequeno": "R$ 15,87",
    "medio": "R$ 6,69",
    "atual": 2.374227313839552,
    "atual_texto": "2,37",
    "anterior": 1.1349981623854504,
    "anterior_texto": "1,13"
   },
   {
    "uf": "ES",
    "nome": "Espírito Santo",
    "suficiente": false,
    "n_pequeno": 28,
    "n_medio": 9,
    "pequeno": "R$ 7,62",
    "medio": "R$ 3,89",
    "atual": null,
    "atual_texto": "1,96",
    "anterior": null,
    "anterior_texto": "1,51"
   },
   {
    "uf": "GO",
    "nome": "Goiás",
    "suficiente": true,
    "n_pequeno": 101,
    "n_medio": 16,
    "pequeno": "R$ 22,95",
    "medio": "R$ 27,27",
    "atual": 0.8415212254799137,
    "atual_texto": "0,84",
    "anterior": 3.403184781128589,
    "anterior_texto": "3,40"
   },
   {
    "uf": "MA",
    "nome": "Maranhão",
    "suficiente": true,
    "n_pequeno": 62,
    "n_medio": 10,
    "pequeno": "R$ 41,87",
    "medio": "R$ 49,03",
    "atual": 0.8539919991776562,
    "atual_texto": "0,85",
    "anterior": 1.9098992699016233,
    "anterior_texto": "1,91"
   },
   {
    "uf": "MG",
    "nome": "Minas Gerais",
    "suficiente": true,
    "n_pequeno": 181,
    "n_medio": 41,
    "pequeno": "R$ 18,04",
    "medio": "R$ 4,37",
    "atual": 4.126802788489738,
    "atual_texto": "4,13",
    "anterior": 2.609918169632086,
    "anterior_texto": "2,61"
   },
   {
    "uf": "MS",
    "nome": "Mato Grosso do Sul",
    "suficiente": false,
    "n_pequeno": 28,
    "n_medio": 5,
    "pequeno": "R$ 21,29",
    "medio": "R$ 11,80",
    "atual": null,
    "atual_texto": "1,80",
    "anterior": null,
    "anterior_texto": "1,10"
   },
   {
    "uf": "MT",
    "nome": "Mato Grosso",
    "suficiente": false,
    "n_pequeno": 13,
    "n_medio": 5,
    "pequeno": "R$ 24,97",
    "medio": "R$ 12,61",
    "atual": null,
    "atual_texto": "1,98",
    "anterior": null,
    "anterior_texto": "0,54"
   },
   {
    "uf": "PA",
    "nome": "Pará",
    "suficiente": true,
    "n_pequeno": 32,
    "n_medio": 23,
    "pequeno": "R$ 44,72",
    "medio": "R$ 19,96",
    "atual": 2.2407730808285655,
    "atual_texto": "2,24",
    "anterior": 1.252850788032239,
    "anterior_texto": "1,25"
   },
   {
    "uf": "PB",
    "nome": "Paraíba",
    "suficiente": false,
    "n_pequeno": 48,
    "n_medio": 7,
    "pequeno": "R$ 62,66",
    "medio": "R$ 54,66",
    "atual": null,
    "atual_texto": "1,15",
    "anterior": null,
    "anterior_texto": "0,73"
   },
   {
    "uf": "PE",
    "nome": "Pernambuco",
    "suficiente": true,
    "n_pequeno": 38,
    "n_medio": 14,
    "pequeno": "R$ 18,50",
    "medio": "R$ 13,32",
    "atual": 1.389520185806406,
    "atual_texto": "1,39",
    "anterior": 2.033218207068447,
    "anterior_texto": "2,03"
   },
   {
    "uf": "PI",
    "nome": "Piauí",
    "suficiente": false,
    "n_pequeno": 23,
    "n_medio": 3,
    "pequeno": "R$ 57,51",
    "medio": "R$ 5,69",
    "atual": null,
    "atual_texto": "10,10",
    "anterior": null,
    "anterior_texto": "1,25"
   },
   {
    "uf": "PR",
    "nome": "Paraná",
    "suficiente": true,
    "n_pequeno": 132,
    "n_medio": 24,
    "pequeno": "R$ 13,95",
    "medio": "R$ 21,53",
    "atual": 0.6476153617759289,
    "atual_texto": "0,65",
    "anterior": 4.876500186659346,
    "anterior_texto": "4,88"
   },
   {
    "uf": "RJ",
    "nome": "Rio de Janeiro",
    "suficiente": true,
    "n_pequeno": 19,
    "n_medio": 19,
    "pequeno": "R$ 14,02",
    "medio": "R$ 8,32",
    "atual": 1.686002353299568,
    "atual_texto": "1,69",
    "anterior": 7.433211159239554,
    "anterior_texto": "7,43"
   },
   {
    "uf": "RN",
    "nome": "Rio Grande do Norte",
    "suficiente": false,
    "n_pequeno": 41,
    "n_medio": 4,
    "pequeno": "R$ 11,54",
    "medio": "R$ 7,65",
    "atual": null,
    "atual_texto": "1,51",
    "anterior": null,
    "anterior_texto": "0,64"
   },
   {
    "uf": "RO",
    "nome": "Rondônia",
    "suficiente": false,
    "n_pequeno": 18,
    "n_medio": 6,
    "pequeno": "R$ 15,94",
    "medio": "R$ 13,32",
    "atual": null,
    "atual_texto": "1,20",
    "anterior": null,
    "anterior_texto": "1,89"
   },
   {
    "uf": "RR",
    "nome": "Roraima",
    "suficiente": false,
    "n_pequeno": 1,
    "n_medio": 1,
    "pequeno": "R$ 272,46",
    "medio": "R$ 19,66",
    "atual": null,
    "atual_texto": "13,86",
    "anterior": null,
    "anterior_texto": "–"
   },
   {
    "uf": "RS",
    "nome": "Rio Grande do Sul",
    "suficiente": true,
    "n_pequeno": 164,
    "n_medio": 28,
    "pequeno": "R$ 13,22",
    "medio": "R$ 7,32",
    "atual": 1.8059638757812653,
    "atual_texto": "1,81",
    "anterior": 1.2075686852452143,
    "anterior_texto": "1,21"
   },
   {
    "uf": "SC",
    "nome": "Santa Catarina",
    "suficiente": true,
    "n_pequeno": 261,
    "n_medio": 30,
    "pequeno": "R$ 9,07",
    "medio": "R$ 10,25",
    "atual": 0.8841561472727516,
    "atual_texto": "0,88",
    "anterior": 1.131191116320737,
    "anterior_texto": "1,13"
   },
   {
    "uf": "SE",
    "nome": "Sergipe",
    "suficiente": false,
    "n_pequeno": 11,
    "n_medio": 3,
    "pequeno": "R$ 11,62",
    "medio": "R$ 4,16",
    "atual": null,
    "atual_texto": "2,79",
    "anterior": null,
    "anterior_texto": "0,31"
   },
   {
    "uf": "SP",
    "nome": "São Paulo",
    "suficiente": true,
    "n_pequeno": 131,
    "n_medio": 86,
    "pequeno": "R$ 10,30",
    "medio": "R$ 4,03",
    "atual": 2.55190827744377,
    "atual_texto": "2,55",
    "anterior": 2.4007973305481385,
    "anterior_texto": "2,40"
   },
   {
    "uf": "TO",
    "nome": "Tocantins",
    "suficiente": false,
    "n_pequeno": 9,
    "n_medio": 2,
    "pequeno": "R$ 12,65",
    "medio": "R$ 15,61",
    "atual": null,
    "atual_texto": "0,81",
    "anterior": null,
    "anterior_texto": "6,56"
   }
  ]
 }
};
