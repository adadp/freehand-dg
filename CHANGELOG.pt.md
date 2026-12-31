# Registro de alterações

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Alterações na compilação não oficial para Windows. As alterações do upstream estão no [changelog do FreeHand](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). As versões seguem o formato `<upstream>-win.<n>` (veja o README).

## [0.2.2-win.4] - 2027-01-01

- Adiciona árabe e hindi, levando a interface de desktop, os manuais, o histórico de versões, a acessibilidade e a arte de boas-vindas a 20 idiomas.
- A experiência Guiada do Delivery Guard foi redesenhada com cartões de exemplo identificáveis, melhor espaçamento, foco de teclado e estilo adaptado ao tema. Os comandos nativos indisponíveis durante uma janela modal são desativados e restaurados ao fechá-la.
- A janela Sobre identifica o Freehand DG como uma edição independente para Windows mantida pela ADADP AI LTD, preservando a atribuição à Microsoft e a declaração de não afiliação.

## [0.2.2-win.3] - 2026-12-31

- Recibos mais claros do Delivery Guard separam o resultado, a procedência exata da decisão local e a elegibilidade atual para aprovação. Os detalhes técnicos continuam disponíveis e as leituras passivas de estado permanecem auditadas sem sobrecarregar a conversa.
- Preserva a revisão exata selecionada e os campos do formulário após erros. As evidências são atualizadas ao retornar o foco e ao detectar alterações, exibem quando foram verificadas pela última vez e desativam a aprovação quando sua atualidade é desconhecida. As proteções existentes de recusa de aprovação vinculada e de restauração permanecem inalteradas.
- Git e Evidence compartilham um único espaço lateral visível. Revisar minhas alterações abre o fluxo existente de revisão explícita de diffs. Um aviso de Commit não bloqueante apresenta fatos registrados e cobertura não verificada; não executa uma nova análise na confirmação, não comprova cobertura por trecho do diff e não impõe política de entrega.
- Adiciona simulações guiadas opcionais e claramente identificadas de código alterado e expectativas de teste modificadas, sem chamadas ao modelo, alterações no projeto ou decisões salvas. Os dezoito idiomas, quatro temas e comandos locais de evidência existentes continuam disponíveis.
- Desfazer e Rebobinar com restauração de arquivos agora recusam toda a operação quando uma exclusão registrada anteriormente precisa ser revertida, mas um arquivo substituto foi excluído pelas regras atuais de snapshots. O substituto, os outros arquivos, a conversa e o histórico de pontos de controle permanecem intactos; mover o obstáculo permite a recuperação.

## [0.2.2-win.2] - 2026-12-31

- A aprovação vinculada a uma revisão agora aguarda a captura inicial da área de trabalho dentro do limite definido e exige observações completas e consistentes no início, no fim e no momento do selamento. A entrada do modelo, o estado observado da área de trabalho e o escopo selado continuam distintos; evidências ausentes ou modificadas levam à recusa da aprovação.
- As decisões locais vinculam o selo exato, a revisão, a impressão digital da evidência, o horário UTC, a origem local da ação e os registros consultivos. A identidade do operador não é autenticada de forma independente. Reconhecer um achado não equivale a resolvê-lo nem a aprová-lo.
- Adiciona o CheckWash 0.13.2 nativo opcional para um intervalo limpo de commits do Git selecionado explicitamente e um adaptador/importador OffScript independente da tarefa. Os resultados permanecem consultivos e locais; verificações incompletas bloqueiam a aprovação, e a ausência de achados não demonstra que o alvo foi examinado.
- O atualizador do Windows associa as notas de versão à versão de destino real, apresenta todo o conteúdo no idioma pertinente e os detalhes compartilhados como texto inerte e legível e diferencia claramente as versões instalada e baixada. As proteções existentes de assinatura, Undo e coexistência permanecem.

## [0.2.2-win.1] - 2026-12-30

- Rebaseado no Microsoft FreeHand 0.2.2 Preview, com resultados de ferramentas salvos, melhorias de conexão, login e terminal, e correções de segurança upstream. O perfil e a identidade independentes do DG e o comportamento opcional do Delivery Guard são preservados.
- Adiciona chinês tradicional, indonésio, turco, ucraniano e vietnamita. Interface, controles nativos do Windows, manuais, histórico de versões, acessibilidade e arte manuscrita de boas-vindas oferecem suporte a dezoito idiomas, incluindo hebraico e neerlandês.
- Snapshots ignoram downloads parciais comuns e arquivos individuais acima de 10 MiB. O orçamento de conteúdo alterado é de 100 MiB por turno; pouco espaço em disco pode impedir um ponto de restauração. Histórico limitado a 100 pontos por sessão, com expiração após 30 dias sem novo limite registrado.
- O DG mantém admissão por identificadores de arquivo verificados, proteção de caminhos ignorados e contra divulgação, verificações históricas e restauração a partir de conteúdo preparado. Um ponto descartado ou expirado não é um ponto consumido com sucesso; cobertura insuficiente exige recusa antes de alterar arquivos ou histórico da conversa.
- Rebobinar apenas a conversa não espera a varredura de arquivos. A saída completa explícita salva rascunhos e para o serviço ocioso; tarefas ou terminais ativos impedem isso. A bandeja nativa do DG, o atualizador e a identidade de instalação separada são preservados.
- Integridade de aprovação do Delivery Guard, vinculação à revisão, confiabilidade na primeira tentativa, reconhecimento de avisos e integrações experimentais continuam separados; esta versão não afirma corrigi-los.

## [0.2.1-win.1] - 2026-12-30

- Atualizado sobre o Microsoft FreeHand 0.2.1 Preview. O Freehand DG mantém seu diretório de dados separado no Windows, menus nativos, feed de atualizações, nove idiomas e os limites existentes do Delivery Guard.
- Adiciona coreano, português do Brasil, polonês e neerlandês aos nove idiomas existentes. A interface, os menus e diálogos nativos do Windows, os rótulos de acessibilidade, os manuais, o histórico de versões e as frases de boas-vindas manuscritas agora oferecem suporte a treze idiomas. O seletor sempre exibe o nome de cada idioma na própria língua, seguido do nome em inglês.
- Desfazer e retroceder com restauração de arquivos protegem os arquivos ignorados preexistentes quando as regras de exclusão do Git ou as branches mudam. A saída padrão de Alterações não expõe seu conteúdo. Checkpoints históricos sem evidências suficientes preservam arquivos ambíguos ou recusam a restauração; a ausência do registro de fim do turno impede a restauração. Faça backup dos arquivos e examine as alterações propostas antes de restaurar.
- Se os checkpoints necessários ou o conteúdo salvo estiverem indisponíveis, a restauração de arquivos será recusada antes de modificar arquivos ou o histórico da conversa. Os checkpoints podem depender de objetos Git do projeto que podem desaparecer durante a limpeza do repositório; eles não substituem um backup.
- Uma captura do espaço de trabalho que detecta um estado inconsistente do Git ou do inventário de arquivos permanece não verificada. Evidências de revisão incompletas, desatualizadas ou divergentes continuam sem poder ser aprovadas. Esta versão de segurança não promete melhorar a taxa de aprovação na primeira tentativa nem autenticar de forma independente a identidade do operador.
- No Windows, a espera pelo checkpoint é limitada a dez segundos. Checkpoints concluídos e consumidos legitimamente por uma restauração bem-sucedida não impedem mais um Desfazer válido posterior. Se não for possível finalizar o histórico de restauração, novas restaurações de arquivos serão recusadas; os arquivos ou o histórico da conversa podem já ter sido alterados. Confira o espaço de trabalho e o histórico antes de desfazer novamente; não repita a restauração.
- Normalmente, um push tem como destino o nome da branch atual no remoto selecionado, mesmo quando ela acompanha uma branch com outro nome. Configurações explícitas upstream ou tracking são respeitadas. As confirmações de push e pull request mostram o destino exato do push, e Pull mostra a branch acompanhada.

