# Como testar no WhatsApp de Verdade

Para que a Meta (WhatsApp) consiga "enxergar" sua aplicação FastAPI que está rodando no `localhost:8000`, você precisará seguir estes 3 passos simples usando o Ngrok e o Meta for Developers.

## Passo 1: Expor o seu servidor local para a internet (Ngrok)
1. Baixe o [Ngrok](https://ngrok.com/) e instale no seu computador.
2. Com seu servidor FastAPI rodando (usando `uvicorn app.main:app --reload`), abra um novo terminal.
3. Execute o comando: `ngrok http 8000`.
4. O Ngrok vai gerar uma URL segura parecida com `https://xyz123.ngrok.app`. **Copie essa URL!** O endereço final do seu webhook será `https://xyz123.ngrok.app/api/v1/webhooks/`.

## Passo 2: Criar o App na Meta for Developers
1. Acesse o portal [Meta for Developers](https://developers.facebook.com/).
2. Crie um novo aplicativo, selecione **"Outros"** (ou "Empresa") e depois adicione o produto **"WhatsApp"**.
3. Na seção de Configuração do Webhook dentro do painel do WhatsApp:
   * Cole a URL do Ngrok que geramos no passo anterior (com o sufixo `/api/v1/webhooks/`).
   * No campo de Token de Verificação (Verify Token), cole o valor exato `my_secure_token_123` (pois é o valor que codificamos no arquivo webhooks.py na variável `VERIFY_TOKEN`).
   * A Meta fará um request `GET` imediato (como implementamos na rota) para validar a propriedade.
   * Por fim, clique em "Gerenciar inscrições do Webhook" e selecione a flag chamada `messages`.

## Passo 3: Configurar o Token de Envio (Ação de resposta)
1. No painel de "Configuração da API" do WhatsApp (na Meta), você verá um número de telefone de testes gerado pela própria Meta, e um **Token de Acesso Temporário**.
2. O webhook que implementamos já __recebe__ as mensagens pelo método POST. Para __responder__, será necessário utilizar a biblioteca `httpx` (ou `requests`) para fazer um POST na Graph API da Meta (URL: `https://graph.facebook.com/v19.0/NU_TELEFONE_ID/messages`) enviando o seu payload e esse token temporário no cabeçalho Header `Authorization: Bearer <TOKEN>`.
3. Adicione o seu número de WhatsApp pessoal lá na lista de "destinatários" e mande uma mensagem para o número da Meta. Os logs já começarão a piscar no seu terminal do FastAPI!
