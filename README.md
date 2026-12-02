# ⚖️ JuriIA - Assistente Jurídico com Agentes Autônomos
 
O **JuriIA** é uma solução de automação jurídica inteligente desenvolvida para otimizar o atendimento ao cliente e a gestão de processos. O sistema utiliza Inteligência Artificial (LLMs) com a metodologia **RAG (Retrieval-Augmented Generation)** para fornecer respostas precisas sobre a empresa e **Agentes Autônomos** para interagir com ferramentas externas, como o Google Calendar.
 
▶️ **[Vídeo de apresentação e teste do projeto](https://youtu.be/ynSrh_bMNk8](https://youtu.be/ynSrh_bMNk8?si=eE9GI2T-ecoB1QKu)**
 
> ⚠️ Projeto de estudo e portfólio. Os documentos de exemplo são **fictícios** e a IA não substitui a revisão de um(a) advogado(a). Veja as [limitações conhecidas](#️-limitações-conhecidas).
 
---
 
## 🚀 Principais Funcionalidades
 
* **Atendimento Jurídico Inteligente**: Responde dúvidas sobre os documentos enviados (petições, contratos etc.) com base em RAG.
* **Chat com fontes**: o assistente consulta os documentos enviados e mostra os trechos usados na resposta ("Confira as fontes").
* **Análise de documentos**: gera um índice de risco (0 a 100), classificação e listas de erros de coerência, riscos jurídicos, problemas de formatação e *red flags* a partir de uma peça enviada.
* **Agendamento Autônomo**: o agente de secretaria verifica a disponibilidade no Google Calendar e cria reuniões entre 13h e 18h (fuso `America/Sao_Paulo`). Se a agenda falhar, as instruções do agente o orientam a **não confirmar** o horário.
* **Consulta Processual**: Busca automatizada de dados de processos judiciais na API pública do **DataJud (CNJ)**.
* **Memória de sessão**: o histórico das conversas fica salvo em banco de dados e é reaproveitado pelos agentes (as últimas 5 interações de cada conversa).
* **Canal WhatsApp** (via Evolution API): o webhook recebe a mensagem, aciona o agente de secretaria e devolve a resposta. O envio ao WhatsApp só acontece se você configurar uma instância própria da Evolution API; sem ela, o webhook responde apenas em JSON (útil para testar).
---
 
## 🛠️ Tecnologias Utilizadas
 
* **Linguagem**: Python 3.12.6 (recomendamos o uso de um ambiente virtual (venv) para isolar as dependências)
* **Framework**: Django
* **IA & Agentes**: Agno (agentes com *tools*), LangChain (análise estruturada) & Google Gemini (LLM)
* **Vetorização (RAG)**: LanceDB & Gemini Embeddings
* **APIs**: Google Calendar API, DataJud (CNJ) & Evolution API (WhatsApp)
* **Front-end**: templates Django com Tailwind CSS (carregado por CDN, é preciso ter internet)
* **Banco de dados**: SQLite
---
 
## 📋 Como Instalar e Rodar
 
> 💾 A instalação baixa vários GB (o projeto usa `torch` e `docling`) e pode levar de 10 a 20 minutos na primeira vez.
 
1. **Clone o repositório:**
```bash
git clone https://github.com/AntonioPROLucas/Projeto_JuriIA.git
cd Projeto_JuriIA
```
 
2. **Crie e ative o ambiente virtual:**
```bash
python -m venv venv
source venv/bin/activate   # No Windows: venv\Scripts\activate
```
 
3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```
 
4. **Configure as variáveis de ambiente:**
   Copie o modelo e preencha com as suas chaves (veja a tabela abaixo):
```bash
cp .env.example .env       # No Windows: copy .env.example .env
```
 
5. **Prepare o banco de dados:**
```bash
python manage.py migrate
```
 
6. **Execute o servidor:**
```bash
python manage.py runserver
```
   Acesse `http://127.0.0.1:8000/`.
 
### Variáveis de ambiente
 
| Variável | Para que serve | Obrigatória |
|---|---|---|
| `GOOGLE_API_KEY` | Chave do Google Gemini (LLM e embeddings). Gere no [Google AI Studio](https://aistudio.google.com/) | Sim |
| `SECRET_KEY` | Chave secreta do Django. Gere com `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` e coloque entre aspas simples | Sim |
| `DEBUG` | Use `True` no desenvolvimento local (com `False`, o servidor de desenvolvimento não carrega as imagens e os estilos) | Não (padrão `False`) |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por vírgula | Não (padrão `localhost,127.0.0.1`) |
| `GEMINI_MODEL` | Modelo do Gemini usado pelos agentes. Escreva só o nome, sem aspas | Não (padrão `gemini-2.5-flash`) |
| `GOOGLE_OAUTH_PORT` | Porta local usada na autorização do Google Calendar | Não (padrão `8765`) |
| `DATAJUD_API_KEY` | Chave de acesso à API pública do DataJud (disponível na documentação oficial do CNJ) | Para a consulta processual |
| `EVOLUTION_BASE_URL` | URL da sua instância da Evolution API | Só para o WhatsApp |
| `EVOLUTION_API_KEY` | Chave da sua instância da Evolution API | Só para o WhatsApp |
| `EVOLUTION_INSTANCE` | Nome da instância configurada | Só para o WhatsApp |
 
> No `.env`, cada linha tem o formato `NOME=valor`. Não coloque código Python nem espaços em volta do `=`.
 
### Google Calendar
 
O agendamento usa credenciais OAuth do Google:
 
1. Crie um projeto no Google Cloud e ative a **Google Calendar API**.
2. Configure a tela de consentimento OAuth e adicione o seu e-mail em **Usuários de teste**.
3. Gere as credenciais de aplicativo (OAuth) e salve o arquivo como `credentials.json` **na raiz do projeto**.
4. Na primeira execução, o navegador abre pedindo a autorização do Google e o arquivo `token.json` é criado.
Os dois arquivos estão no `.gitignore` e **nunca devem ser enviados ao GitHub**. Os eventos são criados no calendário `primary` da conta autorizada.
 
> ⏳ Se o app do Google Cloud estiver em modo de teste, o token expira em **7 dias**: apague o `token.json` e autorize de novo. Para evitar isso, mude o status de publicação do app para "Em produção" na tela de consentimento OAuth.
 
### Testando com o documento de exemplo
 
1. Crie uma conta e faça login.
2. Cadastre um cliente.
3. Na página do cliente, envie o PDF `exemplos/caso_teste_juridico.pdf` (documento **fictício**).
4. Abra o **Chat** do cliente e pergunte sobre o documento, por exemplo: *"Faça um resumo dos fatos da petição"*.
5. Clique em **"Confira as fontes"** para ver os trechos que a IA usou.
6. Abra a **análise** do documento e clique em **"Analisar Documento"** para gerar o índice de risco.
### Testando o agendamento (sem WhatsApp)
 
Com o servidor rodando e o Google Calendar configurado, envie uma requisição `POST` para `http://127.0.0.1:8000/ia/webhook_whatsapp/` (pelo Thunder Client, Postman ou `curl`) com este corpo JSON:
 
```json
{
  "data": {
    "key": { "remoteJid": "5581999990001@s.whatsapp.net" },
    "message": {
      "extendedTextMessage": {
        "text": "Olá, quero agendar uma reunião com o advogado amanhã às 14h. Meu nome é Cliente Teste."
      }
    }
  }
}
```
 
A resposta traz o texto do agente e o campo `enviado_whatsapp` (`false` sem a Evolution configurada). Envie `Confirmo.` com o **mesmo número** para continuar a conversa e confira o evento no Google Calendar. Cada número (`remoteJid`) mantém a sua própria conversa.
 
### Solução de problemas
 
| Sintoma | Causa provável e solução |
|---|---|
| Erro `429` / `RESOURCE_EXHAUSTED` | Limite diário do plano gratuito do Gemini. Aguarde o reset ou troque `GEMINI_MODEL` |
| `unexpected model name format` | `GEMINI_MODEL` com valor inválido. Use só o nome, como `gemini-2.5-flash`, ou deixe vazio |
| `invalid_grant`, `invalid_scope` ou agenda sem resposta | Token do Google expirado ou corrompido. Apague o `token.json` e autorize de novo |
| `WinError 10013` ao autorizar o Google | Porta ocupada. Mude `GOOGLE_OAUTH_PORT` para uma porta livre |
| `redirect_uri_mismatch` | Credencial do tipo "Aplicativo da Web": adicione `http://localhost:<porta>/` aos URIs de redirecionamento |
| Imagens e estilos não carregam | Use `DEBUG=True` no desenvolvimento local |
 
---
 
## 🏗️ Arquitetura do Sistema
 
O sistema foi desenhado para separar a camada de conhecimento (documentos) da camada de execução (agentes), garantindo que a IA consulte sempre a base de dados antes de realizar qualquer ação externa.
 
```mermaid
flowchart LR
    U[Advogado] -->|chat, upload e análise| D[Django]
    W[Cliente no WhatsApp] -->|mensagem| E[Evolution API]
    E -->|webhook| D
 
    D --> J[Agente JuriAi]
    D --> S[Agente Secretaria]
    D --> A[Análise de documentos<br/>LangChain]
 
    J --> K[(LanceDB<br/>base de conhecimento)]
    J --> DJ[DataJud CNJ]
    S --> C[Google Calendar]
    J --> G[Google Gemini]
    S --> G
    A --> G
    K -.embeddings.-> G
```
 
* **`usuarios/`**: cadastro, login, clientes e upload de documentos.
* **`ia/`**: agentes (`agents.py`), análise estruturada (`agent_langchain.py`), integração com o WhatsApp (`wrapper_evolution_api.py`) e as telas de chat, fontes e análise.
* **`core/`**: configurações do projeto Django.
* **`exemplos/`**: documento fictício para demonstração.

## 🎓 Créditos

Este projeto foi desenvolvido a partir do curso **[NOME DO CURSO]** da **Pythonando** ([link do curso]), que forneceu a ideia original e a estrutura inicial (Django, RAG e análise de documentos). O crédito da base pertence à equipe e aos instrutores. As adaptações e extensões estão listadas em [Origem e contribuições](#-origem-e-contribuições).
---
 
## 🙌 Origem e contribuições
 
Este projeto parte de um curso, e a base (estrutura Django, análise jurisprudencial, RAG com fontes e consulta ao DataJud) vem dele. As partes abaixo são minhas:
 
* Migração de LLM, embeddings e agentes do ChatGPT para o **Google Gemini**
* Integração com o **Google Calendar** (conta no Google Cloud, credenciais próprias, ajuste do fuso horário e das regras de agendamento)
* Webhook do WhatsApp com tratamento de erros (cota excedida, mensagens inválidas) e envio opcional pela Evolution API
* Modelo do Gemini e porta do OAuth configuráveis por variáveis de ambiente
* Página inicial com acesso ao login e ao cadastro
* Caso jurídico fictício para demonstração, adaptado por mim
* Ajuste das instruções dos agentes e simulação do webhook com o Thunder Client
* Imagens da interface
* README, ADR e vídeo de apresentação
---
 
## ⚠️ Limitações conhecidas
 
Este é um projeto de estudo, pensado para rodar localmente. Antes de qualquer uso real, falta:
 
* **Autenticação e isolamento de dados**: as rotas de chat e de análise não exigem login, e a base de conhecimento (RAG) não separa os documentos por cliente.
* **Webhook do WhatsApp**: não valida a origem da requisição, e o envio da resposta ao cliente não foi testado com uma instância real da Evolution API (o formato do corpo pode variar conforme a versão).
* **Agente de secretaria**: hoje só agenda. As instruções falam em consultar a base de conhecimento da empresa, mas ela ainda não está conectada ao agente.
* **Instância própria da Evolution API**: sem ela, o canal WhatsApp não funciona.
* **Cota do Gemini**: no plano gratuito, o limite diário de requisições é baixo (uma conversa de agendamento consome várias).
* **Testes automatizados**: ainda não existem.
---
 
## 📐 ADR 001: Escolha da Abordagem de Integração
 
**Contexto:** Necessidade de conectar o WhatsApp ao sistema de IA com o menor custo operacional possível.
 
**Opção A (Middleware n8n):** Reduz o esforço de codificação, mas introduz custos operacionais (mensalidade) e latência de rede.
 
**Opção B (Integração Direta via Django):** Aumenta o esforço de codificação inicial e depende do adapter `wrapper_evolution_api` (baseado no código do curso) e de uma instância própria da Evolution API, mas evita a mensalidade de um middleware e reduz a latência.
 
**Decisão:** Opção B.
 
**Consequência:** O sistema está mais acoplado, porém o custo operacional é baixo (apenas a infraestrutura do servidor principal e da Evolution API) durante a fase de validação do produto.
 
---
 
## 📝 Licença
 
Este projeto está sob a licença MIT. Sinta-se à vontade para utilizar, aprender e contribuir!
 
