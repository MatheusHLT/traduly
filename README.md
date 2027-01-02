<p align="center"><img src="traduly.ico" width="96" alt="Ícone do Traduly"></p>

# Traduly

Tradutor de tela para Windows, com explicação por IA. Clique no botão flutuante **T** e leia a tradução por cima do jogo, artigo ou programa que está usando, sem copiar e colar.

## Funcionalidades
- Leitura da tela inteira ou de uma região desenhada com o mouse
- Tradução instantânea logo após marcar a região
- Detecção automática do idioma de origem
- Janela de tradução móvel e redimensionável, com local, tamanho e letra que podem ser fixados
- Botão **IA**: resumo em linguagem simples, significado de palavras e expressões e perguntas sobre o texto
- Tema claro ou escuro e opacidade do fundo ajustável
- Cópia do texto original
- Atalhos de teclado configuráveis, que funcionam com o jogo em foco

## Tecnologias
Python, PySide6 (Qt), API do Google Gemini, PyInstaller e Inno Setup.

## Baixar e instalar
Requisitos: Windows 10 (2004) ou 11, internet e uma chave gratuita do Google AI Studio.

Baixe o `Instalar-Traduly.exe` na [versão mais recente](https://github.com/MatheusHLT/traduly/releases/latest) e execute. Não precisa de Python nem de Inno Setup.

> O instalador não é assinado digitalmente, então o Windows pode exibir um aviso ou bloqueá-lo.

## Como gerar sua chave da IA
1. Acesse [aistudio.google.com/apikey](https://aistudio.google.com/apikey) e entre com sua conta Google.
2. Aceite os termos, se o site pedir.
3. Clique em **Create API key** (Criar chave de API). Se pedir um projeto, escolha um existente ou crie um novo.
4. Copie a chave gerada.
5. No Traduly, clique em **Chave da IA**, cole a chave e clique em **OK**.

A chave é pessoal: não a compartilhe nem publique.

## Como usar
1. Escolha os idiomas e, se quiser, selecione uma região.
2. Clique no **T** para traduzir. Arraste o botão para movê-lo.
3. Passe o mouse sobre o **T** para ver os atalhos:
   - **⚡** (esquerda): seleciona a região e traduz na hora
   - **⛶** (direita): seleciona a região
   - **✕** (direita, com tradução aberta): fecha a tradução
4. Em **•••**, ajuste tema e opacidade, use **Definir local e configurações fixas de tradução** para posição, tamanho e letras da caixa, e configure atalhos de teclado, inclusive o do **Modo IA**, que abre ou fecha a explicação e, sem tradução aberta, traduz e já abre a IA.

### Atalhos configuráveis
Em **•••**, clique no campo e aperte a tecla ou combinação desejada. O botão direito apaga o atalho.
- Traduzir
- Fechar tradução
- Tela Inteira
- Selecionar região
- Selecionar e traduzir
- Modo IA

## Privacidade e limitações
- A área capturada é enviada ao Google. No plano gratuito, o conteúdo pode ser usado para melhorar os produtos: evite dados sensíveis.
- A chave fica salva sem criptografia no registro do Windows do usuário.
- O plano gratuito tem limite de requisições.
- Jogos funcionam melhor em modo janela ou janela sem bordas. Em tela cheia, a interface pode apresentar falhas.

## Licença
Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).

## Autor
Desenvolvido por **Matheus Honorato Leite Teixeira**, estudante de Sistemas de Informação.

[LinkedIn](https://www.linkedin.com/in/matheus-honorato-lt/) · [GitHub](https://github.com/MatheusHLT)
