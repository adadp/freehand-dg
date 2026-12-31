# Freehand DG: visão geral e manual

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Este manual tem quatro partes: o que é o Freehand DG, o que a edição para Windows adiciona, alguns fluxos de trabalho recomendados e breves notas de solução de problemas. Ele descreve o FreeHand v0.2.2 upstream e o Freehand DG 0.2.2-win.4. Para mudar o idioma do manual, acesse **Configurações → Aparência → Idioma**, selecione um dos vinte idiomas e reabra **Ajuda → Manual do Freehand DG** (F1).


> Desfazer e retroceder com restauração de arquivos protegem os arquivos ignorados preexistentes quando as regras de exclusão do Git ou as branches mudam. A saída padrão de Alterações não expõe seu conteúdo. Checkpoints históricos sem evidências suficientes preservam arquivos ambíguos ou recusam a restauração; a ausência do registro de fim do turno impede a restauração. Faça backup dos arquivos e examine as alterações propostas antes de restaurar. Se os checkpoints necessários ou o conteúdo salvo estiverem indisponíveis, a restauração de arquivos será recusada antes de modificar arquivos ou o histórico da conversa. Os checkpoints podem depender de objetos Git do projeto que podem desaparecer durante a limpeza do repositório; eles não substituem um backup. No Windows, a espera pelo checkpoint é limitada a dez segundos. Checkpoints concluídos e consumidos legitimamente por uma restauração bem-sucedida não impedem mais um Desfazer válido posterior. Se não for possível finalizar o histórico de restauração, novas restaurações de arquivos serão recusadas; os arquivos ou o histórico da conversa podem já ter sido alterados. Confira o espaço de trabalho e o histórico antes de desfazer novamente; não repita a restauração. Normalmente, um push tem como destino o nome da branch atual no remoto selecionado, mesmo quando ela acompanha uma branch com outro nome. Configurações explícitas upstream ou tracking são respeitadas. As confirmações de push e pull request mostram o destino exato do push, e Pull mostra a branch acompanhada. Snapshots ignoram downloads parciais comuns e arquivos individuais acima de 10 MiB. O orçamento de conteúdo alterado é de 100 MiB por turno; pouco espaço em disco pode impedir um ponto de restauração. Histórico limitado a 100 pontos por sessão, com expiração após 30 dias sem novo limite registrado. O DG mantém admissão por identificadores de arquivo verificados, proteção de caminhos ignorados e contra divulgação, verificações históricas e restauração a partir de conteúdo preparado. Um ponto descartado ou expirado não é um ponto consumido com sucesso; cobertura insuficiente exige recusa antes de alterar arquivos ou histórico da conversa.

## Conteúdo

