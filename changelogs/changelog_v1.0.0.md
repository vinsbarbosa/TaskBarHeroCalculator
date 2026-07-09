# Changelog - THB Calculator

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

## [1.0.0] - 2026-07-09

### Adicionado
- Versão inicial estruturada modularmente em `ui` e `core`.
- Interface gráfica com design inspirado em RPG (estética de livro de runas/pedra).
- Funcionalidade de seleção de região transparente de tela para rastreamento de EXP e Gold.
- Processador OCR para ler dados numéricos de EXP e Gold em tempo real.
- Exportador de dados para planilha Excel (`.xlsx`).
- Seletores para nível atualizados para: Normal, Pesadelo, Inferno, Tormento.
- Adicionado seletor de Ato (Ato 1, Ato 2, Ato 3) na interface gráfica, integrado aos logs em tempo real e na planilha de Excel.
- O botão Iniciar agora apenas inicia a captura com o que estiver calibrado (seja apenas EXP, apenas Gold, ou ambos), mostrando um erro se nenhum estiver calibrado. A calibração de região é exclusiva dos botões superiores.
- Visual do aplicativo totalmente repensado: Janela sem bordas (custom skin) com o plano de fundo rúnico de pedra/livro, botões customizados baseados em imagens medievais, seletores de personagens estilizados a partir dos assets enviados e controles personalizados de janela (fechar/minimizar).
- Implementação de cálculo dinâmico de EXP/h e Gold/h em tempo real exibido no painel de estatísticas e gravados em novas colunas no Excel.
- Novo Dashboard Interativo (Overview): acessado pelo botão ampliado `📊` na barra de cabeçalho. Permite filtrar runs anteriores a partir do banco de dados acumulado no arquivo unificado `Histórico Geral.xlsx`, exibindo o ID da Run, tempo decorrido final de run, composição ativa, gold inicial, gold ganho, exp inicial, exp ganha, dificuldade (nível), ato, fase, e uma tabela detalhada com os ticks de log e tempo decorrido de cada run.
- Adicionado seletor de "Duração da Run" na interface gráfica (entre a seleção de composição de personagens e os botões de ação) com as opções de 15 Seg, 30 Seg, 1 Min e Endless. O rastreador encerra e exporta a run automaticamente assim que o tempo limite é atingido.
- Criação automática de pasta da Run (`runs/run_xxxx/run.xlsx`) a cada clique em Iniciar. Ao clicar em Parar (ou atingir o tempo programado), os dados da sessão são automaticamente exportados tanto na pasta da run individual quanto inseridos no arquivo geral `Histórico Geral.xlsx`.
- O contador "Tempo Restante" foi alterado para "Tempo Decorrido" progressivo (count-up) e o tempo final decorrido de cada run é gravado na coluna "Tempo Decorrido" do último registro da planilha daquela run no Excel.
- Correção do botão de Minimizar para compatibilidade total com o modo sem bordas (borderless) nativo do Windows.
- Salvamento acumulativo no histórico Excel: o arquivo `.xlsx` agora funciona de forma incremental (adiciona dados no final sem apagar sessões anteriores) identificando as execuções com a coluna de sessão `ID:0001`, `ID:0002`...
- Botões interativos de calibração que mudam dinamicamente de estado (`Calibrar região EXP: INCOMPLETE/DONE` e `Calibrar região Gold: INCOMPLETE/DONE`).
- Script de inicialização automática `run.bat` para facilidade de testes no Windows.
