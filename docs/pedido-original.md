 vamos criar uma aplicação TUI para poder ler as tasks criadas no padrão que a skill managing-backlog-tasks gera.

  Na aplicação quero poder escolher a onde ele vai ler as tasks pela interface. assim, posso alterar entre projetos sem ter que fechar e abrir a aplicação.

  a aplicação deve ser capaz de ler tanto as tasks se eu tiver apontado para a pasta backlog (logo, iria ler no mesmo nível em que eu apontei) como se eu tiver apontado a pasta do projeto (aí iria procurar a pasta backlog no nível em que eu apontei e ler as tasks dentro dessa pasta). Caso nenhum dos dois cenários ocorram, um alerta deve ser dado, informando que nenhuma estrutura de backlog e tasks foi encontrada no diretório apontado.

  Quero tmbm poder ordenar as tasks por nome e prioridade
  Além de de apresenta-las em 3 colulas
   - To Do
   - In Progress
   - Done (Refused será listada em Done tmbm)
  A distinção entre Dserá que Done usará um cor mais "apacada" que refused.

  Devo poder navegar pelo teclado entre as tasks.

  Ao clicar ou dar enter em uma, ou clickar com o mouse sobre ela,
  uma janela interna ormações da task.
  Do cabeçalho devevo
   - Id
   - Title
   - Status
   - Chield of (se existir)
   - Dependencies (se
   - Related to (se e
  A ordem de apresentação, deve ser a ordem da lista que informei.

  Com a seta para cimder navegar pelotexto na tela (similar ao less).

  Com o TAB devo nave inicial, mas sem
  destaque, assim queiption, Acceptance
  Criteria e Implemenm, tmbm os campos
  child_of, dependencestiver um desses
  campos que associamutilizar a seta
  para direita e esquasks listadas.

  Shift + TAB faz a n

estar destacados (por exemplo, colocarndo uma cor no fundo do
  texto).

  A navegação deve soco estiver em
  Implementation Steoco deve ir para ID
  novamente, desta vco está nele

  Quando o foco estiu eu clickar sobreela, essa task deve ser aberta sobre a primeira janela.

  Uma janela com as informações das tasks deve ser fechada com 'q',
  ou 'ESQ'.

  Caso mais de uma j outra, o
  comportamento devear uma, eu "volto"
  para que eu estava de ser fechada.

  para cehar a aplicou ESQ na tela
  principal e confirp-up que deve
  aparecer. O pop-upo quer realmente
  sair.

  As opções seram Sim e Não. Sim e Não serão clickaveis. Mas, tmbm
  deve ser possível , ou n e esq, para
  não. Total de 4 op
  Para deixar claro o válidas, colocar
  um underscore sobr

  Vamos desenvolver essa aplicação em
  /home/ditoro/Proje

  Utilize a skill sunejar e desenvolver
  toda essa task.

  Pode tomar todas a
  Você tem permissãoe quiser.
  Voce tem permissão de uso de SUDO.
  Sudo, atualmente, ar a senha.

  Vou voltar daqui 8 completa para eu
  testar.

  Utilize boas prátie-se de utilizar
  TDD.

  Utilize cores insp(https://draculatheme.com/)

  Me surpreenda com bons resultados.