1. [O que é o Freehand DG](#1-o-que-é-o-freehand-dg)
2. [Freehand DG para Windows](#2-freehand-dg-para-windows-adadpfreehand-dg)
3. [Fluxos de trabalho recomendados](#3-fluxos-de-trabalho-recomendados)
4. [Solução de problemas](#4-solução-de-problemas)

---

## 1. O que é o Freehand DG

O logotipo é animado quando a janela abre e quando você inicia uma nova conversa. Se o Windows solicitar movimento reduzido, o logotipo estático é exibido. Para verificar essa preferência, abra Configurações do Windows → Acessibilidade → Efeitos visuais → Efeitos de animação.

O Freehand DG é a compilação comunitária para Windows, mantida pela ADADP, do FreeHand, um ambiente de agente (agent harness) da Microsoft Research. Ele fornece a um modelo de fronteira uma breve descrição do ambiente (cerca de 200 palavras), uma única ferramenta (`bash`) e controle sobre seu próprio contexto. Você solicita algo e o modelo decide como fazer: quais arquivos ler, quais comandos executar e o que manter em memória.

Você pode usar o aplicativo de desktop do DG, a interface do navegador e a CLI integrada de três formas. Eles compartilham sessões e configurações quando iniciados com o mesmo diretório de dados do DG. Use o `freehand.exe` integrado ao DG se o Microsoft FreeHand também estiver no PATH:

- **Aplicativo de desktop:** uma janela com a conversa ao lado dos painéis **Arquivos (Files)**, **Alterações (Changes)**, **Git** e **Pré-visualização (Preview)**, além de um terminal retrátil.
- **Interface do navegador:** execute `freehand web` para abrir a mesma interface no navegador em `127.0.0.1`.
- **Interface de terminal:** execute `freehand` em uma pasta de projeto. `freehand -p "task"` executa uma tarefa sem interação.

### Como funciona uma conversa

```mermaid
flowchart TD
    U["Você: envia uma solicitação na conversa"] --> C["Freehand DG adiciona contexto: pasta, SO,<br/>AGENTS.md, lista de skills, nomes de servidores MCP"]
    C --> M["Modelo"]
    M -- "executa um comando bash" --> B["Shell: arquivos, git, testes, compilações"]
    B -- "freehand mcp call" --> X["Servidores MCP"]
    B -- "lê SKILL.md" --> S["Skills"]
    X --> B
    S --> B
    B -- "saída" --> M
    M -- "resposta" --> R["Resultado: resposta, arquivos alterados, diff"]
    R --> U
```

- **Pastas e projetos.** A barra lateral lista **Projetos**, as pastas em que você trabalhou, cada uma com suas sessões. **Conversas** guarda sessões sem projeto, que trabalham em uma pasta criada pelo Freehand DG em `~/.freehand-dg/workspaces/`. Na primeira vez em que você trabalha em uma pasta, o Freehand DG pergunta: *"Você confia nos arquivos desta pasta?"*. A resposta apenas decide se o `AGENTS.md` e as skills de projeto daquela pasta serão entregues ao modelo.
- **Modelos e serviços.** Você pode fazer login com um plano do ChatGPT ou usar uma chave de API. Os serviços incluem OpenAI, Anthropic, GitHub Copilot (experimental), Amazon Bedrock, Azure, Google Vertex AI e endpoints ou gateways compatíveis com OpenAI. `/model` ou o seletor de modelo ao lado do botão Enviar troca o modelo. Configurações → **Modelos** gerencia conexões salvas.
- **Ferramentas.** O modelo tem uma única ferramenta, `bash`, e constrói tudo o que precisa a partir dela. Ele acessa servidores MCP com `freehand mcp tools` e `freehand mcp call`.
- **Skills.** Uma skill é uma pasta com um arquivo `SKILL.md`. O modelo vê o nome, a descrição e o caminho de cada skill e lê o arquivo quando uma tarefa corresponde. Digitar `/NAME` pede ao modelo que use essa skill.
- **AGENTS.md.** Seu próprio `~/.freehand-dg/AGENTS.md` e os arquivos `AGENTS.md` de uma pasta confiável são adicionados à primeira mensagem.
- **Sem aviso de aprovação.** O Freehand DG não possui sandbox e nada pede permissão antes de executar um comando. Os comandos rodam com os privilégios da sua conta. Mantenha um limite em torno do Freehand DG, como um contêiner ou máquina virtual, para códigos em que você não confia. Um hook `pre_bash` em `config.json` pode recusar comandos e o desfazer (undo) pode restaurar arquivos.

### O que ele pode fazer

- Respostas em streaming, interrupção com **Esc** e envio de uma nova mensagem enquanto o modelo está trabalhando. Essa mensagem entra no próximo turno ou redireciona a resposta atual nos modelos GPT-6 da OpenAI.
- Desfazer (Undo) e retroceder (rewind). Os arquivos recebem um snapshot antes de cada mensagem sua, e **Desfazer estas alterações (Undo these)** ou `/undo` os restaura. A restauração exige um checkpoint válido e conteúdo salvo disponíveis.
- Visualização de diff do que mudou desde a última mensagem, com **Comentar / feedback (Comment / feedback)** em um arquivo. O comentário vai para o seu rascunho, não diretamente para o modelo.
- Git integrado: status, diff, preparação (stage), commits, branches, fetch, pull, push e pull requests com `gh`.
- Worktrees, terminal integrado e pré-visualização de arquivos e sites locais.
- Sessões: busca, renomeação, fixação, arquivamento, exportação como página web e lixeira com restauração.
- Novidades na v0.1.4: matemática aprimorada nas respostas, navegação entre imagens na pré-visualização e preservação das suas edições ao desfazer ou retroceder. Sessões ACP (`freehand acp`) permitem que editores e outras ferramentas controlem o Freehand DG com servidores MCP por sessão (funciona na compilação Windows desde a win.2). A interface do navegador não guarda mais o token de login em um cookie: a página o remove do endereço e o envia em um cabeçalho (upstream #289).

### Salvar uma conversa antes de enviar uma mensagem

Clique no título de uma nova conversa, pressione **F2** ou digite `/rename` para nomeá-la antes de enviar qualquer mensagem. Ela é salva localmente sem envio. Se um novo worktree do Git estiver na fila, limpe essa seleção primeiro antes de renomear uma conversa não enviada.

Nomeie ou fixe uma conversa e ela aparecerá em sua seção normal na barra lateral, em **Buscar (Search)** e em **Ir para qualquer lugar (Go anywhere)**. Uma conversa em branco intocada não fica no histórico. Conversas arquivadas continuam sendo encontradas pela busca. Uma conversa **Sem projeto (No project)** preserva sua pasta de trabalho original quando você copia ou move seu conteúdo para um projeto; abra-a em **Arquivos → Ações de pasta → Abrir pasta de trabalho (Open working folder)**.

### Seções de Configurações

| Seção | Para que serve |
|---|---|
| Geral | Comportamento das conversas, editor para abrir arquivos, notificações e, na compilação Windows, minimizar para a bandeja ao fechar, **Inicialização (Startup)** (iniciar maximizado ou em tela cheia) e **Atualizações (Updates)** (verificação e download automáticos) |
| Aparência | Tema (Sistema, Claro, Escuro e, na compilação Windows, CAB Parchment e Omarchy), fonte, densidade e idioma (vinte idiomas) |
| Atalhos de teclado | Personalize teclas para ações frequentes |
| Modelos | Modelo padrão, conexões e logins de contas |
| Contexto | Resumo automático opcional de conversas longas (desativado por padrão) |
| Servidores MCP | Adicione, teste e remova servidores MCP |
| Skills | Suas skills: instalar, importar, criar, editar e excluir |
| GitHub | Compilação Windows: gh, Git for Windows, login no GitHub e servidor MCP do GitHub |
| Uso | Custo estimado a partir do consumo de tokens |
| Espaços de trabalho (Workspaces) | Pastas que o Freehand DG cria para conversas sem projeto |
| Lixeira | Conversas excluídas |
| Sobre | Versão, status do serviço e (na compilação Windows) **Novidades (What's new)** |
| Manual do Freehand DG | Compilação Windows: abre este manual em sua própria janela |

### Atalhos e comandos de barra

| Tecla (aplicativo / navegador) | Ação |
|---|---|
| `Ctrl+N` | Nova sessão |
| `Ctrl+O` (aplicativo) | Abrir pasta |
| `Ctrl+K` | Ir para qualquer lugar / buscar sessões |
| `Ctrl+B` | Mostrar ou ocultar barra lateral |
| `Ctrl+,` | Configurações |
| `Ctrl+F`, `Ctrl+G` | Buscar na conversa, próxima ocorrência |
| `Alt+1` … `Alt+3` (aplicativo) | Painéis Arquivos, Git, Terminal |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Enviar / nova linha / enfileirar próxima mensagem |
| `Esc` | Parar o modelo |

| Comando de barra | Ação |
|---|---|
| `/new`, `/resume`, `/rename` | Iniciar, retomar ou renomear uma sessão |
| `/model`, `/effort` | Trocar modelo ou nível de esforço de raciocínio |
| `/diff`, `/undo` | Ver alterações, restaurar arquivos |
| `/mcp`, `/skills` | Abrir configurações de Servidores MCP ou Skills |
| `/login`, `/settings`, `/help` | Fazer login, abrir Configurações, listar comandos |
| `/NAME` | Pedir ao modelo que use a skill NAME |

A interface de terminal adiciona mais teclas e comandos, incluindo `/init`, `/review` e `/export`; `?` e `/help` listam todos.

---


## 2. Freehand DG para Windows (adadp/freehand-dg)

> Freehand DG é uma edição para Windows do FreeHand da Microsoft mantida de forma independente pela ADADP AI LTD. A ADADP não é afiliada à Microsoft. A Microsoft não patrocina nem endossa esta edição.

O Microsoft FreeHand oferece suporte a macOS e Linux. A [prévia v0.2.0](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) também inclui um instalador nativo oficial para Windows x64, CLI e interface web; veja o [guia do Windows](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). Compilar a partir do código-fonte é opcional.

O Freehand DG 0.2.2-win.4 é uma edição independente para Windows baseada na versão upstream v0.2.2. Ambas as edições nativas usam Git for Windows sem WSL. O DG adiciona o Delivery Guard opcional, evidências verificáveis de entrega e registros de aprovação humana, uma interface em vinte idiomas com suporte ao layout da direita para a esquerda em hebraico e árabe, temas extras, manuais localizados e melhorias próprias de desktop e atualização no Windows. Relate bugs específicos do DG em [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues) e bugs do Microsoft FreeHand no projeto upstream.

**Importante para atualizações:** o Freehand DG 0.2.2-win.4 usa `%USERPROFILE%\.freehand-dg`, separado do `%USERPROFILE%\.freehand` do Microsoft FreeHand. Atualizar a partir de versões antigas do DG inicia um perfil de dados limpo, a menos que a nova pasta principal já exista. Conversas antigas, rascunhos, skills, configurações e dados de login não são movidos nem excluídos. Apenas o idioma e o tema salvos do aplicativo de desktop são levados para uma pasta principal padrão do DG ausente; configurações existentes na nova pasta e perfis com substituição explícita não são sobrescritos. Uma lista de conversas vazia não significa perda de dados. Mantenha sua pasta antiga e um backup. Uma variável `FREEHAND_HOME` explícita substitui o padrão; não aponte as duas edições para a mesma pasta de dados. O diretório compartilhado `~/.agents/skills`, o Gerenciador de Credenciais do Windows e credenciais externas de Git/GitHub não são isolados por essa pasta principal; perfis não padrão explícitos não descobrem skills compartilhadas.

**Antes de atualizar a partir da 0.1.6-win.4:** enquanto ainda estiver na instalação original do DG com o perfil de dados original, exporte em HTML as conversas necessárias (incluindo resumos de recibos do host). Para evidências seladas do Delivery Guard, use também Evidence → Export para salvar o relatório Markdown. Essas são cópias de referência, não perfis importáveis nem logs completos de recibos; revise-as antes de compartilhar. Feche ambas as edições e faça um backup privado da pasta de dados antiga e das preferências de desktop do DG. Não copie `auth.json`, credenciais ou toda a pasta antiga para o novo perfil, nem aponte as duas edições para a mesma pasta principal. Para reverter, feche o DG e reinstale o instalador antigo verificado em seu local original; mantenha ambas as pastas de dados e use a pasta antiga apenas após confirmar que o Microsoft FreeHand não a está utilizando. Se precisar acessar dados antigos após atualizar, preserve o original e teste a recuperação primeiro em uma cópia separada. As etapas testadas de coexistência e recuperação estão documentadas nas [verificações de coexistência e recuperação](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md).

### Instalação

1. **Git for Windows é obrigatório.** Instale-o na etapa opcional do Setup ou siga [Configuração do Git for Windows](#configuração-do-git-for-windows-obrigatória) abaixo.
2. **Baixe** `Freehand-DG-Windows-<version>-x64-Setup.exe` (versões anteriores à 0.1.6-win.4 usavam `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) e `SHA256SUMS.txt` na [última versão](https://github.com/adadp/freehand-dg/releases/latest).
3. **Verifique seu download:** execute `Get-FileHash .\Freehand-*-Windows-*.exe` no PowerShell e compare o hash com a linha desse arquivo em `SHA256SUMS.txt`.
4. **Execute o instalador após a verificação.** Mesmo um instalador assinado digitalmente pode acionar o SmartScreen. Confira o editor, o status de assinatura esperado e a soma de verificação na página da versão no GitHub. O Setup oferece instalação por usuário com seletor de pasta. Na versão 0.2.2-win.4, uma nova instalação por usuário usa `%LOCALAPPDATA%\Programs\freehand-dg` por padrão. As atualizações preservam uma pasta de instalação DG válida e separada. Nunca selecione o diretório `freehand-desktop` da Microsoft. Se o Setup indicar uma instalação mista ou um registro antigo não resolvido, interrompa o processo e obtenha orientações de recuperação; não remova nenhum dos perfis. Conclua o trabalho ativo e saia do Freehand DG; seu serviço em segundo plano pode continuar ativo até ficar ocioso. O Setup e a desinstalação recusam a operação enquanto o executável ou o backend do DG estiver em execução, em vez de forçar seu encerramento.
5. **Inicie o Freehand DG** pelo menu Iniciar quando o Git for Windows estiver pronto e faça login. (Atualizações podem manter um atalho gerenciado existente se o novo nome já estiver em uso.)

### Configuração do Git for Windows (obrigatória)

O Freehand DG usa tanto **Git** quanto **Git Bash** para repositórios, rastreamento de alterações de arquivos e comandos de shell. O Git for Windows é obrigatório para que o Freehand DG funcione corretamente. Uma caixa de seleção opcional e desmarcada por padrão para instalar o Git aparece na última página do Setup em novas instalações quando o Git está ausente. Se ela aparecer, finalize o Setup do Freehand DG, conclua o instalador próprio do Git e então inicie o Freehand DG pelo menu Iniciar. Essa etapa usa o pacote WinGet `Git.Git` da fonte oficial `winget` de forma interativa para que você possa revisar cada opção, sem atualizações automáticas. O WinGet é um catálogo mantido pela Microsoft, não pelo projeto Git for Windows. Se o WinGet não estiver disponível, use o [download oficial do Git for Windows](https://git-scm.com/download/win). Cancelar, estar offline ou pular não desfaz a instalação do Freehand DG. Instale o Git antes de usar o Freehand DG. Se o Git estiver apenas parcialmente configurado, siga o guia abaixo em vez de reinstalar às cegas.

Quando o instalador do Git mostrar várias opções, use estas recomendações. Os textos exatos podem variar levemente conforme a versão do instalador; veja a [referência oficial de opções da GUI](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Página do Setup | Opção recomendada | Motivo |
|---|---|---|
| Local / componentes | Mantenha o local padrão do Git for Windows e os componentes padrão, incluindo o Git Bash. Atalhos, Git GUI, associações de arquivos e Git LFS ficam a seu critério. | A detecção padrão funciona; o bash do WSL não é substituto. |
| Editor padrão | Nano ou Visual Studio Code / seu editor preferido, se já instalado. | Escolha um editor confortável para mensagens de commit; Vim não é obrigatório. |
| Nome da branch inicial | Substituir por `main`. | Afeta apenas novos repositórios; branches existentes não mudam. |
| PATH | **Git from the command line and also from 3rd-party software** (opção do meio, obrigatória para uso confiável do Freehand DG). | O Freehand DG precisa de `git.exe` no PATH; evite substituir globalmente comandos do sistema Windows por ferramentas Unix. |
| Executável SSH | OpenSSH integrado (Bundled OpenSSH). | Funciona sem configuração SSH separada. Configurações SSH gerenciadas existentes podem usar OpenSSH externo. |
| Transporte HTTPS | Biblioteca nativa Windows Secure Channel (Schannel); OpenSSL também é suportado. | Usa o repositório de certificados confiáveis do Windows, especialmente útil em PCs corporativos. Nunca desative a verificação TLS. |
| Finais de linha | Checkout as-is, commit Unix-style line endings (recomendado para código multiplataforma). | Evita conversões indesejadas; sempre respeite o `.gitattributes` do repositório e as regras do projeto. |
| Terminal do Git Bash | MinTTY (padrão) ou console do Windows, conforme sua preferência. | Afeta apenas sua janela interativa do Git Bash, não o terminal interno do Freehand DG. |
| Comportamento padrão do `git pull` | Only ever fast-forward (recomendado). | Se as branches divergirem, o Git para e pede que você decida, sem fazer merge ou rebase silenciosamente. |
| Auxiliar de credenciais | Git Credential Manager. | Login seguro pelo navegador quando necessário. O GitHub CLI é separado e opcional; nunca cole segredos em chats. |
| Opções extras / experimentais | Ative o cache do sistema de arquivos; mantenha links simbólicos desativados, a menos que seu projeto exija explicitamente e o host dê suporte. Mantenha as opções experimentais no padrão. | Evita alterações adicionais no Windows e requisitos extras de permissão. |

Feche e reabra seu terminal após o Git Setup. Em uma **nova janela do PowerShell**, verifique:

```powershell
git --version
where.exe git
```

Em seguida, abra o **Git Bash** no menu Iniciar e execute:

```bash
bash --version
git --version
```

Ambas as verificações devem exibir números de versão. Se o PowerShell não encontrar o Git, execute novamente o instalador do Git e escolha a opção do meio de PATH, ou fale com o administrador. Se o Git Bash estiver ausente, instale a distribuição padrão do Git for Windows. Reinicie o Freehand DG e confira **Configurações → GitHub → Ferramentas**. Siga as políticas aprovadas de instalação e segurança da sua organização. O instalador e o desinstalador do Freehand DG nunca modificam nem excluem configurações do Git, repositórios, credenciais ou instalações do Git existentes.

### Como as atualizações chegam

A verificação automática de novas versões da Microsoft (`watch-upstream`) está desativada no momento. Sempre que a ADADP publica uma versão do DG no GitHub, o aplicativo de desktop pode verificá-la e baixá-la conforme suas configurações.

```mermaid
flowchart TD
    RL["ADADP publica uma versão do Freehand DG no GitHub"]
    RL --> A["O app verifica em silêncio 15 s após iniciar<br/>e a cada hora (se o interruptor estiver ligado),<br/>ou via Ajuda → Verificar atualizações…"]
    A --> Q{"Há uma versão<br/>mais recente?"}
    Q -- "não" --> Z["Nada é exibido<br/>(a janela de atualização mostra: Você está atualizado)"]
    Q -- "sim" --> D{"Download em segundo<br/>plano ativado?"}
    D -- "não" --> AV["Aviso: Atualização disponível.<br/>Baixar"]
    AV --> V
    D -- "sim" --> V["Download silencioso, verificação SHA-512<br/>com latest.yml"]
    V --> RS["Aviso: Atualização pronta.<br/>Reiniciar para atualizar"]
    RS --> IN["Instala ao reiniciar ou sair<br/>quando o serviço em segundo plano puder parar"]
    IN --> WN["Primeira inicialização da nova versão:<br/>Novidades abre uma vez"]
```

O aplicativo lê apenas versões de adadp/freehand-dg e nunca acessa feeds de versões da Microsoft. Desde a 0.1.5-win.3 ele se atualiza como aplicativos de desktop comuns: verifica e baixa em silêncio e exibe um aviso discreto acima do rodapé da barra lateral quando pronto; **Reiniciar para atualizar** instala a atualização, que também pode ser instalada ao sair do Freehand DG. Configurações → **Geral** → **Atualizações** tem dois interruptores (**Verificar atualizações automaticamente**, **Baixar atualizações automaticamente em segundo plano**), ambos ligados por padrão. **Ajuda → Verificar atualizações…** abre uma janela de atualização dedicada exibindo a verificação, a nova versão e notas, o progresso do download e **Reiniciar para atualizar**.

Com o download automático desligado, o aviso mostra **Atualização disponível** com **Baixar**. Na janela de atualização, **Mais tarde** mantém a atualização baixada até o próximo reinício ou saída. Após uma atualização, **Novidades (What's new)** abre automaticamente uma vez — a mesma janela de **Ajuda → Novidades**, com todas as versões listadas à esquerda e a mais recente selecionada (veja a tabela abaixo).

### Fechar o Freehand DG e atualizar com segurança

- **Minimizar** (`–`) mantém o Freehand DG na barra de tarefas. **Fechar** (`X`) oculta a janela na bandeja do sistema por padrão. Clique no ícone da bandeja para restaurá-la. Se você desativar **Minimizar para a bandeja ao fechar** em Configurações → **Geral**, fechar a última janela encerra o aplicativo de desktop.
- **Arquivo → Sair completamente do Freehand** (Ctrl+Q) ou a mesma opção na bandeja salva os rascunhos e para o serviço ocioso. Conclua primeiro as tarefas ativas e feche os terminais integrados, que impedem a saída completa.
- O serviço para por padrão após **10 minutos de inatividade**. Ele não está inativo enquanto uma tarefa de conversa estiver rodando, um terminal estiver aberto ou uma página do Freehand DG estiver escutando atualizações, inclusive em outra aba do navegador. Fechar a janela do app não inicia um temporizador fixo de 10 minutos.
- Antes de atualizar, conclua tarefas ativas, salve rascunhos e trabalhos no terminal e feche terminais e outras páginas do Freehand DG desnecessárias. Para atualizar pelo app, use **Reiniciar para atualizar**; uma atualização baixada também pode ser instalada ao sair. O Freehand DG adia a instalação se o serviço estiver ocupado ou não puder parar com segurança.
- Para uma atualização manual, use **Arquivo → Sair completamente do Freehand** ou a mesma opção na bandeja antes de executar o instalador. Adie a atualização se o serviço continuar ativo; não force o encerramento para contornar o aviso.
- **Atualizando para a edição baseada na 0.2.0:** leia o aviso sobre a pasta principal separada no início desta seção antes de atualizar. Seu perfil de dados antigo não é migrado automaticamente.
- **Instalações mais antigas.** O nome do arquivo do instalador mudou na 0.1.6-win.4. Se você usa a 0.1.6-win.2 ou anterior, faça backup do perfil antigo primeiro e depois baixe, verifique e execute manualmente o instalador mais recente do DG.

### O que diferencia esta adaptação nativa

- **Git Bash.** Os comandos do modelo, `!commands` e hooks rodam no `bash.exe` do Git for Windows. O `bash.exe` do WSL nunca é usado. Dentro desse shell, caminhos do Windows têm o formato `/c/...`.
- **ConPTY.** O terminal integrado usa o ConPTY nativo do Windows vindo do upstream, sem pywinpty. Ele respeita `FREEHAND_TERMINAL_SHELL`, depois um `SHELL` suportado, Git Bash, PowerShell e por fim cmd. Esse terminal do usuário é separado da ferramenta Git Bash do agente.
- **ACP.** `freehand acp` funciona no Windows como no Linux e macOS: JSON-RPC sobre stdin e stdout. Como pipes do Windows não podem ser consultados via poll, uma thread em segundo plano lê stdin e as gravações são bloqueantes. O Python no Windows não tem sockets Unix, portanto o broker usado pelos comandos `freehand mcp` do modelo para falar com os servidores MCP da sessão escuta em uma porta loopback e cada solicitação carrega um segredo da pasta da sessão. Esses servidores iniciam ocultos em seu próprio grupo de processos e são encerrados com `taskkill /T`.
- **Consoles ocultos.** Processos em segundo plano (git, bash, hooks, servidores MCP) iniciam sem console para evitar janelas piscando. Desde a win.2, o inicializador de desktop também inicia sem nenhum console.

### Recursos adicionados na compilação para Windows

| Recurso | Onde fica | O que faz |
|---|---|---|
| GitHub | Configurações → **GitHub** | **Ferramentas:** mostra se gh e Git for Windows estão instalados com suas versões e oferece **Instalar com winget…** após mostrar o comando e pedir confirmação.<br/>**Conta:** **Entrar com GitHub** executa `gh auth login --web --git-protocol https`. Exibe o código único com **Copiar código** e abre github.com/login/device. Depois de conectado oferece **Configurar credenciais do Git** (`gh auth setup-git`) e **Sair…**.<br/>**MCP:** um interruptor **Adicionar servidor MCP do GitHub** registra `https://api.githubcopilot.com/mcp/`. O cabeçalho é `Bearer ${gh:token}`, de modo que o Freehand DG solicita o token ao gh a cada vez e nunca o armazena. |
| Instalador MCP | Configurações → **Servidores MCP** → **Adicionar do registro / repositório** | Pesquisa o MCP Registry oficial ou aceita uma URL de repositório GitHub. Suporta npm (`npx`), PyPI (`uvx`), imagens Docker e servidores remotos (streamable HTTP, SSE). Nada é executado até sua confirmação. |
| Instalador de skills | Configurações → **Skills** → **Instalar…** | Lê um repositório GitHub, uma pasta `tree/<branch>/<path>` ou um arquivo `.zip`. Lista as skills encontradas, valida o front matter e instala cada uma por completo na sua pasta de skills ao clicar em **Instalar**. |
| Importar… | Configurações → **Skills** → **Importar…** | Para um único `SKILL.md`. Desde a win.3, escolher um `.zip` aqui abre a pré-visualização de Instalar…. Outros arquivos que não sejam texto são recusados com uma mensagem. O nome vem do front matter ou de um slug do nome do arquivo. |
| Minimizar para a bandeja ao fechar  |  Configurações → **Geral** | Por padrão, fechar oculta a janela na bandeja. Clique no ícone para restaurá-la; o menu permite mostrar e sair completamente, salvando rascunhos e parando o serviço ocioso. |
| Sobre | **Ajuda → Sobre o Freehand DG** | Janela própria com a versão da compilação, versão e commit do upstream, aviso de compilação não oficial, direitos autorais e links para repositório, licença e avisos de terceiros. Segue o tema e o idioma e fecha com `Esc` ou pelo botão fechar da barra de título. |
| Atualizações | Automáticas; **Ajuda → Verificar atualizações…**; Configurações → **Geral** → **Atualizações** | Verifica silenciosamente 15 segundos após iniciar e a cada hora enquanto aberto (e após acordar da suspensão), baixa em segundo plano e mostra **Atualização pronta → Reiniciar para atualizar** na barra lateral; também pode instalar ao sair. **Verificar atualizações…** abre a janela de atualização (verificando, atualizado, nova versão e notas, progresso, reiniciar ou erro). Dois interruptores, ambos ligados por padrão: verificação automática e download automático. |
| Inicialização | Configurações → **Geral** → **Inicialização** | Dois interruptores, ambos **desligados por padrão**: **Iniciar Freehand DG maximizado** e **Iniciar Freehand DG em tela cheia**. Aplicam-se no próximo início; a janela abre oculta na cor do tema e aparece já maximizada ou em tela cheia sem piscar. São mutuamente exclusivos: ligar um desliga o outro (se o arquivo de configurações tiver ambos ligados, tela cheia vence). `F11` sai de tela cheia. Lembra a última posição normal e redefine posições em monitores desconectados. |
| Novidades (What's new) | Abre sozinha na primeira inicialização após atualizar; **Ajuda → Novidades**; Configurações → **Sobre** → **Novidades** | Janela desenhada como Sobre e a janela de atualização (com tema, RTL em hebraico, sem piscar, fecha com `Esc` ou barra de título). Lista todas as versões à esquerda, com a mais recente no topo e selecionada; para a versão escolhida mostra duas seções: **mudanças do FreeHand original** (na primeira compilação baseada em cada versão do upstream) e **mudanças desta compilação Windows** (adicionado, alterado, corrigido). Tem o mesmo visual e comportamento tanto ao abrir após atualizar quanto pelos menus. **Mostrar novamente na próxima inicialização** vem sempre desmarcado ao abrir; fechar de qualquer forma marca as notas como vistas e elas só reaparecem se você marcar a caixa. Uma nova instalação não mostra nada. |
| Manual do Freehand DG | **Ajuda → Manual do Freehand DG** (`F1`) ou Configurações → **Manual do Freehand DG** → **Abrir manual** | Abre este manual em sua própria janela. Funciona offline: o visualizador Markdown e os diagramas Mermaid vêm embutidos no app e nada é baixado da internet. O índice lateral e links `#` rolam a página, links web abrem no navegador padrão e as cores acompanham o tema do app (sem piscar em branco). |
| Hebraico | Configurações → **Aparência** → **Idioma** → **עברית** | Traduz a interface (barra lateral, configurações, painéis, botões e textos de ajuda). Nomes como Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` e `AGENTS.md` permanecem em inglês. Os menus do app (File, Edit, View, Window, Help), o menu da bandeja, diálogos de atualização e recuperação e a janela **Sobre o Freehand DG** também seguem o idioma e se reconstroem na hora. Desde a 0.1.5-win.2 a página inteira flui da direita para a esquerda com a barra lateral à direita, trocando instantaneamente. Código, caminhos, terminais e diagramas permanecem da esquerda para a direita, e cada mensagem de chat segue seu próprio texto. O manual abre em hebraico (`FREEHAND-MANUAL.he.md`), da direita para a esquerda, voltando ao inglês se faltar. No seletor de modelos e no chip ao lado de Enviar, o ícone de marca do modelo mantém espaço antes do nome tanto em hebraico quanto em inglês. |
| Temas | Configurações → **Aparência** → **Tema** | Além de Sistema, Claro e Escuro: **CAB Parchment** (tema quente em tom de papel) e **Omarchy (Tokyo Night)** (tema azul escuro), ambos nas cores do aplicativo ADADP CAB. Estilizam a página, Configurações, menus suspensos, o manual com diagramas e Sobre. |

```mermaid
flowchart TD
    S["Configurações → Servidores MCP →<br/>Adicionar do registro / repositório"] --> Q["Pesquisar no MCP Registry<br/>ou colar URL de repositório GitHub"]
    Q --> C["Escolher um servidor"]
    C --> W["Escolher como executar:<br/>npx, uvx, docker ou remoto"]
    W --> F["Preencher configurações; segredos<br/>vão em campos de senha"]
    F --> P{"Runtime instalado?<br/>Node.js, uv, Docker"}
    P -- "não" --> WI["Instalar com winget…<br/>(após confirmação)"]
    WI --> RV
    P -- "sim" --> RV["Revisar e adicionar…: comando exato,<br/>origem e onde os segredos são salvos"]
    RV -- "cancelar" --> S
    RV -- "Adicionar e testar" --> ST["Segredos salvos no Gerenciador de<br/>Credenciais do Windows como Freehand/NAME"]
    ST --> CF["Servidor gravado em config.json;<br/>apenas nomes dos segredos"]
    CF --> TT["Teste: listar as ferramentas do servidor"]
```

### Atualização opcional de cache da Anthropic

No Windows, a atualização paga de cache fica desativada por padrão. Em uma sessão comum da Anthropic, renovar um cache de prompt durante um comando longo pode gerar cobranças do provedor mesmo que nenhuma resposta apareça. O total da sessão inclui esses custos e os rastreia separadamente. O Delivery Guard sempre desativa essas atualizações.

Para ativar, adicione `"cache_keepalive_s": 240` dentro do objeto JSON existente em `config.json`. Escolha um intervalo maior que zero e menor que 300 segundos. Use `0` ou `null` para desativar. Uma sessão salva pode preservar um intervalo explícito.

Exemplo de configuração com atualização de cache desativada:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Comece aqui.** Escolha **Experimentar o Delivery Guard** para simulações guiadas e claramente identificadas de código alterado e de um valor esperado alterado em um teste. Esses exemplos não criam chamadas ao modelo, arquivos ou decisões de entrega. Para uma revisão real, escolha **Revisar minhas alterações** e selecione um diff textual disponível no Git. Examine o requisito, o texto que será enviado e o fluxo antes de enviá-lo deliberadamente. Coloque as alterações pretendidas em staging antes de revisar um diff do índice.

Após uma revisão concluída, escolha **Ver evidências** e crie um selo para aquele recibo exato de revisão. Erros no formulário preservam a revisão selecionada e os campos preenchidos. A aprovação vinculada à revisão, a aprovação manual sem revisão e as decisões históricas têm rótulos distintos; uma verificação bem-sucedida não é aceitação. Se as evidências vinculadas mudarem, faça uma nova revisão e sele seu novo recibo. O horário da última verificação indica uma observação, não monitoramento contínuo. Verifique o estado atual antes de decidir. O reconhecimento aceita um achado específico sem resolvê-lo nem aprovar a entrega. O aviso opcional de Commit informa as últimas evidências registradas e a cobertura não verificada, sem executar uma nova análise na confirmação nem bloquear o Git.

[Assistir demonstração de revisão](https://freehand.adadp.com/#demo) (35 segundos) · [Assistir exemplo de faturamento](https://freehand.adadp.com/#evidence) (42 segundos)

No exemplo de faturamento, uma revisão cobre `return subtotal + tax`. Alguém remove `+ tax` antes que você sele a evidência. O Delivery Guard detecta a alteração e desativa **Registrar aprovação (Record approval)**. Revise o diff atualizado e sele um novo recibo antes de decidir. A resposta do modelo é roteirizada; a verificação local de evidências roda em um projeto Git de teste.

**Rota e recibo.** O indicador ao lado de Enviar (Send) mostra Chat comum (Regular chat), Review protegido (guarded Review) ou Probe, Work ou Verify locais. A pré-visualização de envio lista a conexão escolhida, o limite de tempo e o limite de tentativas; o cabeçalho não faz parte do corpo de Review. O host verifica tudo novamente ao enviar. Um comando bloqueado ou malformado mantém seu rascunho intacto. O recibo separa tentativas permitidas, reservadas e enviadas, limpeza local, consumo observado e aceitação em HOLD. Consumo indisponível aparece como Unknown. A ação Git "Review selected diff" abre uma pré-visualização explícita de revisão; adicione seu requisito e confira o texto selecionado e o lado antes de enviar. Se o diff mudou, atualize e selecione novamente. Copiar (Copy) preserva um rascunho ocupado. Alterações desde o último ponto de controle (Changes since last checkpoint) compara com o ponto de controle da conversa, não com o status do Git; edições manuais são incluídas. Use "Ver alterações do Git" (View Git changes) para alterações do repositório. O nome de exibição Freehand DG não altera a identidade existente do produto nem do perfil.

Clique no escudo **Delivery Guard** ao lado de **Anexar (Attach)**. O painel explica **Probe**, **Review**, **Work** e **Verify**. O escudo abre em Probe, uma verificação local de capacidade. Escolher `/adadp-delivery-guard` no menu de barra abre o mesmo painel sem enviar. Expanda **Parâmetros e limites (Parameters and limits)** para ver ambas as formas de Probe. **Inserir exemplo (Insert example)** preenche uma caixa de texto vazia elegível sem enviar; edite o exemplo e clique explicitamente em **Enviar (Send)**. Se a caixa contiver texto (mesmo espaços), um anexo ou estiver ocupada, use **Copiar (Copy)**. Abrir ou fechar o painel nunca ativa o Guard nem altera seu rascunho.

Use o Delivery Guard para revisar um plano, detectar requisitos omitidos ou testar e verificar uma pequena edição de texto sem alterar arquivos. Ele vem integrado e desativado por padrão. Apenas um comando enviado diretamente por você pela caixa de chat o aciona. O chat comum não muda; cada comando vale para um único turno.

**Comece com Probe.** Cole uma destas linhas sozinha. Ela verifica a capacidade local sem chamadas ao modelo. A segunda forma funciona mesmo quando sugestões de barra não estão disponíveis.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Revisar texto (Review).** Comece o comando no primeiro caractere, separe parâmetros por espaços e escreva sua solicitação na linha seguinte. O host envia seu texto de revisão com instruções fixas, sem conversa anterior, instruções do projeto ou anexos. Ele usa sua conexão de modelo habitual do Freehand DG. Tenta no máximo uma chamada ao modelo, sem ferramentas, sem agentes filhos, sem alternativas e sem novas tentativas automáticas. Inclua quaisquer requisitos ou pontos de verificação no texto.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work e Verify inline.** Em uma nova conversa, envie Work primeiro e depois Verify como uma segunda mensagem na mesma conversa. Work substitui uma correspondência literal no texto fornecido e salva um candidato privado localmente na conversa. Verify compara o candidato salvo com o texto esperado. O exemplo de Verify já traz o digest desta amostra; para o seu próprio texto, copie o digest do candidato do recibo de Work. Nenhum dos dois chama um modelo nem abre arquivos do projeto. Não cole segredos nestes exemplos.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Parâmetro | Significado |
|---|---|
| `mode` | `review` para revisar texto, `work` para uma substituição literal, `verify` para conferir um resultado salvo. |
| `wall` | Limite de tempo do turno: inteiro positivo com sufixo `s` (segundos) ou `m` (minutos). |
| `calls`, `tools`, `agents` | Inclua os três. Use `1/0/0` para Review e `0/1/0` para Work ou Verify. A única operação embutida é a ação local de texto, não permissão para executar ferramentas. |
| `order`, `batch` | Obrigatórios apenas para Work e Verify. Cada nome começa com letra ou dígito ASCII e usa apenas letras, dígitos, sublinhados ou hifens (até 64 caracteres). Use o mesmo order, batch e allocation ao verificar um candidato. |
| `allocation` | Obrigatória para Work/Verify e fixa para o pedido (order). Três inteiros positivos: milissegundos totais de tempo de operação, total de operações do host e máximo de lotes Work. `30000:10:5` significa 30 segundos, 10 operações e 5 lotes. Work e um novo Verify custam uma operação cada; reutilizar uma verificação exata salva é gratuito. |
| `require`, `tokens` | `require` opcional em Review lista, separadas por vírgula, as garantias que o host deve impor (por exemplo `timer,calls,tools,agents`). Omita `tokens`: limites rígidos de tokens não são suportados. Uma garantia obrigatória indisponível retorna HOLD. |

**Paradas e orçamentos.** Essas regras valem para um pedido em uma conversa, não para todo o projeto. Após duas correções diferentes que falham na verificação, ou com dois lotes não verificados, novos Work ficam retidos (held). Candidatos existentes ainda podem ser verificados se o orçamento permitir. A dimensão de orçamento mais consumida avisa em **70%** e bloqueia novos Work em **85%**. No limite total de tempo (**100%**), a ação atual não pode ser concluída com êxito. Um limite de operações esgotado bloqueia novas operações cobradas; um limite de lotes esgotado bloqueia novos lotes, não um Verify permitido. Uma verificação exata salva sempre pode ser reutilizada. Work/Verify compartilhados entre conversas e orçamentos globais de projeto não são suportados.

**Leitura do recibo.** `FINISHED` significa que o host concluiu a etapa; Verify ainda pode relatar uma divergência, e mesmo uma correspondência exata não é aprovação de lançamento. `HOLD` significa que falta um pré-requisito ou o host recusou. Verifique a primeira linha, remova anexos e use os mesmos order, batch e digest para Verify. Se uma skill pessoal compartilhar o mesmo nome, nenhuma cópia roda; resolva o conflito de nomes antes de tentar novamente. `TIMEOUT` ou `CANCELLED`: aguarde a limpeza local antes de enviar novamente — o host não pode confirmar quando o provedor parou. `BUDGET_STOP`: verifique um resultado já salvo quando permitido em vez de repetir um lote bloqueado. `INCOMPLETE` ou `ERROR`: inspecione o recibo; uma reserva interrompida salva não é redefinida ao reabrir. Não repita trabalho sem alterações nem crie um novo pedido apenas para zerar um limite.

**Evidência verificável de entrega (opcional, desde 0.1.6-win.4).** Esses comandos locais registram o que foi pedido, o que foi verificado e quem decidiu. Eles nunca chamam um modelo nem acessam a rede, e nada é gravado até você enviar um comando. Cada um produz um recibo do host com uma seção **Evidence** mostrando impressões digitais; a aceitação permanece em HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` registra impressões digitais SHA-256 do requisito, do escopo declarado, das exclusões e do estado do projeto (Git HEAD, alterações e arquivos selecionados). Adicione `"review":"<run>"` para vincular um recibo de Review concluído. O host conclui uma observação inicial da área de trabalho dentro de um limite antes do envio ao modelo e registra uma observação final separada. O prazo do modelo não é estendido. O selamento exige observações consistentes e completas no início, no fim e no momento do selamento; alterações durante a revisão ou antes do selamento causam divergência, enquanto observações indisponíveis, inconsistentes ou não concluídas tornam a evidência incompleta. A aprovação de evidências vinculadas não concluídas, desatualizadas, divergentes ou incompletas é recusada. A entrada enviada ao modelo, o estado observado da área de trabalho e o escopo selado são distintos; a presença de um arquivo no selo não prova que o modelo revisou esse arquivo. Um selo independente tem o estado `CAPTURED`, não representa uma revisão pelo modelo.
- `evidence=status` compara o selo mais recente (ou `{"seal":"<run>"}`) com o estado atual do projeto e marca a evidência como **obsoleta (stale)** se o commit, a árvore de trabalho ou um arquivo revisado mudaram. Adicione `{"requirement":"..."}` para verificar se um requisito coincide com o selado.
- `evidence=approve` com `{"decision":"approved"}` ou `{"decision":"rejected"}` registra uma decisão local do operador separadamente do resultado do host. O recibo vincula o horário UTC, a origem local da ação, o selo exato, a revisão vinculada (se houver), a impressão digital da evidência e os registros consultivos atuais. A identidade não é autenticada de forma independente; os registros mais antigos mantêm sua atribuição original. Revisões vinculadas desatualizadas, divergentes, incompletas ou não concluídas e verificações consultivas mais recentes incompletas não podem ser aprovadas. As verificações consultivas que nunca foram executadas são opcionais. A decisão não autoriza merges no GitHub.
- Use `evidence=acknowledge` com o `seal` exato, o recibo `check` e o ID de `finding` de `evidence=status`, adicionando `note` se desejar. O reconhecimento representa a aceitação desse achado específico registrado, não a sua resolução nem a aprovação da entrega. Uma nova verificação ou um novo selo não herda o reconhecimento. O reconhecimento é opcional; verificações incompletas continuam bloqueando a aprovação.
- `evidence=checkwash` executa as verificações locais experimentais de integridade de testes já existentes, não o mecanismo nativo do CheckWash. `evidence=checkwashrun` executa explicitamente o CheckWash 0.13.2 incluído; forneça `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` ou selecione Executar CheckWash no painel de evidências. São necessários um selo atual do estado limpo do Git, os bytes brutos exatos do conteúdo registrado em commits, um intervalo não vazio entre um commit ancestral e seu descendente e um armazenamento normal de objetos do Git for Windows compatível. Ambos os IDs de commit devem ser completos e em letras minúsculas. A cópia local descartável exclui conteúdo ignorado e não rastreado, usa um ambiente sanitizado e um caminho fixo para o Git e nunca envia os achados. Aplicam-se um prazo compartilhado de 30 segundos, um limite de 6.000 objetos/caminhos, limites de 32 MiB para objetos e arquivos pack, um limite de 256 KiB para a saída e um limite de 200 achados. Armazenamentos shallow, alternate ou promisor, árvores de trabalho vinculadas, pontos de nova análise (reparse points), submódulos, filtros ou codificação não verificados, entradas ilegíveis e intervalos não compatíveis ou vazios são recusados ou marcados explicitamente como incompletos/não aplicáveis. Um resultado admitido, mas incompleto, bloqueia a aprovação até uma nova execução completa. Um resultado PASS nativo pode conter achados consultivos; a ausência de achados não comprova a correção nem que o alvo foi examinado.
- `evidence=offscript` importa um registro fornecido pelo operador, vinculado ao selo exato. O formato anterior com `commit` e `result` (`PASS` ou `FAIL`) continua sendo aceito. O `record` mais completo contém `base`, `head`, `exit_code`, `contract_sha256` opcional e `adapter` (schema_version, gate, version, verdict e findings). As impressões digitais reais do registro e do adaptador são diferenciadas dos hashes externos declarados. O adaptador de código-fonte independente da tarefa `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` emite o protocolo OffScript v1 (allow/0, flag/1, error/2); contratos de tarefa não são compatíveis. O resultado de uma etapa de controle não é uma aprovação; a proveniência importada é fornecida pelo operador, não verificada de forma independente. Não estão incluídos corpus cego nem pontuação.
- O painel de evidências oferece as mesmas ações locais, incluindo o CheckWash nativo e o reconhecimento de achados. Abrir o painel, usar o chat comum, reproduzir novamente ou importar evidências nunca inicia o mecanismo. É possível cancelar uma verificação em andamento sem interromper trabalhos não relacionados nas conversas.
- `evidence=export` grava um **relatório local pronto para PR** (Markdown), vinculado ao commit selado, na pasta `delivery-guard-evidence/` da conversa. Adicione `{"preview": true}` para inspecionar sem gravar. Salvar exige `"expected_digest"`, o SHA-256 do relatório pré-visualizado; se a evidência mudou após a pré-visualização, o salvamento é recusado, nada é gravado e é necessário pré-visualizar novamente, garantindo que o arquivo salvo coincida exatamente com o que você revisou. Adicione `{"pull_request":12}` para rotular para um pull request; omita para gerar um arquivo local vinculado ao commit. Tokens, segredos e caminhos absolutos locais são removidos, mas a redação é no melhor esforço: confira a pré-visualização antes de compartilhar. Nada é enviado ou gravado no GitHub.

**Painel de Evidência de entrega (Delivery evidence).** Abra em **Evidence** no cabeçalho da conversa ou em **View evidence** em um recibo do Delivery Guard. Ele fica ao lado da conversa visível, nos vinte idiomas e nos quatro temas. Mostra se a evidência está atual, obsoleta ou incompleta, apresenta o resultado do host (Captured ou resultado da revisão vinculada) separado da sua decisão (Pendente, Aprovada ou Rejeitada) e as entradas seladas com impressões digitais e escopo em **Fingerprints & scope details**. **Advisory checks** (rotulado **Not approval**) permite rodar a verificação de integridade de testes e anexar um registro OffScript. **Check current state**, **New seal...**, **Record approval...**, **Reject...** e **Export...** executam as mesmas ações locais que os comandos digitados; **Export...** mostra a pré-visualização do relatório local pronto para PR antes de salvar ou copiar. Aprovação e rejeição só são registradas quando você confirma. **View evidence** em um recibo abre o selo daquele recibo; em um recibo de revisão abre o selo mais recente vinculado a ela. Solicitações e confirmações do painel ficam vinculadas à conversa e ao selo ou revisão selecionados, de modo que alternar nunca mostra nem modifica evidências de outra conversa ou seleção. Em um recibo de revisão sem selo, **View evidence** mostra **No seal for this review** e pré-seleciona essa revisão no formulário de selo em vez de mostrar um selo posterior não relacionado. Antes do primeiro selo, o painel lista os recibos de revisão disponíveis para vinculação.

A evidência permanece na conversa em que foi selada. Uma impressão digital prova que o conteúdo não mudou; ela não é uma aprovação.

### Versões e histórico de lançamentos

Uma versão recebe o nome `<upstream version>-win.<n>` e a tag `v<version>`. Por exemplo, `0.1.3-win.3` é a terceira compilação para Windows baseada no FreeHand v0.1.3.

| Versão | Data | Principais novidades |
|---|---|---|
| 0.1.3-win.1 | 9 dez. 2026 | Primeira compilação nativa do FreeHand v0.1.3 para Windows, com atualizações deste repositório |
| 0.1.3-win.2 | 9 dez. 2026 | Minimizar para a bandeja, Sobre o Freehand DG, Configurações → GitHub, instalador MCP, instalador de skills. Correções: janela cmd piscando ao iniciar, grupos de modelos duplicados, menus suspensos ilegíveis, remoção de skills |
| 0.1.3-win.3 | 9 dez. 2026 | Importar… envia `.zip` ao instalador de skills e recusa arquivos binários. CI testa a página de Skills |
| 0.1.3-win.4 | 9 dez. 2026 | **Ajuda → Manual do Freehand DG** (`F1`) e Configurações → **Manual do Freehand DG**: este manual em um visualizador offline com diagramas. Hebraico (עברית) em Configurações → Aparência → Idioma |
| 0.1.4-win.1 | 9 dez. 2026 | Baseada no FreeHand v0.1.4: correção de segurança do cookie de token, matemática e pré-visualização de imagens, undo preservando suas edições. Patch Windows portado para os workers MCP da CLI integrada; `freehand acp` ainda indisponível |
| 0.1.4-win.2 | 9 dez. 2026 | `freehand acp` (sessões ACP) funciona no Windows. Hebraico cobre menus, bandeja, diálogos e Sobre, além de 138 strings da interface e um manual em hebraico (RTL no visualizador) |
| 0.1.4-win.3 | 9 dez. 2026 | ACP: correções de tempo limite de escrita bloqueante e testes de processos, caminhos e bloqueios no Windows; as duas suítes ACP do upstream são obrigatórias no CI do Windows. |
| 0.1.5-win.1 | 10 dez. 2026 | Baseada no FreeHand v0.1.5: compactação de contexto de último recurso, proteção contra sequências de escape e cópia aprimorada com mouse no terminal, `~/.freehand` privado e correções de MCP e undo. Patch Windows portado; verificação de permissões da pasta principal não quebra mais no Windows; aviso de compactação em hebraico |
| 0.1.5-win.2 | 11 dez. 2026 | Versão de interface: manual abre escuro sem piscar em branco, hebraico em todas as strings, layout RTL em hebraico, temas CAB Parchment e Omarchy (Tokyo Night) e janela Sobre estilizada |
| 0.1.5-win.3 | 11 dez. 2026 | Atualizações silenciosas (verificação, download em segundo plano, Reiniciar para atualizar, instalação ao sair) com dois interruptores nas Configurações e janela de atualização substituindo caixas de mensagem do Windows. Espaço após o ícone no seletor de modelos em hebraico; janela Sobre mais larga sem botão Fechar |
| 0.1.5-win.4 | 11 dez. 2026 | **Configurações → Geral → Inicialização** (maximizado, tela cheia) e melhor memória da posição da janela; janela **Novidades** após atualizar e em **Ajuda → Novidades** com mudanças do FreeHand original e desta compilação; manual atualizado |
| 0.1.5-win.5 | 12 dez. 2026 | Verificação de atualizações a cada hora enquanto aberto (antes a cada 4 horas) e após suspensão. Melhorias internas: preparação de código via overlay, verificações de identidade do código, ferramentas de build fixadas e publicação via rascunho. Sem mudanças de comportamento no app |
| 0.1.5-win.6 | 12 dez. 2026 | Endurecimento de segurança: servidores MCP remotos não recebem credenciais em outro endereço ou via HTTP simples, adicionar servidor MCP instala exatamente o confirmado, importação de skills mais rigorosa, segredos Windows apenas no Gerenciador de Credenciais, validação rigorosa de metadados de atualização e avisos claros de instalador sem assinatura. Sem novos recursos |
| 0.1.5-win.7 | 15 dez. 2026 | Repositório movido para **adadp/freehand-windows** (links, Sobre e URL de atualizações atualizados; cópias instaladas continuam atualizando). **Novidades** após atualizar agora coincide com a janela completa **Ajuda → Novidades** com todas as versões à esquerda. Barras de rolagem finas uniformes em todo o app |
| 0.1.5-win.8 | 15 dez. 2026 | Barras de rolagem finas sem setas em todo o app. Em **Novidades**, a barra do painel de detalhes encosta na borda da janela e a lista de versões tem mais espaçamento. Temas de alto contraste do Windows mantêm as barras do sistema. |
| 0.1.6-win.1 | 20 dez. 2026 | Baseada no FreeHand v0.1.6. Adiciona Delivery Guard 0.3.0, menus de contexto do Windows e atualização opcional de cache da Anthropic. Corrige ações de pasta no Windows e descoberta de conversas nomeadas ou fixadas. |
| 0.1.6-win.2 | 22 dez. 2026 | Identidade visual Freehand DG, ícone Ribbon, pré-visualização do Delivery Guard e revisão de diff Git selecionado, melhor seleção de arquivos e Changes de ponto de controle, rascunhos de conversas nomeadas e instalação opcional do Git for Windows. |
| 0.1.6-win.3 | 24 dez. 2026 | Arte Freehand DG Ribbon nas páginas de boas-vindas, conclusão e cabeçalhos do Setup e no Setup e desinstalador. Delivery Guard Review aceita login salvo e renovável do ChatGPT na pré-visualização offline e renova token expirado no Send explícito. A revisão mantém a conexão e conta da pré-visualização; sair ou trocar de conexão antes do Send interrompe em vez de usar outra credencial. ID de instalação, pastas, atalhos e nome do arquivo Setup inalterados. |
| 0.1.6-win.4 | 24 dez. 2026 | A página de boas-vindas exibe o slogan em duas linhas "Give your AI agents a free hand." / "Keep the final say." (com texto correspondente em hebraico). O arquivo Setup passou a ser `Freehand-DG-Windows-<version>-x64-Setup.exe`; o atualizador ainda aceita o nome anterior. Delivery Guard adiciona comandos locais opcionais de evidência: impressões digitais SHA-256 de recibos, resultado do host separado da decisão humana, marcação de evidência obsoleta, relatório local pronto para PR com pré-visualização, verificações locais de integridade de testes (experimental) e registros opcionais OffScript fornecidos pelo operador. Um selo pode vincular-se a um recibo de revisão do Delivery Guard; caso contrário é uma captura de estado (`CAPTURED`). Evidência incompleta falha de modo seguro (fail closed). Painel recolhível Delivery evidence mostra evidências ao lado da conversa. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 dez. 2026 | Baseada no Microsoft FreeHand v0.2.0 Preview com ConPTY nativo. O DG usa o perfil separado `.freehand-dg`. Conversas antigas permanecem no local sem importação automática. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 dez. 2026 | Interface, manuais e Novidades disponíveis em nove idiomas. Novas instalações usam uma pasta DG separada por padrão. O Setup verifica se há processos DG em execução. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026-12-30 | Segurança do Undo, 13 idiomas, instalador assinado digitalmente e registro de aceitação independente. |
| 0.2.2-win.1 | 2026-12-30 | Migração para Microsoft v0.2.2, 18 idiomas e armazenamento limitado de pontos de restauração; as proteções do DG foram mantidas. |
| 0.2.2-win.2 | 2026-12-31 | Vinculação de revisões do Delivery Guard e atribuição de decisões locais, reconhecimento de achados, evidências opcionais do CheckWash e OffScript, correção das notas do atualizador. |
| 0.2.2-win.3 | 2026-12-31 | Recibos mais claros do Delivery Guard separam o resultado, a procedência exata da decisão local e a elegibilidade atual para aprovação. Os detalhes técnicos continuam disponíveis e as leituras passivas de estado permanecem auditadas sem sobrecarregar a conversa. |
| 0.2.2-win.4 | 2027-01-01 | Adiciona árabe e hindi, levando a interface de desktop, os manuais, o histórico de versões, a acessibilidade e a arte de boas-vindas a 20 idiomas. A experiência Guiada do Delivery Guard foi redesenhada com cartões de exemplo identificáveis, melhor espaçamento, foco de teclado e estilo adaptado ao tema. Os comandos nativos indisponíveis durante uma janela modal são desativados e restaurados ao fechá-la. |

### Onde dados e segredos são armazenados

| Local | Conteúdo |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (ou `%FREEHAND_HOME%`) | Sessões, `config.json` (configurações e servidores MCP), `auth.json` (logins de modelos e chaves), `skills\`, `AGENTS.md`, snapshots |
| Gerenciador de Credenciais do Windows, `Freehand/<NAME>` | Segredos salvos pelo instalador MCP. `config.json` guarda apenas `${secret:NAME}` |
| Repositório próprio do gh | Token do GitHub. O Freehand DG o solicita via `gh auth token` quando precisa |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Preferências de desktop: posição da janela, atalhos de teclado, `minimizeToTray` |

### Limitações conhecidas

- O shell do modelo é o Git Bash, portanto os caminhos têm o formato `/c/...`.
- Servidores MCP persistentes reiniciam a cada chamada.
- O ACP no Windows grava no cliente de forma bloqueante, de modo que um cliente que parar de ler pode bloqueá-lo; no Linux e macOS isso é detectado e encerrado.
- Em terminais compatíveis com imagens da área de transferência, Ctrl+V pode anexar uma imagem quando não há texto sendo colado. Terminais true-color usam suas cores compatíveis.
- O instalador MCP executa código do servidor, portanto adicione apenas servidores confiáveis. Apenas pacotes stdio e servidores remotos são suportados, e comandos deduzidos de um repositório podem exigir ajustes.
- Instalações via winget podem solicitar permissões do Windows, e pode ser necessário reiniciar o Freehand DG para detectar a nova ferramenta.
- Confira as notas de versão no GitHub para saber o status de assinatura digital da sua compilação.
- Os diálogos de recuperação do sistema são traduzidos, mas exibidos da esquerda para a direita (atualizações têm janela própria). As datas seguem o formato em inglês e o modelo responde no idioma em que escreve.

---


**Confiança na distribuição:** confira o status de assinatura do instalador nas notas de versão no GitHub; não presuma que esteja assinado. Verificações SHA-256 e SHA-512 comprovam integridade em relação aos metadados de lançamento confiáveis, não identidade independente do editor. Credenciais no Windows usam o Gerenciador de Credenciais; armazenamento em texto simples destina-se apenas a testes explícitos. Conexões MCP remotas com credenciais exigem HTTPS, exceto em loopback local.

## 3. Fluxos de trabalho recomendados

### 3.1 Trabalhar em um repositório GitHub

1. Faça login uma vez: Configurações → **GitHub** → **Entrar com GitHub**. Digite o código exibido e escolha **Configurar credenciais do Git**.
2. Clone um repositório no terminal, por exemplo `git clone https://github.com/<owner>/<repo>`.
3. No aplicativo, escolha **Arquivo → Abrir pasta…** (`Ctrl+O`) e selecione o repositório clonado. Responda à pergunta de confiança.
4. Inicie uma **Nova conversa** nesse projeto e descreva a tarefa. Revise o resultado em **Changes**.
5. Use **Ações do Git…** na visão geral do espaço de trabalho para fazer commit e push, ou **Commit, push & PR** para abrir um pull request com `gh`.

```mermaid
flowchart LR
    A["Configurações → GitHub:<br/>entrar, configurar credenciais Git"] --> B["git clone"]
    B --> C["Arquivo → Abrir pasta…"]
    C --> D["Nova conversa:<br/>descrever a tarefa"]
    D --> E["Revisar Changes"]
    E --> F["Ações do Git…:<br/>Commit, push & PR"]
```

### 3.2 Adicionar um servidor MCP pelo registro

1. Abra Configurações → **Servidores MCP** e role até **Adicionar do registro / repositório**.
2. Digite um nome ou cole uma URL de repositório GitHub, clique em **Pesquisar** e clique em **Escolher** no resultado desejado.
3. Escolha como executar em **Executar com (Run with)** e preencha as configurações listadas.
4. Clique em **Revisar e adicionar…**. Confira o comando exato e a origem e clique em **Adicionar e testar**.
5. Em uma nova conversa, peça ao modelo para usar o servidor; ele mesmo listará as ferramentas disponíveis.

### 3.3 Instalar e usar uma skill

1. Abra Configurações → **Skills** → **Instalar…**.
2. Clique em **Escolher .zip…** para selecionar um arquivo `.zip` de skill, ou cole uma URL do GitHub e clique em **Ler (Read)**.
3. Na pré-visualização, marque as skills desejadas e clique em **Instalar**. Escolher um `.zip` em **Importar…** abre a mesma pré-visualização.
4. Em uma conversa, digite `/android-kotlin` para pedir ao modelo que use a skill, ou apenas descreva uma tarefa de Android e o modelo lerá uma skill adequada por conta própria.
5. Para remover depois, clique em **Excluir…** ao lado dela. Ao confirmar, a pasta inteira é excluída.

```mermaid
flowchart TD
    A["Configurações → Skills"] --> B{"Origem"}
    B -- "zip" --> C["Instalar… → Escolher .zip…"]
    B -- "GitHub URL" --> D["Instalar… → colar URL → Ler"]
    C --> E["Pré-visualização: marcar skills"]
    D --> E
    E --> F["Instalar"]
    F --> G["Conversa: /android-kotlin<br/>ou descrever a tarefa"]
```

### 3.4 Ciclo de revisão e correção

O Freehand DG não pede permissão antes de executar comandos. Você mantém o controle revisando o diff e desfazendo turnos que saíram errados.

1. Peça uma alteração, por exemplo "Adicione testes para o parser".
2. Quando o turno terminar, abra **Changes** (o chip no cabeçalho) para ver o que mudou.
3. Em um arquivo, escolha **Comentar / feedback** e descreva o que deve mudar. Seu comentário vai para o rascunho; adicione mais se precisar e envie.
4. Se o turno deu errado, clique em **Desfazer estas alterações (Undo these)** ou **Reverter este arquivo… (Revert this file…)**.
5. Repita até o diff ficar correto e então faça o commit.

### 3.5 Manter-se atualizado

1. Você não precisa fazer nada: o app verifica atualizações silenciosamente 15 segundos após iniciar e a cada hora enquanto aberto, baixando novas versões em segundo plano (ambos os interruptores estão em Configurações → **Geral** → **Atualizações**). Use **Ajuda → Verificar atualizações…** para checar na hora.
2. Quando um download termina, **Atualização pronta** aparece acima do rodapé da barra lateral. Clique em **Reiniciar para atualizar**, ou saia do Freehand DG ao encerrar o trabalho: ela é instalada quando o serviço em segundo plano puder parar com segurança. Salve seus rascunhos e trabalhos antes. Com o download automático desligado, o aviso mostra **Atualização disponível** com **Baixar**.
3. Após atualizar, **Novidades (What's new)** abre uma vez com todas as versões listadas e a mais recente selecionada. Reabra a qualquer momento em **Ajuda → Novidades**.
4. Verifique sua versão em **Ajuda → Sobre o Freehand DG**.

---

## 4. Solução de problemas

| Problema | O que tentar |
|---|---|
| SmartScreen exibe aviso sobre o instalador | Verifique o status de assinatura da versão e o SHA-256. Pare se não coincidirem ou se sua organização bloquear o instalador. |
| "Git for Windows' bash.exe was not installed" | Instale o Git for Windows ou defina `FREEHAND_BASH` com o caminho completo do `bash.exe` |
| Uma ferramenta recém-instalada com winget não é encontrada | Reinicie o Freehand DG para carregar o PATH atualizado |
| Um servidor MCP adicionado não responde | Confira as configurações na etapa de teste e verifique se Node.js, uv ou Docker estão instalados. Remova em Configurações → **Servidores MCP** e adicione novamente |
| O servidor MCP do GitHub não liga | Faça login primeiro em Configurações → **GitHub**. Se outro servidor já se chamar `github`, remova-o |
| O Freehand DG abre maximizado ou em tela cheia sem você querer | Desative as opções em Configurações → **Geral** → **Inicialização**. `F11` sai de tela cheia e restaurar de maximizado recupera seu tamanho normal anterior |
| A janela Novidades continua reabrindo, ou você quer vê-la de novo | Ela aparece uma vez após atualizar, ou novamente se você deixou marcada **Mostrar novamente na próxima inicialização** ao fechá-la. Abra sempre em **Ajuda → Novidades** |
| A janela sumiu ao fechar | Ela minimizou para a bandeja (ativado por padrão). Clique no ícone da bandeja ou desative Configurações → **Geral** → **Minimizar para a bandeja ao fechar** |
| O modelo editou arquivos errados | Use **Desfazer estas alterações (Undo these)**, **Reverter este arquivo… (Revert this file…)** ou retroceda para antes de uma de suas mensagens |

---

*Compilação comunitária para Windows mantida pela ADADP AI. Não afiliada à Microsoft.*
