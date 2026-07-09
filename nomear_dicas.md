# Dicas de Nomenclatura para Interface Gráfica (GUI) - THB Calculator

Com base no rascunho enviado, aqui está uma sugestão de nomenclatura clara, padronizada e semântica para os elementos da interface. Essa nomenclatura ajuda a manter o código limpo, legível e modular.

## 1. Janela Principal (Container Superior)
* **Sugestão:** `MainWindow` ou `CalculadoraApp`
* **Descrição:** O container/janela principal que agrupa todo o programa.

## 2. Botões Superiores (Seleção de Região)
* **Botão "Calc. Exp":**
  * **Código:** `btn_calc_exp` ou `BtnCalcExp`
  * **Descrição:** Aciona a seleção da área de EXP na tela.
* **Botão "Calcular Gold":**
  * **Código:** `btn_calc_gold` ou `BtnCalcGold`
  * **Descrição:** Aciona a seleção da área de Gold na tela.

## 3. Área de Log (Painel Central Esquerdo)
* **Container do Log:** `log_container` ou `LogFrame`
* **Título "LOG":** `lbl_log_title` (Label Log)
* **Visualizador de Texto do Log:** `txt_log_display` ou `LogTextArea`
  * **Descrição:** Onde as linhas com timestamp, EXP/Gold e composição ativa serão impressas constantemente.

## 4. Seletores de Nível e Fase (Centro-Esquerdo)
* **Dropdown/Combobox de Nível:** `cb_nivel` ou `CbNivel` (valores: Normal, Difícil, etc.)
* **Dropdown/Combobox de Fase:** `cb_fase` ou `CbFase` (valores: Fase 1, Fase 2, etc.)

## 5. Seletores de Composição de Personagens (Checkboxes / Toggles)
Estes representam quais personagens estão ativos na composição:
* **Knight:** `chk_char_knight` ou `ToggleKnight`
* **Sorcerer:** `chk_char_sorcerer` or `ToggleSorcerer`
* **Ranger:** `chk_char_ranger` or `ToggleRanger`
* **Hunter:** `chk_char_hunter` or `ToggleHunter`
* **Slayer:** `chk_char_slayer` or `ToggleSlayer`

## 6. Botões de Controle Inferiores (Esquerdo)
* **Botão "Parar":** `btn_parar` ou `BtnStop`
* **Botão "Iniciar":** `btn_iniciar` ou `BtnStart`

## 7. Botão Download Excel (Pode ser adicionado no painel direito ou inferior)
* **Botão "Download Excel":** `btn_download_excel` ou `BtnDownloadExcel`

---

## Dica de Estilo de Código (Padrão)
* Se usar **Python/Tkinter**: Prefira snake_case para variáveis (`btn_calc_exp`, `chk_char_knight`).
* Se usar **PascalCase**: Excelente para nomear classes de componentes customizados (`RegionSelectorWindow`, `CharacterToggle`).
