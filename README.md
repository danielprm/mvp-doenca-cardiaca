# MVP: Predição de Doença Cardíaca

MVP da pós-graduação em Engenharia de Software da PUC-Rio (disciplina *Engenharia de Sistemas de Software Inteligentes*).
Aplicação full stack simples: um modelo de machine learning embarcado em uma API Flask e um front-end em HTML/CSS/JavaScript puro, com teste automatizado (PyTest) que barra a implantação de um modelo pior.

**Aluno:** Carlos Daniel Rocha

## O problema e o dataset

As doenças cardiovasculares são a principal causa de morte no mundo. Identificar cedo os pacientes de maior risco ajuda a priorizar exames e acompanhamento. O modelo faz **classificação binária**: a partir de 11 dados clínicos, prevê se o paciente **tem (1)** ou **não tem (0)** doença cardíaca.

- **Dataset:** *Heart Failure Prediction* (fedesoriano, Kaggle, 2021), com 918 pacientes e 11 atributos de entrada. Está no repositório em `heart.csv`.
- **Modelo:** `Pipeline` do scikit-learn com pré-processamento (imputação pela mediana e padronização nos numéricos, one-hot nos categóricos) e `KNeighborsClassifier(n_neighbors=11, metric='manhattan')`.
- **Desempenho no conjunto de teste (184 pacientes nunca vistos no treino):** acurácia 0,870, precisão 0,861, recall 0,912, F1 0,886.
- **Notebook (treino e avaliação):** [Abrir no Google Colab](https://colab.research.google.com/github/danielprm/mvp-doenca-cardiaca/blob/main/MVP_Doenca_Cardiaca.ipynb) (arquivo `MVP_Doenca_Cardiaca.ipynb`).

> Resultado de um modelo de apoio à decisão. Não substitui avaliação médica.

## Arquitetura

```
 ┌─────────────┐   POST /predicao (JSON)   ┌──────────────────────────────┐
 │  Front-end  │ ────────────────────────► │  API Flask (flask-openapi3)  │
 │ HTML/CSS/JS │ ◄──────────────────────── │  valida com Pydantic         │
 └─────────────┘   { classe, diagnostico } │        │                     │
                                           │        ▼                     │
                                           │  Preditor ──► Pipeline .pkl  │
                                           │  (modelo embarcado, carregado│
                                           │   uma única vez)             │
                                           └──────────────────────────────┘
```

```
api/
├── app.py                 rotas (GET /, POST /predicao) e tratamento de erros
├── model/
│   ├── carregador.py      carrega o .pkl uma única vez (com verificação de SHA-256)
│   ├── preditor.py        monta o DataFrame e chama predict
│   ├── avaliador.py       calcula as métricas (usado pelo teste)
│   └── arquivos/          modelo_doenca_cardiaca.pkl e dados_teste.csv
├── schemas/               entrada (paciente) e saída (predição/erro), com Pydantic
└── tests/test_modelo.py   testes PyTest
front/                     index.html, styles.css, scripts.js
```

## Como rodar

Requer **Python 3.12** (o `scikit-learn` precisa estar na versão **1.6.1**, a mesma usada para gerar o `.pkl`). Os comandos abaixo são para o PowerShell, na raiz do repositório.

### 1. Ambiente virtual e dependências

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r api\requirements.txt
```

### 2. API

```powershell
cd api
python app.py
```

A API sobe em http://127.0.0.1:5000. A raiz (`/`) redireciona para a documentação Swagger em `/openapi`, onde dá para testar o `POST /predicao` (o corpo já vem preenchido com um exemplo). Também funciona com `flask --app app run`.

### 3. Front-end

Com a API rodando, abra o arquivo `front/index.html` no navegador (duplo clique). Clique em **Preencher exemplo** e depois em **Prever**.

**Alternativa, se o duplo clique não funcionar** (alguns navegadores bloqueiam requisições de páginas `file://`): sirva o front por HTTP, em outro terminal.

```powershell
cd front
python -m http.server 5500
```

Depois abra http://127.0.0.1:5500.

### 4. Testes

```powershell
cd api
python -m pytest -v
```

## Teste de desempenho e thresholds

O teste `api/tests/test_modelo.py` carrega o modelo e o `dados_teste.csv` e verifica uma métrica por teste (`test_acuracia`, `test_recall`, `test_precisao`, `test_f1`). Se alguma ficar abaixo do mínimo, o teste falha com uma mensagem dizendo qual requisito não foi atendido, e o modelo **não deve ser implantado**.

O enunciado pede que o próprio aluno estabeleça os requisitos de desempenho. Os limites foram escolhidos com base nos resultados do modelo no conjunto de teste do notebook (acurácia 0,870, recall 0,912), deixando uma pequena margem abaixo deles.

| Métrica | Mínimo | Obtido | Justificativa |
|---|---|---|---|
| Acurácia | 0,85 | 0,870 | Visão geral dos acertos. |
| **Recall** | **0,85** | 0,912 | A mais importante: um falso negativo manda um doente para casa sem tratamento. |
| Precisão | 0,80 | 0,861 | Falsos positivos geram exames extras, um custo menor, por isso o limite é mais baixo. |
| F1 | 0,85 | 0,886 | Equilíbrio entre precisão e recall. |

Há ainda testes que confirmam que o modelo aceita `NaN` em `Cholesterol` e `RestingBP` e que a rota `/predicao` responde 200 para um caso válido e 422 para um inválido (por exemplo, `Sex = "X"`).

## Como substituir o modelo

1. Copie o novo `.pkl` para `api/model/arquivos/modelo_doenca_cardiaca.pkl` (mantenha uma cópia do anterior).
2. Rode o PyTest:
   ```powershell
   cd api
   python -m pytest -v
   ```
3. Se algum teste de métrica falhar, o modelo é pior que o exigido: **não implante**, e volte ao modelo anterior.
4. Se os testes de métrica passarem, só o `test_hash_do_modelo_aprovado` deve falhar, avisando que o hash mudou. Calcule o SHA-256 do novo arquivo no Windows:
   ```powershell
   (Get-FileHash api\model\arquivos\modelo_doenca_cardiaca.pkl -Algorithm SHA256).Hash.ToLower()
   ```
5. Cole o resultado em `SHA256_ESPERADO`, no arquivo `api/model/carregador.py`, e rode o `pytest` de novo: todos os testes devem passar.

Sem o passo 5, a API se recusa a carregar o novo modelo (a verificação do hash acontece antes do `pickle.load`).

## Segurança e privacidade

- **Dados sensíveis (LGPD):** dados de saúde são dados pessoais sensíveis (LGPD, art. 5º, II). O dataset usado é público e sem identificadores, mas a aplicação foi pensada como se recebesse dados reais. Não há banco de dados: nada é armazenado.
- **Validação de entrada:** o Pydantic valida tipos, faixas (idade 1 a 120, colesterol 50 a 700 etc.) e categorias. Dados inválidos recebem HTTP 422 com mensagem clara. Erros internos retornam 500 sem stack trace.
- **Logs sem dados pessoais:** o log registra apenas que houve uma predição e qual foi a classe, nunca os dados do paciente.
- **Risco do `pickle`:** carregar um `.pkl` pode executar código arbitrário. Por isso a API carrega somente o arquivo local do projeto (nunca um caminho vindo da requisição) e confere o hash SHA-256 antes de carregar. O hash esperado fica no código e pode ser sobrescrito pela variável de ambiente `MODELO_SHA256`.
- **XSS no front-end:** o resultado e as mensagens de erro são inseridos na página com `textContent`, e não com `innerHTML`, para que nenhum texto vindo da API seja interpretado como HTML.
- **CORS e transporte:** o CORS está aberto porque a API roda localmente. Em produção, restringir as origens e usar HTTPS entre front e API.

### Anonimização (reflexão do notebook)

Se o modelo fosse treinado com dados reais de um hospital, estas técnicas se aplicariam ao conjunto de treino:

- **Supressão de identificadores:** remover nome, CPF, prontuário e endereço antes de qualquer análise. O modelo não precisa deles.
- **Generalização:** trocar a idade exata por faixas (40–49, 50–59) quando a precisão não for necessária, dificultando a reidentificação.
- **Perturbação:** arredondar valores como colesterol e pressão para múltiplos de 5, preservando o padrão estatístico.
- **Supressão de registros raros:** remover pacientes com combinações raras de atributos (por exemplo, uma única mulher de 28 anos com determinado perfil), que poderiam ser reidentificados.
- **Pseudonimização:** quando for preciso ligar o registro ao paciente, usar um código no lugar da identificação e guardar a tabela de correspondência separada e protegida.

Também vale a minimização: usar só os atributos necessários para a finalidade declarada e ter base legal adequada (consentimento ou tutela da saúde).

## Vídeo de demonstração

Link do vídeo: _(adicionar aqui)_
