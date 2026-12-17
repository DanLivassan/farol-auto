# Homologação local da Mesa de Sinistros

Na raiz do projeto, execute `uv sync --locked` e preencha o `.env` com as
chaves da OpenAI e do projeto Langfuse dedicado à gravação. Por padrão, o
estado fica em `results/desk/`. Para usar outro volume local, aponte
`FAROL_APP_DATA` para um diretório privado gravável.

```sh
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Abra [a mesa](http://127.0.0.1:8000) e
[o health check](http://127.0.0.1:8000/health). Execute um sinistro até a
revisão, pare o servidor com Ctrl+C e suba o mesmo comando para conferir
o estado. Use um único processo da aplicação durante a demonstração.


Configure valores distintos para `FAROL_OPERATOR_KEY` e `FAROL_AGENT_KEY`
no `.env`. Ao abrir a mesa, use o usuário `operator` e a chave de atendente.
O agente usa `agent` e a chave de agente no gateway. A autenticação HTTP
desta demonstração local é destinada ao loopback.


Para demonstrar as sessões separadamente, inicie o runtime em outro terminal:

```sh
uv run uvicorn app.runtime_api:app --host 127.0.0.1 --port 8765
```

As traces geradas pelo runtime podem ser filtradas pela sessão `desk-SIN-0002`.


Nas versões a partir da integração com o runtime, deixe **os dois processos**
ativos. Use o mesmo diretório `FAROL_APP_DATA` em ambos. A mesa usa
`http://127.0.0.1:8765` por padrão. Se trocar a porta do runtime, configure
`FAROL_RUNTIME_URL` no `.env` com o endereço local correspondente.


## Ensaio de ponta a ponta

1. Configure credenciais locais distintas e abra a mesa com o usuário
   `operator`. Em dois terminais, confira os health checks da mesa e do
   runtime antes de iniciar.
2. Gere dois pareceres avulsos para `SIN-0001` com os modelos de comparação
   e abra as traces. A ficha do caso apresenta os valores calculados em Python.
3. Abra `SIN-0002`, inicie o fluxo e confira o resultado. Se entrar em revisão,
   pare e reinicie o runtime usando o mesmo estado. Registre a aprovação ou
   devolução. Se o parecer for bloqueado, confira a evidência na trace.
4. Pergunte ao copiloto sobre documentos, depois faça uma pergunta complementar.
   Compare as fontes com a apólice do caso.
5. Ao final, encerre os dois processos com Ctrl+C. O SQLite fica no diretório
   configurado. Para outra gravação com uma fila nova, escolha outro diretório
   vazio. As traces continuam no projeto Langfuse usado para o ensaio.