## [0.2.0-win.2] - 2026-12-28

- Adiciona francês, alemão, italiano, japonês, russo e espanhol ao inglês, hebraico e chinês simplificado. Escolha o idioma em Configurações → Aparência. O hebraico mantém o layout da direita para a esquerda; os demais idiomas usam o layout da esquerda para a direita. O seletor sempre mostra o nome nativo de cada idioma seguido do nome em inglês, independentemente do idioma ativo.
- Localiza a interface, os menus do Windows, a bandeja do sistema, as caixas de diálogo, o atualizador e as mensagens do Delivery Guard nos nove idiomas, incluindo mensagens dinâmicas com contagens e nomes de arquivo. Comandos literais, dados de projetos, identificadores e impressões digitais de evidências permanecem inalterados; a seleção do idioma não muda o modelo selecionado nem autoriza trabalho.
- O slogan de boas-vindas usa arte SVG manuscrita ou caligráfica adequada ao sistema de escrita e alinhada ao texto do site nos nove idiomas e quatro temas. A arte é incluída localmente e não exige instalar fontes nem solicitá-las remotamente.
- Inclui manuais totalmente localizados e o histórico de versões em Novidades nos nove idiomas. Ajuda → Manual do Freehand DG (F1) abre o guia no idioma selecionado; se o guia estiver ausente, o aplicativo identifica a versão em inglês como alternativa, em vez de fingir que está traduzido. Os changelogs Markdown localizados complementam o changelog canônico em inglês.
- Continua baseado no Microsoft FreeHand v0.2.0 Preview. O Git for Windows é obrigatório; o diretório de dados independente do Freehand DG (%USERPROFILE%\.freehand-dg), a identidade do aplicativo, o atualizador de produção e as políticas do Delivery Guard 0.3.0 permanecem inalterados. O Delivery Guard é opcional e vem desativado por padrão. O instalador permanece sem assinatura até que o Azure Artifact Signing esteja validado e operacional.
- Novas instalações por usuário usam %LOCALAPPDATA%\Programs\freehand-dg, separado do Microsoft FreeHand. O instalador preserva caminhos de atualização dedicados válidos, recusa destinos ocupados ou mistos e processos DG ativos, e pode substituir o registro verificado ausente do win.1 sem remover nenhum dos perfis de dados.
- O F em forma de fita com escudo foi ampliado para corresponder à altura do F original do FreeHand na barra lateral, na tela de boas-vindas e na animação de inicialização, preservando a transição suave.
- Reforça a atribuição à ADADP AI LTD por suas contribuições originais ao Delivery Guard, melhorias no Windows, localização e documentação. As distribuições de código-fonte e instaladas mantêm os avisos MIT da Microsoft e da ADADP; o crédito visível recomendado é voluntário. Os termos da licença MIT e os direitos de terceiros não mudam.

## [0.2.0-win.1] - 2026-12-27

Baseado no [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Importante para atualizações: o Freehand DG 0.2.0-win.1 usa `%USERPROFILE%\.freehand-dg`, separado do `%USERPROFILE%\.freehand` do Microsoft FreeHand. Atualizar a partir de versões antigas do DG inicia um perfil de dados limpo, a menos que a nova pasta principal já exista. Conversas antigas, rascunhos, skills, configurações e dados de login não são movidos nem excluídos. Apenas o idioma e o tema salvos do aplicativo de desktop são levados para uma pasta principal padrão do DG ausente; configurações existentes na nova pasta e perfis com substituição explícita não são sobrescritos. Uma lista de conversas vazia não significa perda de dados. Mantenha sua pasta antiga e um backup. Uma variável `FREEHAND_HOME` explícita substitui o padrão; não aponte as duas edições para a mesma pasta de dados. Antes de atualizar, exporte separadamente conversas em HTML e relatórios de evidências selados para referência, e faça backup do perfil antigo. Não há importação automática. Consulte o manual para orientações seguras de reversão.
- Rebaseado no Microsoft FreeHand v0.2.0 Preview. Mantém a identidade independente do desktop DG, o atualizador, a interface em inglês/hebraico e os quatro temas. O Git for Windows continua obrigatório; o terminal usa o ConPTY nativo do upstream em vez de pywinpty.
- O Delivery Guard 0.3.0 continua opcional e desativado por padrão, com Review limitado, Work/Verify determinístico inline e evidências locais. O Persistent reasoning não é suportado no Review limitado. A atualização paga de cache da Anthropic continua desativada por padrão e é excluída do Delivery Guard.
- Harmoniza a descoberta de conversas no Windows, Changes e Undo do espaço de trabalho, Git, anexos, prontidão da tela inicial, localização, auxiliares de desktop e alterações de segurança do upstream. Corrige duas asserções de teste de evidência sempre verdadeiras. A arte de boas-vindas em hebraico usa Gveret Levin com AI na ordem da esquerda para a direita.
- Sem assinatura digital até que o Azure Artifact Signing esteja validado e operacional. O OffScript continua sendo um piloto separado; uma localização mais ampla é uma frente de trabalho separada.

## [0.1.6-win.4] - 2026-12-24

Baseado no Microsoft FreeHand v0.1.6.

- A página de boas-vindas de uma nova conversa exibe o slogan em duas linhas "Give your AI agents a free hand." / "Keep the final say." nas letras em degradê existentes. Em hebraico exibe "תנו לסוכני ה־AI שלכם יד חופשית." / "המילה האחרונה היא שלכם.", e trocar o idioma altera a inscrição.
- O arquivo do instalador do Windows agora é `Freehand-DG-Windows-<version>-x64-Setup.exe`, com o respectivo `.blockmap`. O atualizador da 0.1.6-win.3 aceita tanto este nome quanto o anterior `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Atualização para 0.1.6-win.4: a 0.1.6-win.3 atualiza automaticamente para a 0.1.6-win.4. A 0.1.6-win.2 e anteriores não conseguem atualizar automaticamente após a renomeação do arquivo Setup: execute `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` manualmente (a atualização no local mantém a pasta de instalação e as configurações existentes) ou atualize primeiro para a 0.1.6-win.3 e depois deixe atualizar automaticamente. A compilação Windows testa ambas as atualizações manuais no local, de 0.1.6-win.3 para 0.1.6-win.4 e de 0.1.6-win.2 para 0.1.6-win.4, com um rascunho e preferências de desktop preparados antes do Setup e verificados depois. O identificador do aplicativo, pastas de perfil, nomes do executável e desinstalador, pasta de instalação e Publisher permanecem inalterados.
- O Delivery Guard adiciona comandos de evidência opcionais e explicitamente invocados (`/adadp-delivery-guard DG/1 evidence=...`). Eles são locais e determinísticos, nunca chamam um modelo e mantêm a aceitação em HOLD.
- `evidence=seal` registra impressões digitais SHA-256 do requisito, da revisão analisada (commit Git, alterações da árvore de trabalho e arquivos listados), do escopo e das exclusões. Com `"review": "<run>"`, vincula-se a um recibo de revisão do Delivery Guard e registra o ID desse recibo, a entrada exata da revisão e o resultado de revisão do host (evidência de revisão vinculada). Sem um recibo de revisão, trata-se de uma captura de estado independente cujo resultado do host é `CAPTURED`, nunca `FINISHED`. O resultado do host e a decisão humana são registrados separadamente; `evidence=approve` registra sua decisão e recusa aprovar evidências obsoletas.
- `evidence=status` e recibos de evidência posteriores marcam a evidência como obsoleta quando o commit, as alterações da árvore de trabalho, um arquivo revisado ou o requisito diferem do que foi selado.
- `evidence=export` grava um **relatório local pronto para PR** (Markdown) vinculado ao commit selado, rotulado para um pull request quando você informa o número dele. Não se trata de uma integração com GitHub PR Artifacts: nada é enviado ou gravado no GitHub. A ocultação de segredos e caminhos locais é feita no melhor esforço, portanto pré-visualize o relatório (`{"preview": true}` ou **Export...** no painel) e verifique-o antes de compartilhar.
- `evidence=checkwash` executa as **verificações locais de integridade de testes (experimental)** opcionais: testes ignorados, asserções tautológicas ou sempre verdadeiras, asserções removidas ou enfraquecidas, valores esperados alterados em asserções (por exemplo `0042` alterado para `42`) e testes sem asserções. Os resultados são `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` ou `INCOMPLETE`; zero ocorrências não prova que os testes estejam corretos, e a integração real com o CheckWash ainda não foi avaliada.
- `evidence=offscript` anexa um registro opcional do OffScript fornecido pelo operador com seu SHA-256, vínculo ao commit e resultado de aprovação/falha, marcando-o como obsoleto quando pertence a outro commit. É um registro opcional fornecido pelo operador; a procedência não é verificada de forma independente. O próprio OffScript não é executado; um adaptador foi adiado para a win.5. Nenhum corpus externo é incluído.
- O host observa o estado do espaço de trabalho (Git `HEAD`, digest das alterações da árvore de trabalho e digest dos arquivos do projeto) perto do início de uma revisão do Delivery Guard e novamente quando ela termina. Essas capturas rodam em segundo plano, fora do prazo do Delivery Guard: nunca atrasam o início do temporizador, o cancelamento da revisão ou a exibição do recibo de tempo esgotado. Elas representam o estado do espaço de trabalho observado pelo host, mantido separado do texto efetivamente revisado (a entrada exata enviada ao modelo, registrada no recibo de revisão). Quando `evidence=seal` se vincula a esse recibo, compara o estado do projeto no momento do selo com esse instantâneo da revisão. Se o projeto mudou entre a revisão e o selo (por exemplo, a revisão A foi analisada e o arquivo mudou para B antes de selar), o selo é marcado como **divergente da revisão (diverged from the review)**: permanece obsoleto, não é exibido como atual para aquela revisão e não pode ser aprovado como uma revisão concluída dela. Se o estado do espaço de trabalho observado pelo host no início ou no fim da revisão estiver ausente, indisponível ou não tiver sido concluído ao selar a evidência, o vínculo fica não verificado e a evidência fica incompleta. Uma captura do início da revisão só conta como estado do momento da revisão se tiver sido concluída antes de a revisão ser despachada ao modelo: o host registra o momento da captura em relação ao despacho e à conclusão, e uma captura concluída depois (por exemplo, após a conclusão da revisão) é uma observação atrasada, nunca um estado verificado do momento da revisão, de modo que o vínculo fica não verificado e a aprovação como revisão concluída daquela versão é recusada. O texto exato enviado permanece vinculado independentemente. O painel e o relatório separam o **texto efetivamente revisado** (enviado ao modelo), o **estado do espaço de trabalho observado pelo host** em torno da revisão e o **estado do projeto no momento do selo** (capturado depois, ao selar a evidência).
- Política de aprovação (fail closed): a aprovação é recusada enquanto o selo estiver obsoleto, divergente da revisão ou incompleto, e enquanto a verificação consultiva mais recente registrada (as verificações locais de integridade de testes) estiver incompleta, até que essa verificação seja executada novamente sem ficar incompleta. Uma verificação consultiva nunca executada não bloqueia a aprovação. Uma verificação consultiva incompleta permanece marcada como incompleta entre atualizações de status. A aprovação é sempre uma decisão humana.
- Salvar um relatório exige `expected_digest`, o SHA-256 do relatório pré-visualizado. Se a evidência mudou desde a pré-visualização, o salvamento é recusado, nada é gravado e o relatório deve ser pré-visualizado novamente; o arquivo salvo corresponde exatamente aos bytes pré-visualizados.
- **View evidence** em um recibo abre o próprio selo daquele recibo; em um recibo de revisão, abre o selo mais recente vinculado a essa revisão. Cada solicitação e confirmação do painel está vinculada à sua conversa e ao selo ou revisão selecionados, de modo que uma resposta atrasada ou confirmação após alternar conversas, selos ou revisões nunca exibe nem altera evidências de outra conversa ou seleção. Em um recibo de revisão ainda sem selo, **View evidence** mostra **No seal for this review** e pré-seleciona essa revisão no formulário de selo, em vez de mostrar um selo posterior não relacionado. Antes do primeiro selo, o painel lista os recibos de revisão que o primeiro selo pode vincular.
- A evidência falha de forma segura (fail closed): uma falha de leitura do Git, ou um arquivo de teste ausente, ilegível ou não UTF-8, é registrado como **incompleto (incomplete)** em vez de um diff vazio ou arquivo ignorado, e evidências incompletas não podem ser aprovadas. A obsolescência de um resultado de integridade de testes compara tanto o digest da árvore de trabalho quanto o commit registrado.
- Um painel recolhível **Delivery evidence** abre a partir do botão **Evidence** no cabeçalho da conversa ou de **View evidence** em um recibo do Delivery Guard. Ele mantém a conversa visível ao lado, em inglês e hebraico e em todos os quatro temas. Mostra se a evidência está atual, obsoleta ou incompleta, apresenta o resultado do host separado da sua decisão (pendente, aprovada ou rejeitada), mantém impressões digitais e escopo em **Fingerprints & scope details** e oferece as verificações consultivas, **Check current state**, **New seal...**, **Record approval...**, **Reject...** e **Export...**. O chat comum e os comandos digitados de evidência funcionam como antes; a aprovação é sempre uma decisão humana.

## [0.1.6-win.3] - 2026-12-24

Baseado no Microsoft FreeHand v0.1.6.

- O instalador agora exibe a arte Freehand DG Ribbon: as páginas de boas-vindas e conclusão usam uma barra lateral Freehand DG, as demais páginas do assistente usam um cabeçalho Freehand DG e os programas Setup e desinstalador trazem o ícone Ribbon. Títulos do assistente, páginas e nome de exibição instalado exibem Freehand DG.
- Uma nova instalação por usuário agora usa por padrão `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Uma instalação existente mantém sua pasta registrada (por exemplo `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` da 0.1.6-win.2) e atualiza no local.
- O identificador do aplicativo, pastas de perfil, nome do executável, nome do desinstalador, nome do arquivo Setup e feed de atualizações permanecem inalterados, de modo que uma instalação existente mantém seus dados e atalhos.
- O atualizador aceita o instalador tanto sob o nome publicado `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` quanto `Freehand-DG-Windows-<version>-x64-Setup.exe`, rejeitando qualquer outro nome de arquivo. Esta versão ainda publica com o nome anterior.
- O Delivery Guard Review aceita um login salvo e renovável do ChatGPT em sua pré-visualização offline, correspondendo às Configurações. Um Send explícito renova um token de acesso expirado ou ausente; se a renovação falhar, a revisão para com HOLD e pede que você tente novamente ou faça login outra vez.
- Uma revisão mantém a conexão e a conta mostradas em sua pré-visualização. Sair da conta, trocar de conta ou alterar as configurações de conexão entre a pré-visualização e o Send para com HOLD em vez de recorrer a outra credencial.
- Alterações de login no ChatGPT e renovações de token vindas do chat comum e do Delivery Guard são serializadas, para que uma renovação nunca restaure uma conta desconectada nem gaste o mesmo refresh token duas vezes.
- O instalador do Windows permanece sem assinatura digital até que o Microsoft Azure Artifact Signing seja validado e verificado.

## [0.1.6-win.2] - 2026-12-22

Baseado no Microsoft FreeHand v0.1.6. O Freehand DG é a edição para Windows mantida de forma independente.

- O repositório e o atualizador de produção passam para `adadp/freehand-dg`. A identidade da instalação, os caminhos de perfil e a nomenclatura dos ativos de Setup permanecem inalterados para atualizações.
- Novas instalações oferecem uma ação opcional e desmarcada de configuração do Git for Windows. Git e Git Bash são obrigatórios; atualizações e instalações silenciosas nunca iniciam downloads do Git.
- Os manuais em inglês e hebraico explicam as escolhas recomendadas no Git Setup.
- Restaura as letras originais do Microsoft FreeHand e a animação de traço de caneta, com transição para a arte Ribbon e o logotipo tipográfico Freehand DG.
- Digitar o comando de barra do Delivery Guard abre a ajuda do comando sem enviar; uma nova conversa pode ser nomeada e salva antes do envio.
- O escudo do Delivery Guard abre no Probe sem inferência. O compositor exibe a rota real e uma revisão explícita do que será enviado.
- Recibos estruturados do host e uma ação explícita Review selected diff diferenciam evidências locais da saída do modelo.
- O Git mantém os arquivos selecionados entre atualizações; as Changes de ponto de controle são diferenciadas das alterações do Git, incluindo estados indisponíveis e vazios.
- Rótulos de cópia e movimentação mais claros, mantendo a mesma semântica de projetos e arquivos.
- O Freehand DG ganha um novo ícone Ribbon e identidade visual, mantém a identidade de instalação existente e migra atalhos gerenciados elegíveis sem sobrescrever links não relacionados.

## [0.1.6-win.1] - 2026-12-20

Baseado no [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Esta é a adaptação não oficial para Windows; nenhuma versão v0.1.5-win.9 separada foi publicada.

- Mantém o endurecimento de credenciais, redirecionamentos, Git e dependências do upstream v0.1.6 preservando o isolamento de snapshots no Windows.
- O Delivery Guard 0.3.0 permanece desativado por padrão, com Probe explícito, Review limitado e Work e Verify determinísticos inline.
- A atualização paga de cache da Anthropic fica desativada por padrão no Windows. Sessões comuns podem ativá-la por configuração; turnos protegidos nunca a utilizam.
- Changes, Revert de arquivo individual e Undo preservam a conversa ativa e diferenciam erros de atualização de uma lista vazia.
- A prontidão da conexão e a atualização em segundo plano preservam a navegação pendente de projetos; Aparência atualiza ao alternar entre inglês e hebraico.
- Inclui menus de contexto do Windows, barras de rolagem finas consistentes e guias atualizados em inglês e hebraico.

### Corrigido
- **Atualização de software.** O painel de notas de versão usa a barra de rolagem fina compartilhada, livre da borda arredondada do cartão, mantendo sua posição de rolagem enquanto o download avança.
- O escudo do Delivery Guard ao lado de Anexar abre um painel com exemplos, limites e Copiar ou Inserir seguros para rascunhos. Ele nunca envia uma mensagem.
- Corrigido o posicionamento dos recibos do Guard nas páginas de histórico e os controles de imagem e Git espelhados em hebraico.
- Abrir pasta de trabalho (Open working folder) mostra a pasta de trabalho da conversa atual no Explorador de Arquivos do Windows.
- Conversas que você nomeia ou fixa são mantidas no histórico e podem ser encontradas sem enviar uma mensagem. Isso também se aplica a nomes salvos anteriormente.
- Git Changes exibe texto não rastreado inline e mantém a seleção mais recente de arquivo e diff.
- Salvar uma Cópia (Save a Copy), Copiar projeto (Copy) e Mover confirmado (Move) aceitam caminhos absolutos de unidade do Windows, incluindo espaços e hebraico.

## [0.1.5-win.8] - 2026-12-15

Ainda baseado no FreeHand v0.1.5. Esta versão corrige o estilo e o layout das barras de rolagem.

### Corrigido
- **Barras de rolagem.** Barras de rolagem finas e sem setas agora são renderizadas em todo o aplicativo e em suas próprias janelas, não apenas nas Configurações. Temas de alto contraste do Windows mantêm suas barras de rolagem nativas.
- **Novidades (What's new).** A barra de rolagem de detalhes encosta na borda da janela, com mais espaço entre a lista de versões e sua barra de rolagem.

## [0.1.5-win.7] - 2026-12-15

Ainda baseado no FreeHand v0.1.5. Uma pequena versão de alinhamento: o repositório agora fica na organização `adadp`, a janela Novidades aberta por uma atualização é a janela completa e as barras de rolagem têm o mesmo visual em todos os lugares.

### Alterado
- **Nova casa.** O repositório foi movido de `saharben/freehand-windows` para [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). O README, os manuais, Sobre, o aviso do instalador e o endereço de atualização apontam para lá; cópias instaladas continuam encontrando atualizações porque o GitHub redireciona o endereço antigo e o ID do aplicativo (`io.github.saharben.freehand-windows`) foi mantido inalterado propositalmente, para que o Windows continue vendo a atualização como o mesmo aplicativo.
- **Novidades após uma atualização.** Agora é a mesma janela que **Ajuda → Novidades**: todas as versões listadas à esquerda, a mais recente selecionada e o mesmo visual. Antes, exibia apenas as versões desde a sua versão anterior e sem lista.
- **Barras de rolagem.** Todas as barras de rolagem do aplicativo e de suas janelas próprias (Novidades, manual, Sobre, janela de atualização) agora usam o estilo fino e discreto da navegação de Configurações, sem botões de seta, em todos os temas.
- Testes: os testes das janelas Sobre, manual, atualizações, idioma e Novidades acompanham o novo proprietário e a janela unificada.

## [0.1.5-win.6] - 2026-12-12

Ainda baseado no FreeHand v0.1.5. Uma versão de endurecimento de segurança: torna mais rigorosos os pontos em que o Freehand lida com entradas não confiáveis e corrige a documentação de segurança e atualização. Não adiciona novos recursos.

### Segurança
- **Servidores MCP (remotos).** Um servidor MCP remoto não pode mais enviar suas credenciais para outro endereço. Seu endereço de mensagem e qualquer redirecionamento devem permanecer na origem (esquema, host e porta) configurada por você, endereços com nomes de usuário ou senhas embutidos são recusados e qualquer conexão com credenciais precisa usar HTTPS (HTTP simples só é aceito para endereços locais como `localhost`). Isso se aplica tanto ao transporte streamable HTTP quanto ao SSE mais antigo. Mensagens de erro e o log de instalação não repetem mais endereços, cabeçalhos nem valores secretos.
- **Adicionar um servidor MCP pergunta uma vez e cumpre exatamente o prometido.** O que é instalado é exatamente o que a confirmação mostrou: se os detalhes mudarem após a revisão, a instalação é recusada e você revisa novamente. A entrada do registro utilizada é a versão que foi exibida.
- **Arquivos de skills.** Importar uma skill ficou mais rigoroso: nomes que o Windows trata de forma especial (nomes reservados de dispositivos, pontos ou espaços finais, fluxos de dados alternativos, nomes curtos `~1`, `.git`), entradas que diferem apenas em maiúsculas/minúsculas ou forma Unicode, conflitos de nomes de arquivos e pastas, links e entradas especiais, além de uma pasta de skill instalada que seja link ou ponto de nova análise, são todos recusados antes de qualquer extração. Uma pré-visualização expira e, se a substituição de uma skill instalada falhar, a skill original é preservada.
- **Segredos no Windows.** Os segredos permanecem no Gerenciador de Credenciais do Windows. O armazenamento em arquivo de texto simples no Windows agora só funciona quando um teste o solicita explicitamente (`FREEHAND_SECRET_STORE=file` junto com `FREEHAND_TEST_FILE_SECRETS=1`); caso contrário, o Freehand informa isso e explica como alternar, sem nunca alterar nem excluir um `secrets.json` existente.
- **Atualizações.** Os metadados de atualização devem descrever exatamente um instalador com o nome esperado, tamanho válido e SHA-512; qualquer outra coisa não é oferecida. Se uma verificação posterior falhar, uma atualização oferecida anteriormente não fica mais disponível para download a partir de dados não verificados.

### Alterado
- **Verificações de lançamento.** A compilação rejeita um `latest.yml` ou `SHA256SUMS.txt` que não corresponda exatamente ao que publicamos, e um lançamento de produção só pode ser executado a partir da branch padrão (o observador diário do upstream continua funcionando).
- **Documentação.** O README, os manuais (inglês e hebraico), SECURITY.md e o aviso do instalador deixam claro que os instaladores ainda não são assinados digitalmente, que os comandos do agente rodam com os direitos da sua conta sem sandbox, como funcionam as atualizações automáticas e como relatar uma vulnerabilidade em privado.
- Testes: testes unitários para origem, redirecionamentos, HTTPS e ocultação de segredos em MCP remoto, verificação do snapshot de confirmação MCP, caminhos, nomes de dispositivos, conflitos e expiração de arquivos de skills, proteção do repositório de segredos do Windows e validação de metadados de atualização.

## [0.1.5-win.5] - 2026-12-12

Ainda baseado no FreeHand v0.1.5. Uma pequena alteração no aplicativo (a verificação de atualizações agora roda a cada hora) e, no restante, uma versão voltada aos bastidores de como a compilação para Windows é preparada, verificada e publicada.

### Alterado
- **As atualizações são verificadas a cada hora enquanto o Freehand está aberto** (antes era a cada quatro horas), para que uma nova versão apareça sem reiniciar o app. A primeira verificação silenciosa continua sendo 15 segundos após a inicialização, e acordar o computador da suspensão também verifica se a última checagem tem mais de uma hora. As verificações respeitam o interruptor de **verificação automática**, nunca sobrepõem uma checagem ou um download, param definitivamente quando uma atualização é baixada e aguarda instalação (o aviso **Reiniciar para atualizar** aparece uma vez, sem se repetir), não exibem nada offline e tentam novamente na hora seguinte, e seus temporizadores não mantêm o aplicativo em execução. Uma atualização já oferecida (com downloads automáticos desligados) permanece visível em verificações futuras. O intervalo é uma constante em `overlay/desktop/windows/updater.js` (`EVERY_MS`) que os testes sobrescrevem.
- **Preparação de código-fonte.** Os arquivos adicionados pela adaptação agora vivem em `overlay/` e um único patch de integração menor altera os arquivos do upstream. `scripts/prepare-source.js` aplica ambos estritamente e recusa caminhos inseguros de overlay antes de copiar qualquer coisa: caminhos fora do checkout, links simbólicos, `.git` e nomes curtos 8.3 como `GIT~1`, nomes de dispositivos do Windows (`CON`, `NUL`, `CONIN$`, `COM¹` e demais, inclusive com espaços antes da extensão) e nomes que diferem apenas em maiúsculas/minúsculas. Fora a verificação de atualização acima, o código preparado é idêntico ao da compilação anterior (a árvore da win.4 era `888b1e1b2cf321c2d4785a171c6393a429a54b44` para o upstream v0.1.5; a desta versão é `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Verificações antes e durante a compilação.** Um preflight rápido no Linux roda primeiro (notas de versão, preparação de código, verificação de sintaxe e testes dos nossos scripts). A compilação Windows interrompe se seu próprio clone da tag do upstream e sua árvore preparada não forem exatamente o que o preflight viu.
- **Ferramentas de compilação fixadas.** A imagem do runner Windows, Node.js, uv, Python e PyInstaller ficam fixados em versões exatas e suas versões são registradas no log.
- **Publicação.** Um lançamento é criado como rascunho, o nome, tamanho e SHA-256 de cada arquivo enviado são verificados contra os arquivos compilados, e só então ele é publicado e marcado como Latest. Uma execução com falha relata o que o GitHub confirma sobre o lançamento em vez de adivinhar, e nenhum lançamento ou tag Git existente é jamais sobrescrito.
- **Observador do upstream.** Uma falha ao consultar lançamentos agora interrompe a execução em vez de ser interpretada como "sem lançamentos"; um lançamento em rascunho remanescente interrompe a verificação diária e abre (ou atualiza) uma issue de acompanhamento em vez de falhar silenciosamente.
- Testes: a verificação horária em `tests/desktop_update_window_windows.js` (temporizadores simulados: intervalo, interruptor, sem sobreposição, parada após download, falhas silenciosas, suspensão), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js`, `report-draft-issue.test.js` (com `gh` simulado) e novos casos em `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Ainda baseado no FreeHand v0.1.5.

### Adicionado
- **Opções de inicialização.** **Configurações → Geral → Inicialização** possui dois interruptores, ambos desativados por padrão e mantidos para o próximo início: **Iniciar Freehand maximizado** e **Iniciar Freehand em tela cheia**. Não podem vigorar ao mesmo tempo: ativar um desativa o outro e, se um `state.json` editado manualmente tiver ambos ativados, tela cheia prevalece. A janela continua sendo criada oculta na cor do tema e exibida somente após desenhar sua página, já maximizada ou em tela cheia, sem nenhum piscar. F11 sai de tela cheia.
- **Janela Novidades (What's new)**, inspirada no diálogo Novidades do ADADP CAB. Abre sozinha no primeiro início após uma atualização (instantes após a janela aparecer) e a partir de **Ajuda → Novidades** (e Configurações → Sobre → Novidades). Segue o visual de Sobre e da janela de atualização: com tema, RTL em hebraico, sem piscar e sem botão Fechar (Esc e a barra de título fecham).
  - Para cada versão desde a anterior, exibe duas seções: **mudanças do FreeHand original** (notas de versão de microsoft/FreeHand, mostradas no primeiro lançamento baseado em cada versão do upstream) e **mudanças desta compilação para Windows**: adicionado, alterado, corrigido. Pelo menu, lista todas as versões. As versões ficam em uma coluna ao lado das notas, como no CAB.
  - As notas ficam em `whatsnew/releases.json` neste repositório, em inglês e hebraico, copiadas para o aplicativo durante a compilação; `scripts/check-whatsnew.js` falha a compilação se não corresponderem a este changelog.
  - A caixa de seleção no rodapé **Mostrar novamente na próxima inicialização** vem desmarcada sempre que a janela abre, como no CAB. Fechar a janela de qualquer forma registra que as notas desta versão foram vistas, exibindo-as apenas uma vez; marcar a caixa antes faz com que apareçam de novo na próxima inicialização.
  - Uma instalação sem registro da versão anterior (a 0.1.5-win.3 não guardava registro) é considerada oriunda da 0.1.5-win.3; uma instalação nova não exibe nada.

### Alterado
- **A posição da janela é lembrada melhor.** A posição salva é validada contra os monitores conectados (uma janela deixada em um monitor desconectado abre no principal, e um tamanho maior que a tela é ajustado), e o que se guarda ao fechar é onde ela estava como janela comum, para que sair de maximizado ou tela cheia a devolva ao lugar original.
- **O Guia do Freehand** (inglês e hebraico) agora cobre as configurações, janela e aviso de atualização, o seletor de modelos, Sobre, as opções de inicialização e Novidades.
- Testes: `tests/desktop_startup_windows.js` e `tests/desktop_whatsnew_windows.js` (as duas opções e sua exclusão mútua, posição salva, quando Novidades aparece e o que a caixa faz, a janela e as notas nos dois idiomas) e `scripts/check-whatsnew.test.js`. O teste de fumaça do instalador captura os dois novos interruptores, Novidades em hebraico e inglês e inicia o app maximizado e em tela cheia (com versão anterior registrada para abrir Novidades automaticamente).

## [0.1.5-win.3] - 2026-12-11

Ainda baseado no FreeHand v0.1.5.

### Adicionado
- **Atualizações do jeito que aplicativos de desktop fazem.** O Freehand verifica silenciosamente novas versões ao iniciar e a cada quatro horas, baixa em segundo plano e exibe um aviso discreto acima do rodapé da barra lateral: **Atualização pronta** com **Reiniciar para atualizar**. A atualização é instalada (silenciosamente) quando você clica ou ao sair do Freehand. Nenhuma caixa de mensagem interrompe seu trabalho.
  - **Configurações → Geral → Atualizações** traz dois interruptores, ambos ativados por padrão e mantidos para o próximo início: **Verificar atualizações automaticamente** e **Baixar atualizações automaticamente em segundo plano**. Com downloads desativados, o aviso mostra **Atualização disponível** com **Baixar**.
  - **A janela de atualização.** **Ajuda → Verificar atualizações…**, **Verificar atualizações…** na bandeja e **Verificar atualizações…** nas Configurações abrem uma janela desenhada como Sobre, no tema e em hebraico da direita para a esquerda, sem piscar. Mostra verificando, atualizado, uma atualização com versão e notas (**Baixar**, **Mais tarde**, **Notas da versão**), o progresso do download, **Reiniciar para atualizar** ou o que deu errado com **Tentar novamente** e **Abrir página de download**. Substitui as caixas de mensagem do sistema do fluxo antigo, inclusive o fallback "instale manualmente".
  - O instalador só roda quando o serviço local está ocioso: ele é parado primeiro (rascunhos são salvos), pois o instalador precisa substituí-lo. Se houver tarefas em execução, **Reiniciar para atualizar** avisa e mantém a atualização; sair então a deixa para a próxima vez.
  - As versões são obtidas exatamente como antes (releases do GitHub deste repositório, `latest.yml`, SHA-512 do instalador), de modo que 0.1.5-win.2 e compilações anteriores recebem esta versão pelo fluxo antigo.
- Testes: `tests/desktop_update_window_windows.js` (interruptores e padrões, agenda, todos os estados, instalação ao reiniciar ou sair apenas com serviço ocioso, janela de atualização e detecção desta versão pela win.2). O teste de fumaça em hebraico captura a janela de atualização em cada estado em inglês e hebraico, o aviso na página e os interruptores, e verifica se desligar um interruptor é salvo em `state.json`.

### Corrigido
- **Hebraico: o seletor de modelos não tinha espaço entre o ícone e o nome do modelo** (na lista de modelos e no chip do compositor). O ícone era capturado por uma regra da esquerda para a direita voltada para código, colocando a margem do lado errado. Agora mantém o espaço em ambas as direções; o inglês não mudou.

### Alterado
- **Sobre ficou mais largo (740 px) e sem botão Fechar.** Cada linha cabe sem quebrar uma ou duas palavras isoladas (o aviso legal tem uma frase por linha), em inglês e hebraico; a janela assume a altura do conteúdo. `Esc` e o botão de fechar na barra de título fecham a janela.
- Aviso legal em hebraico reformulado para que os dois nomes em alfabeto latino não se encontrem na quebra de linha.

## [0.1.5-win.2] - 2026-12-11

Ainda baseado no FreeHand v0.1.5. Esta versão é dedicada à interface.

### Corrigido
- **O Guia do Freehand não pisca mais em branco no modo escuro.** A janela do manual abria branca e escurecia um segundo depois. Agora abre oculta, com a cor de fundo do tema, recebe tema, paleta, idioma e direção no endereço para aplicá-los em `<head>` antes da primeira pintura (`desktop/windows/shared/boot.js`) e é exibida em `ready-to-show`. A janela principal e a nova janela Sobre abrem da mesma forma, com a cor de fundo do tema.

### Adicionado
- **Layout da direita para a esquerda em hebraico.** Com hebraico selecionado, a página inteira é exibida da direita para a esquerda (`<html dir="rtl" lang="he">`), mudando imediatamente ao trocar o idioma sem recarregar. O inglês não mudou.
  - As folhas de estilo usam propriedades lógicas (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) em vez de esquerda e direita, permitindo que uma única folha atenda ambas as direções. Um pequeno `rtl.css` cuida do resto: espelha a barra lateral e ícones direcionais (setas, voltar, painel), interruptores, setas de menus suspensos e a barra lateral em telas estreitas.
  - Código, caminhos, terminais, diffs, diagramas Mermaid, teclas e nomes de modelos permanecem da esquerda para a direita. Mensagens de chat e campos de entrada seguem seu próprio texto (`unicode-bidi: plaintext`), mantendo respostas em inglês da esquerda para a direita.
  - `direction.js` define idioma e direção antes da primeira pintura para que a página não salte.
- **Hebraico em todos os lugares.** Toda string visível da interface web e do shell desktop agora tem hebraico, incluindo explicações longas. São 60 novas entradas no dicionário (mais 8 revisadas), 102 padrões em hebraico para mensagens montadas por partes (contagens, nomes, caminhos) e 32 novas strings do shell desktop (janela Sobre, erros do atualizador, nomes de sons). Nomes como Freehand, MCP, GitHub, Git, gh, `SKILL.md` e nomes de modelos ficam em inglês, e caminhos e nomes dentro de frases em hebraico são isolados para não inverterem. Novo teste: `tests/web_hebrew_complete.js` falha se alguma string da interface ou do shell não tiver hebraico.
- **Dois temas: CAB Parchment e Omarchy (Tokyo Night)**, nas cores do aplicativo ADADP CAB. Ficam em Configurações → **Aparência** → **Tema** (em hebraico: קלף CAB, Omarchy (לילה בטוקיו)) e aplicam estilo à página, menus suspensos e opções, Configurações, Guia com seus diagramas Mermaid e Sobre. Cada janela abre com a própria cor de fundo do tema.
- **Sobre o Freehand agora tem janela própria**, desenhada como o Guia em vez de uma caixa de mensagem nativa: versão, versão e commit do upstream, aviso de compilação não oficial, direitos autorais (ADADP AI LTD) e links para o repositório, licença e avisos de terceiros. Segue o tema, abre sem piscar, exibe hebraico RTL quando o idioma é hebraico e fecha com `Esc` ou **Fechar**.

### Alterado
- Configurações → **Aparência** → **Tema** passou a ser um menu suspenso (Sistema, Claro, Escuro, CAB Parchment, Omarchy).
- CI: o teste de fumaça em hebraico também verifica que a página está em RTL com código em LTR, que o Guia abre escuro e que Sobre abre em hebraico e fecha com Esc e Fechar, capturando Configurações, os dois novos temas e Sobre em hebraico e inglês. `tests/desktop_themes_windows.js` verifica os temas, as opções de janela sem piscar e que não reste left/right físico nas folhas de estilo.

## [0.1.5-win.1] - 2026-12-10

### Alterado
- **Baseado no FreeHand v0.1.5** (microsoft/FreeHand, pré-lançamento): compactação de contexto de último recurso quando resumos automáticos estão desativados, remoção de sequências de controle do terminal no que a interface de terminal exibe, cópia com mouse no terminal mantendo o texto como escrito, `~/.freehand` (`FREEHAND_HOME`) mantido privado (0700), reinício de servidores MCP persistentes após falha reportando erros de socket como mensagens, correção de undo em renomeação apenas de maiúsculas/minúsculas e limpeza de `index.lock` obsoleto em snapshots.
- O patch para Windows foi portado para ele. Dois conflitos, ambos resolvidos manualmente:
  - `mcp.py`: o endereço do broker TCP loopback (`tcp:127.0.0.1:<port>:<secret>`) é mantido no `_sock_call` reescrito do upstream, com a verificação de timeout e o encapsulamento de timeouts e erros de socket como `McpError`. A inicialização oculta, a busca de `npx.cmd` e o tratamento de `${secret:}`/`${gh:token}` permanecem iguais; o servidor persistente reiniciado usa a mesma inicialização oculta. (O proxy persistente em si continua exclusivo de POSIX por exigir socket Unix.)
  - `snapshots.py`: o shim de bloqueio (`fcntl` no POSIX, `msvcrt` no Windows) e a execução oculta do `git` foram mantidos nos novos `_git`/`_locked`, que agora também limpam um `index.lock` obsoleto enquanto o bloqueio está ativo.
- `~/.freehand` 0700 (#412): o upstream chama `os.getuid()`, ausente no Windows, o que faria toda inicialização falhar. No Windows, a verificação é ignorada (a pasta já é privada pela sua ACL).
- Hebraico: o novo aviso de compactação ("Context compacted: … → ~… tokens" e "Context nearly full, compacted as a fallback: …") ganhou padrões em hebraico (e chinês).

## [0.1.4-win.3] - 2026-12-09

### Corrigido
- **ACP, o restante dos ajustes.** Executar os próprios testes ACP do upstream no Windows revelou três bugs reais, agora corrigidos, e quatro suposições nos testes:
  - Um cliente que para de ler stdout mantinha o agente aberto: a escrita bloqueante não expirava por timeout. Uma thread auxiliar agora executa a escrita e o escritor desiste após `STALL_S`, como no POSIX, encerrando o agente sem ficar aguardando espaço.
  - As verificações de processo dos testes usavam `os.kill(pid, 0)`, que no Windows encerra o processo (ou falha com WinError 87), e `$$` no Git Bash não é um PID do Windows. Agora usam `tests/pidutil.py` e `/proc/$$/winpid`.
  - Os testes comparavam `pwd` (caminho MSYS `/c/Users/...`) com um caminho Windows; agora usam `pwd -W`. O teste "prompt taken first" importava `fcntl` diretamente e agora usa o mesmo shim de bloqueio do produto. O broker não possui pasta de socket privada no Windows (escuta em 127.0.0.1 com segredo), e a verificação de caminho marcador usava `/` onde o Windows usa `\`.
- O CI executa `test_acp.py` e `test_acp_mcp.py` do upstream como testes obrigatórios no runner Windows.

## [0.1.4-win.2] - 2026-12-09

### Adicionado
- **ACP no Windows.** `freehand acp` funciona: uma thread daemon lê stdin (pipes do Windows não suportam `select()`), escritas são bloqueantes e o caminho POSIX não muda. O broker MCP de sessão (`acp_mcp.py`) usa uma porta loopback com segredo por sessão em vez de socket Unix, porque o Python no Windows não tem `AF_UNIX`. A mensagem "indisponível" da 0.1.4-win.1 foi removida.
  - Testes: `tests/test_windows_acp.py` inicia `freehand acp` por pipes reais sem janela de console, executa initialize, nova sessão e um prompt; o CI também executa `scripts/smoke-acp.js` contra o `freehand.exe` instalado, além de `test_acp.py` e `test_acp_mcp.py` do upstream para informação.
- **Hebraico mais completo.**
  - O menu do aplicativo (File, Edit, View, Window, Help, com Manual do Freehand, Verificar atualizações… e Sobre o Freehand), o menu da bandeja, os diálogos de atualização e recuperação e a janela Sobre acompanham o idioma da página e são reconstruídos quando ele muda (`desktop/windows/language.js`; a página informa o idioma com `freehandDesktop.setLanguage`).
  - Mais 138 strings da interface que não tinham tradução para hebraico (mensagens, diálogos de Git e projeto, dicas de configurações) e textos do próprio shell desktop.
  - **Manual em hebraico:** `docs/FREEHAND-MANUAL.he.md`. O visualizador o abre quando o idioma é hebraico (inglês nos demais casos ou se o arquivo faltar) e o exibe da direita para a esquerda apenas em sua própria janela, com blocos de código e diagramas da esquerda para a direita.
  - A janela Sobre está traduzida; por ser um diálogo nativo, não usa layout da direita para a esquerda.
- O manual (inglês e hebraico) e este changelog cobrem o ACP e as adições em hebraico.

## [0.1.4-win.1] - 2026-12-09

### Alterado
- **Baseado no FreeHand v0.1.4** (microsoft/FreeHand). Alterações do upstream: a interface do navegador não guarda mais o token em cookie (#289), sessões ACP (#228), workers MCP iniciados pela CLI integrada do app desktop (#348), matemática aprimorada no chat, navegação entre imagens na pré-visualização, undo e rewind que preservam suas próprias edições e correções de modelos.
- O patch para Windows foi portado para a v0.1.4: o inicializador MCP stdio continua resolvendo `npx` e iniciando oculto, `${secret:...}` e `${gh:token}` continuam funcionando nos argumentos e os workers MCP de sessão (`acp_mcp.py`) iniciam ocultos em seu próprio grupo de processos e são encerrados com `taskkill /T`.
- `freehand acp` não rodava no Windows nesta versão (aguarda no pipe stdin com `select()`); avisava e encerrava. Corrigido na 0.1.4-win.2.
- As novas operações de merge e leitura de blobs de undo/rewind iniciam o `git` sem janela de console; o teste de console oculto validou ambas.
- Strings em hebraico para os novos botões de pré-visualização de imagens. O manual agora descreve a v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Adicionado
- **Ajuda → Manual do Freehand** (`F1`) e **Configurações → Manual do Freehand** (após Sobre): o manual, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), em janela própria.
  - Funciona offline: marked, DOMPurify e Mermaid estão integrados (`vendor/manual/`, verificados na compilação contra `SHA256SUMS`, com licenças incluídas). Nada é carregado da rede.
  - Higieniza HTML, abre links web no navegador padrão, rola links `#` e o índice, desenha tabelas, código e diagramas Mermaid e acompanha o tema claro ou escuro do aplicativo.
  - O pipeline Markdown segue o visualizador de `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Hebraico (עברית)** em Configurações → Aparência → Idioma, por meio de uma tabela indexada pelo texto em inglês (`i18n-he.js`), como a de chinês. Sem layout RTL, e a barra de menus do desktop permanecia em inglês.
- Testes: `tests/desktop_manual_windows.js` (item de menu, entrada em Configurações, links, visualizador offline e o manual renderizado no Electron com todos os diagramas) e `tests/web_hebrew.js` (cobertura da tabela, nomes mantidos em inglês, troca de idioma). CI: o teste de fumaça do instalador abre o manual pelas Configurações.

## [0.1.3-win.3] - 2026-12-09

### Corrigido
- **Configurações → Skills → Importar… carregava um .zip como texto.**
  - Causa: Importar… lia qualquer arquivo selecionado com `file.text()` e o colocava no editor "Escrever uma skill". O nome vinha do nome do arquivo removendo apenas `.md`, fazendo um `.zip` aparecer como lixo `PK…` chamado `android-kotlin-skill.zip`.
  - Um `.zip`, detectado pelo nome ou pelo início `PK`, agora vai para o instalador de skills, que mostra a pré-visualização antes de instalar qualquer coisa.
  - Qualquer outro arquivo que não seja texto UTF-8 é recusado com uma mensagem.
  - O nome vem do front matter de SKILL.md; caso contrário, usa um slug do nome do arquivo sem extensões.
  - O seletor oferece apenas arquivos Markdown.
- O texto de estado vazio agora menciona **Instalar…** para um `.zip` ou repositório GitHub.

### Adicionado
- **CI:** o teste de fumaça do instalador controla Configurações → Skills no app instalado via protocolo DevTools. Ele clica em **Importar…** e **Instalar… → Escolher um .zip…**, responde ao seletor de arquivos com `tests/fixtures/android-kotlin-skill.zip` e verifica se a skill foi instalada por completo.

## [0.1.3-win.2] - 2026-12-09

### Adicionado
- **Minimizar para a bandeja ao fechar**, ativado por padrão (Configurações → Geral):
  - Fechar a janela oculta o Freehand em um ícone na área de notificação com a dica "Freehand (Unofficial Windows)".
  - Clique no ícone para mostrar a janela. O menu tem Mostrar Freehand, Verificar atualizações… e Sair.
  - Na primeira vez em que a janela é ocultada, uma notificação única informa que o Freehand continua em execução na bandeja.
  - Ainda encerram o app: Sair, Arquivo → Sair, Ctrl+Q, desligamento do Windows e reinício/instalação de atualização.
  - Iniciar o Freehand novamente mostra a janela oculta.
- **Ajuda → Sobre o Freehand:**
  - versão da compilação e versão, tag e commit do upstream
  - aviso de compilação não oficial
  - link do repositório
  - licença e avisos de terceiros
- **Configurações → GitHub:**
  - detecta gh e Git for Windows com suas versões e instala qualquer um deles com winget após confirmação
  - faz login com `gh auth login --web` (exibe o código único e abre o navegador)
  - mostra a conta e oferece `gh auth setup-git` e desconectar
  - um interruptor adiciona o servidor MCP do GitHub, cujo token vem de `gh auth token` a cada chamada e nunca é armazenado pelo Freehand
- **Configurações → Servidores MCP → Adicionar do registro / repositório:**
  - pesquisa o MCP Registry oficial ou aceita uma URL de repositório GitHub (correspondência no registro primeiro; caso contrário, dedução pelos arquivos)
  - adiciona servidores npm (`npx`), PyPI (`uvx`), OCI (`docker`) e remotos (`streamable-http`, `sse`)
  - mostra o comando exato e cada configuração antes de executar qualquer coisa
  - salva segredos no Gerenciador de Credenciais do Windows
  - testa a conexão do servidor listando suas ferramentas
  - oferece instalações via winget de Node.js, uv e Docker
- **Configurações → Skills → Instalar…:**
  - instala skills a partir de um repositório GitHub, uma pasta dentro dele ou um .zip
  - pré-visualiza as skills e verifica o front matter
  - instala a pasta inteira de cada skill
  - recusa arquivos com path traversal ou links
- **Referências de configuração MCP:**
  - `${secret:NAME}` (Gerenciador de Credenciais) e `${gh:token}` são resolvidos quando um servidor inicia e nunca são gravados em `config.json`
  - o cliente MCP fala o transporte HTTP+SSE mais antigo (`"transport": "sse"`)
- **CI:** o teste de fumaça do instalador monitora duas inicializações comuns do aplicativo e falha se aparecer alguma janela de console.

### Corrigido
- **Uma janela cmd podia piscar ao iniciar o aplicativo.**
  - O inicializador do servidor agora inicia sem console algum (`DETACHED_PROCESS`).
  - O servidor em segundo plano oculta qualquer console recebido.
- **O seletor de modelos de nova sessão listava os mesmos modelos duas vezes** ("ChatGPT" e "OpenAI").
  - Causa: uma conexão legada da OpenAI sem chave recorria ao login do ChatGPT.
  - Uma conexão que coincide com o serviço, credenciais e modelos da conexão padrão não é mais exibida como grupo separado.
- **Listas suspensas nas Configurações ficavam ilegíveis no tema escuro** (texto claro na lista branca do Windows). Suas opções agora recebem as cores do tema.
- **Remover uma skill** agora exclui toda a pasta dela (após confirmação), não apenas `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Adicionado
- Primeira compilação nativa Windows x64 do FreeHand v0.1.3: a CLI, o servidor em segundo plano e o aplicativo de desktop, sem WSL, atualizando a partir dos lançamentos deste repositório.
