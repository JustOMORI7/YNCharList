import sys, os, ctypes, json
try:
    import winreg
except ImportError:
    winreg = None  # Windows dışında (Linux, macOS)
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QLabel, QFileDialog, QTextEdit, QComboBox,
    QMessageBox, QListWidget, QListWidgetItem, QAction,
    QActionGroup, QMainWindow, QStyleFactory, QDialog
)
from PyQt5.QtGui import QPalette, QColor, QFont, QIcon
from PyQt5.QtCore import Qt, QSettings, QMimeData
from PyQt5.QtWidgets import QApplication as QApp

SETS_DIR = "sets"

# ── Çeviriler ──────────────────────────────────────────────────────────────────

TRANSLATIONS = {
    "en": {
        "window_title":       "YNCharList",
        "search_ph":          "Search sets...",
        "select_all":         "Select All",
        "clear_all":          "Clear All",
        "add_set":            "+ Add Set",
        "delete_set":         "- Delete Set",
        "output_dir":         "Output directory:",
        "file_name":          "File name:",
        "format":             "Format:",
        "unicode_range":      "Unicode range:",
        "preview":            "Preview:",
        "browse":             "Browse",
        "save":               "Save",
        "n_chars":            "{n} characters",
        "fmt0":               "One per line",
        "fmt1":               "Comma separated",
        "fmt2":               "Space separated",
        "fmt3":               "JSON array",
        "dup_mode":           "Duplicate handling:",
        "dup_only_common":    "Only common characters",
        "dup_unique":         "Unique (deduplicate)",
        "dup_all":            "All characters (no filtering)",
        "sort_mode":          "Sort by:",
        "sort_manual":        "Manual (original order)",
        "sort_unicode":       "Unicode (by code point)",
        "preview_fullscreen": "Fullscreen Preview",
        "preview_search":     "Search in preview",
        "preview_page":       "Page {current} of {total}",
        "preview_close":      "Close",
        "preview_next":       "Next",
        "preview_prev":       "Previous",
        "preview_prev":       "Previous",
        "menu_language":      "Language",
        # Errors / OK
        "err_select_set":     "Error: Please select at least one set.",
        "err_invalid_dir":    "Error: Please select a valid output directory.",
        "err_no_filename":    "Error: Please enter a file name.",
        "err_invalid_range":  "Error: Invalid Unicode range. Use format U+XXXX.",
        "err_no_chars":       "Error: No characters match the selected range/sets.",
        "err_cancelled":      "Error: Save cancelled by user.",
        "err_no_delete":      "Error: No sets selected to delete.",
        "err_copy":           "Error copying {name}: {e}",
        "err_delete":         "Error deleting {name}: {e}",
        "err_save_file":      "Error saving file: {e}",
        "err_drop":           "Error: {e}",
        "ok_added":           "OK: Added {n} set(s) successfully.",
        "ok_deleted":         "OK: Deleted {n} set(s).",
        "ok_saved":           "OK: Saved {n} characters to:\n{path}",
        "ok_drop":            "OK: Added {n} set(s) via drag & drop.",
        # Dialogs
        "dlg_file_exists":    "File exists",
        "dlg_overwrite_q":    "'{name}' already exists. Overwrite?",
        "dlg_delete_title":   "Delete Sets",
        "dlg_delete_q":       "Delete the following sets?\n{names}",
        "dlg_file_filter":    "Text Files (*.txt)",
        "dlg_add_title":      "Add Set(s)",
        "dlg_dir_title":      "Select Output Directory",
    },
    "tr": {
        "window_title":       "YNCharList",
        "search_ph":          "Set ara...",
        "select_all":         "Tümünü Seç",
        "clear_all":          "Seçimi Kaldır",
        "add_set":            "+ Set Ekle",
        "delete_set":         "- Set Sil",
        "output_dir":         "Çıktı dizini:",
        "file_name":          "Dosya adı:",
        "format":             "Format:",
        "unicode_range":      "Unicode aralığı:",
        "preview":            "Önizleme:",
        "browse":             "Gözat",
        "save":               "Kaydet",
        "n_chars":            "{n} karakter",
        "fmt0":               "Her satıra bir",
        "fmt1":               "Virgülle ayrılmış",
        "fmt2":               "Boşlukla ayrılmış",
        "fmt3":               "JSON dizisi",
        "dup_mode":           "Çoklama işleme:",
        "dup_only_common":    "Sadece ortak karakterler",
        "dup_unique":         "Benzersiz (çokalanları sil)",
        "dup_all":            "Tüm karakterler (filtreleme yok)",
        "sort_mode":          "Sırala:",
        "sort_manual":        "Manuel (orijinal sıra)",
        "sort_unicode":       "Unicode (kod noktasına göre)",
        "preview_fullscreen": "Tam Ekran Önizleme",
        "preview_search":     "Önizlemede ara",
        "preview_page":       "{current}. sayfa / {total}",
        "preview_close":      "Kapat",
        "preview_next":       "Sonraki",
        "preview_prev":       "Önceki",
        "preview_prev":       "Önceki",
        "menu_language":      "Dil",
        # Errors / OK
        "err_select_set":     "Hata: Lütfen en az bir set seçin.",
        "err_invalid_dir":    "Hata: Lütfen geçerli bir çıktı dizini seçin.",
        "err_no_filename":    "Hata: Lütfen bir dosya adı girin.",
        "err_invalid_range":  "Hata: Geçersiz Unicode aralığı. U+XXXX formatını kullanın.",
        "err_no_chars":       "Hata: Seçilen aralık/setlerde eşleşen karakter yok.",
        "err_cancelled":      "Hata: Kaydetme kullanıcı tarafından iptal edildi.",
        "err_no_delete":      "Hata: Silinecek set seçilmedi.",
        "err_copy":           "Hata kopyalanırken {name}: {e}",
        "err_delete":         "Hata silinirken {name}: {e}",
        "err_save_file":      "Dosya kaydedilirken hata: {e}",
        "err_drop":           "Hata: {e}",
        "ok_added":           "OK: {n} set başarıyla eklendi.",
        "ok_deleted":         "OK: {n} set silindi.",
        "ok_saved":           "OK: {n} karakter kaydedildi:\n{path}",
        "ok_drop":            "OK: Sürükle-bırak ile {n} set eklendi.",
        # Dialogs
        "dlg_file_exists":    "Dosya mevcut",
        "dlg_overwrite_q":    "'{name}' zaten mevcut. Üzerine yazılsın mı?",
        "dlg_delete_title":   "Setleri Sil",
        "dlg_delete_q":       "Aşağıdaki setler silinsin mi?\n{names}",
        "dlg_file_filter":    "Metin Dosyaları (*.txt)",
        "dlg_add_title":      "Set Ekle",
        "dlg_dir_title":      "Çıktı Dizini Seç",
    },
    "fr": {
        "window_title":       "YNCharList",
        "search_ph":          "Rechercher des ensembles...",
        "select_all":         "Tout sélectionner",
        "clear_all":          "Tout effacer",
        "add_set":            "+ Ajouter",
        "delete_set":         "- Supprimer",
        "output_dir":         "Répertoire de sortie:",
        "file_name":          "Nom du fichier:",
        "format":             "Format:",
        "unicode_range":      "Plage Unicode:",
        "preview":            "Aperçu:",
        "browse":             "Parcourir",
        "save":               "Sauvegarder",
        "n_chars":            "{n} caractères",
        "fmt0":               "Un par ligne",
        "fmt1":               "Séparés par des virgules",
        "fmt2":               "Séparés par des espaces",
        "fmt3":               "Tableau JSON",
        "dup_mode":           "Gestion des doublons:",
        "dup_only_common":    "Uniquement les caractères communs",
        "dup_unique":         "Unique (supprimer les doublons)",
        "dup_all":            "Tous les caractères (pas de filtre)",
        "sort_mode":          "Trier par:",
        "sort_manual":        "Manuel (ordre d'origine)",
        "sort_unicode":       "Unicode (par point de code)",
        "preview_fullscreen": "Aperçu plein écran",
        "preview_search":     "Rechercher dans l'aperçu",
        "preview_page":       "Page {current} sur {total}",
        "preview_close":      "Fermer",
        "preview_next":       "Suivant",
        "preview_prev":       "Précédent",
        "preview_prev":       "Précédent",
        "menu_language":      "Langue",
        "err_select_set":     "Erreur: Veuillez sélectionner au moins un ensemble.",
        "err_invalid_dir":    "Erreur: Veuillez sélectionner un répertoire de sortie valide.",
        "err_no_filename":    "Erreur: Veuillez entrer un nom de fichier.",
        "err_invalid_range":  "Erreur: Plage Unicode invalide. Utilisez le format U+XXXX.",
        "err_no_chars":       "Erreur: Aucun caractère ne correspond à la plage/ensembles sélectionnés.",
        "err_cancelled":      "Erreur: Sauvegarde annulée par l'utilisateur.",
        "err_no_delete":      "Erreur: Aucun ensemble sélectionné pour la suppression.",
        "err_copy":           "Erreur lors de la copie de {name}: {e}",
        "err_delete":         "Erreur lors de la suppression de {name}: {e}",
        "err_save_file":      "Erreur lors de la sauvegarde du fichier: {e}",
        "err_drop":            "Erreur: {e}",
        "ok_added":           "OK: {n} ensemble(s) ajouté(s) avec succès.",
        "ok_deleted":         "OK: {n} ensemble(s) supprimé(s).",
        "ok_saved":           "OK: {n} caractères sauvegardés dans:\n{path}",
        "ok_drop":            "OK: {n} ensemble(s) ajouté(s) via glisser-déposer.",
        "dlg_file_exists":    "Le fichier existe déjà",
        "dlg_overwrite_q":    "'{name}' existe déjà. Remplacer?",
        "dlg_delete_title":   "Supprimer les ensembles",
        "dlg_delete_q":       "Supprimer les ensembles suivants?\n{names}",
        "dlg_file_filter":    "Fichiers texte (*.txt)",
        "dlg_add_title":      "Ajouter des ensembles",
        "dlg_dir_title":      "Sélectionner le répertoire de sortie",
    },
    "es": {
        "window_title":       "YNCharList",
        "search_ph":          "Buscar conjuntos...",
        "select_all":         "Seleccionar todo",
        "clear_all":          "Limpiar todo",
        "add_set":            "+ Añadir conjunto",
        "delete_set":         "- Borrar conjunto",
        "output_dir":         "Directorio de salida:",
        "file_name":          "Nombre del archivo:",
        "format":             "Formato:",
        "unicode_range":      "Rango Unicode:",
        "preview":            "Vista previa:",
        "browse":             "Explorar",
        "save":               "Guardar",
        "n_chars":            "{n} caracteres",
        "fmt0":               "Uno por línea",
        "fmt1":               "Separado por comas",
        "fmt2":               "Separado por espacios",
        "fmt3":               "Matriz JSON",
        "dup_mode":           "Manejo de duplicados:",
        "dup_only_common":    "Solo caracteres comunes",
        "dup_unique":         "Único (eliminar duplicados)",
        "dup_all":            "Todos los caracteres (sin filtrar)",
        "sort_mode":          "Ordenar por:",
        "sort_manual":        "Manual (orden original)",
        "sort_unicode":       "Unicode (por punto de código)",
        "preview_fullscreen": "Vista previa a pantalla completa",
        "preview_search":     "Buscar en vista previa",
        "preview_page":       "Página {current} de {total}",
        "preview_close":      "Cerrar",
        "preview_next":       "Siguiente",
        "preview_prev":       "Anterior",
        "preview_prev":       "Anterior",
        "menu_language":      "Idioma",
        "err_select_set":     "Error: Seleccione al menos un conjunto.",
        "err_invalid_dir":    "Error: Seleccione un directorio de salida válido.",
        "err_no_filename":    "Error: Ingrese un nombre de archivo.",
        "err_invalid_range":  "Error: Rango Unicode inválido. Use el formato U+XXXX.",
        "err_no_chars":       "Error: Ningún carácter coincide con el rango/conjuntos seleccionados.",
        "err_cancelled":      "Error: Guardado cancelado por el usuario.",
        "err_no_delete":      "Error: No hay conjuntos seleccionados para borrar.",
        "err_copy":           "Error al copiar {name}: {e}",
        "err_delete":         "Error al borrar {name}: {e}",
        "err_save_file":      "Error al guardar el archivo: {e}",
        "err_drop":            "Error: {e}",
        "ok_added":           "OK: {n} conjunto(s) añadido(s) con éxito.",
        "ok_deleted":         "OK: {n} conjunto(s) borrado(s).",
        "ok_saved":           "OK: {n} caracteres guardados en:\n{path}",
        "ok_drop":            "OK: {n} conjunto(s) añadido(s) mediante arrastrar y soltar.",
        "dlg_file_exists":    "El archivo ya existe",
        "dlg_overwrite_q":    "'{name}' ya existe. ¿Sobrescribir?",
        "dlg_delete_title":   "Borrar conjuntos",
        "dlg_delete_q":       "¿Borrar los siguientes conjuntos?\n{names}",
        "dlg_file_filter":    "Archivos de texto (*.txt)",
        "dlg_add_title":      "Añadir conjunto(s)",
        "dlg_dir_title":      "Seleccionar directorio de salida",
    },
    "it": {
        "window_title":       "YNCharList",
        "search_ph":          "Cerca set...",
        "select_all":         "Seleziona tutto",
        "clear_all":          "Cancella tutto",
        "add_set":            "+ Aggiungi set",
        "delete_set":         "- Elimina set",
        "output_dir":         "Directory di output:",
        "file_name":          "Nome file:",
        "format":             "Formato:",
        "unicode_range":      "Intervallo Unicode:",
        "preview":            "Anteprima:",
        "browse":             "Sfoglia",
        "save":               "Salva",
        "n_chars":            "{n} caratteri",
        "fmt0":               "Uno per riga",
        "fmt1":               "Separati da virgola",
        "fmt2":               "Separati da spazio",
        "fmt3":               "Array JSON",
        "dup_mode":           "Gestione duplicati:",
        "dup_only_common":    "Solo caratteri comuni",
        "dup_unique":         "Unico (rimuovi duplicati)",
        "dup_all":            "Tutti i caratteri (nessun filtro)",
        "sort_mode":          "Ordina per:",
        "sort_manual":        "Manuale (ordine originale)",
        "sort_unicode":       "Unicode (per punto di codice)",
        "preview_fullscreen": "Anteprima a schermo intero",
        "preview_search":     "Cerca nell'anteprima",
        "preview_page":       "Pagina {current} di {total}",
        "preview_close":      "Chiudi",
        "preview_next":       "Avanti",
        "preview_prev":       "Precedente",
        "preview_prev":       "Precedente",
        "menu_language":      "Lingua",
        "err_select_set":     "Errore: Seleziona almeno un set.",
        "err_invalid_dir":    "Errore: Seleziona una directory di output valida.",
        "err_no_filename":    "Errore: Inserisci un nome file.",
        "err_invalid_range":  "Errore: Intervallo Unicode non valido. Usa il formato U+XXXX.",
        "err_no_chars":       "Errore: Nessun carattere corrisponde all'intervallo/set selezionati.",
        "err_cancelled":      "Errore: Salvataggio annullato dall'utente.",
        "err_no_delete":      "Errore: Nessun set selezionato per l'eliminazione.",
        "err_copy":           "Errore durante la copia di {name}: {e}",
        "err_delete":         "Errore durante l'eliminazione di {name}: {e}",
        "err_save_file":      "Errore durante il salvataggio del file: {e}",
        "err_drop":            "Errore: {e}",
        "ok_added":           "OK: {n} set aggiunto/i con successo.",
        "ok_deleted":         "OK: {n} set eliminato/i.",
        "ok_saved":           "OK: {n} caratteri salvati in:\n{path}",
        "ok_drop":            "OK: {n} set aggiunto/i tramite drag & drop.",
        "dlg_file_exists":    "Il file esiste già",
        "dlg_overwrite_q":    "'{name}' esiste già. Sovrascrivere?",
        "dlg_delete_title":   "Elimina set",
        "dlg_delete_q":       "Eliminare i seguenti set?\n{names}",
        "dlg_file_filter":    "File di testo (*.txt)",
        "dlg_add_title":      "Aggiungi set",
        "dlg_dir_title":      "Seleziona directory di output",
    },
    "ru": {
        "window_title":       "YNCharList",
        "search_ph":          "Поиск наборов...",
        "select_all":         "Выбрать все",
        "clear_all":          "Очистить все",
        "add_set":            "+ Добавить набор",
        "delete_set":         "- Удалить набор",
        "output_dir":         "Выходной каталог:",
        "file_name":          "Имя файла:",
        "format":             "Формат:",
        "unicode_range":      "Диапазон Юникода:",
        "preview":            "Предпросмотр:",
        "browse":             "Обзор",
        "save":               "Сохранить",
        "n_chars":            "{n} символов",
        "fmt0":               "По одному в строке",
        "fmt1":               "Через запятую",
        "fmt2":               "Через пробел",
        "fmt3":               "Массив JSON",
        "dup_mode":           "Обработка дубликатов:",
        "dup_only_common":    "Только общие символы",
        "dup_unique":         "Уникальные (без повторов)",
        "dup_all":            "Все символы (без фильтрации)",
        "sort_mode":          "Сортировать по:",
        "sort_manual":        "Вручную (исходный порядок)",
        "sort_unicode":       "Юникод (по коду)",
        "preview_fullscreen": "Полноэкранный предпросмотр",
        "preview_search":     "Поиск в предпросмотре",
        "preview_page":       "Страница {current} из {total}",
        "preview_close":      "Закрыть",
        "preview_next":       "Следующая",
        "preview_prev":       "Предыдущая",
        "preview_prev":       "Предыдущая",
        "menu_language":      "Язык",
        "err_select_set":     "Ошибка: Выберите хотя бы один набор.",
        "err_invalid_dir":    "Ошибка: Выберите корректный выходной каталог.",
        "err_no_filename":    "Ошибка: Введите имя файла.",
        "err_invalid_range":  "Ошибка: Недопустимый диапазон Юникода. Используйте формат U+XXXX.",
        "err_no_chars":       "Ошибка: Нет символов, соответствующих выбранному диапазону/наборам.",
        "err_cancelled":      "Ошибка: Сохранение отменено пользователем.",
        "err_no_delete":      "Ошибка: Не выбраны наборы для удаления.",
        "err_copy":           "Ошибка копирования {name}: {e}",
        "err_delete":         "Ошибка удаления {name}: {e}",
        "err_save_file":      "Ошибка сохранения файла: {e}",
        "err_drop":            "Ошибка: {e}",
        "ok_added":           "OK: {n} набор(ов) успешно добавлено.",
        "ok_deleted":         "OK: {n} набор(ов) удалено.",
        "ok_saved":           "OK: {n} символов сохранено в:\n{path}",
        "ok_drop":            "OK: {n} набор(ов) добавлено через drag & drop.",
        "dlg_file_exists":    "Файл существует",
        "dlg_overwrite_q":    "'{name}' уже существует. Перезаписать?",
        "dlg_delete_title":   "Удалить наборы",
        "dlg_delete_q":       "Удалить следующие наборы?\n{names}",
        "dlg_file_filter":    "Текстовые файлы (*.txt)",
        "dlg_add_title":      "Добавить наборы",
        "dlg_dir_title":      "Выбрать выходной каталог",
    },
}


class CharLister(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(200, 200, 960, 580)
        self.setAcceptDrops(True)

        self.settings = QSettings("UnicodeCharLister", "CharLister")
        self._current_lang  = self.settings.value("language", "en")

        # Icon setup
        icon_path = "yncharlist.ico"
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        central = QWidget()
        self.setCentralWidget(central)

        self._build_menubar()
        self._build_ui(central)
        self.load_sets()

    # ── Kısayol: çeviri ───────────────────────────────────────────────────────

    def _t(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS.get(self._current_lang, TRANSLATIONS["en"]).get(key, key)
        return text.format(**kwargs) if kwargs else text

    def _build_menubar(self):
        mb = self.menuBar()
        mb.clear()

        # ── Dil menüsü ────────────────────────────────────────────────────────
        self._lang_menu = mb.addMenu(self._t("menu_language"))
        lg = QActionGroup(self)
        lg.setExclusive(True)
        langs = [
            ("en", "English"), ("tr", "Türkçe"), ("fr", "Français"),
            ("es", "Español"), ("it", "Italiano"), ("ru", "Русский")
        ]
        for key, label in langs:
            act = QAction(label, self, checkable=True)
            act.setData(("lang", key))
            act.setChecked(key == self._current_lang)
            act.triggered.connect(lambda checked, k=key: self._on_language(k))
            lg.addAction(act)
            self._lang_menu.addAction(act)
        self._lang_actions_group = lg

    def _on_language(self, key: str):
        self._current_lang = key
        self.settings.setValue("language", key)
        self._retranslate_ui()

    # ── UI İnşa ───────────────────────────────────────────────────────────────

    def _build_ui(self, central: QWidget):
        main_layout = QHBoxLayout(central)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(12, 12, 12, 12)

        # ── Sol Panel ─────────────────────────────────────────────────────────
        left_panel = QVBoxLayout()
        left_panel.setSpacing(8)

        self.search_bar = QLineEdit()
        self.search_bar.textChanged.connect(self.filter_sets)
        left_panel.addWidget(self.search_bar)

        self.list_widget = QListWidget()
        self.list_widget.setDragDropMode(QListWidget.InternalMove)
        self.list_widget.setDefaultDropAction(Qt.MoveAction)
        self.list_widget.itemChanged.connect(self.update_preview)
        self.list_widget.model().rowsMoved.connect(self.update_preview)
        left_panel.addWidget(self.list_widget)

        row1 = QHBoxLayout()
        self.btn_select_all = self._make_btn("", self.select_all)
        self.btn_clear_all  = self._make_btn("", self.clear_all)
        row1.addWidget(self.btn_select_all)
        row1.addWidget(self.btn_clear_all)
        left_panel.addLayout(row1)

        row2 = QHBoxLayout()
        self.btn_add_set    = self._make_btn("", self.add_set,    accent=True)
        self.btn_delete_set = self._make_btn("", self.delete_set, danger=True)
        row2.addWidget(self.btn_add_set)
        row2.addWidget(self.btn_delete_set)
        left_panel.addLayout(row2)

        # ── Sağ Panel ─────────────────────────────────────────────────────────
        right_panel = QVBoxLayout()
        right_panel.setSpacing(10)

        # Output directory
        dir_row = QHBoxLayout()
        self.lbl_output_dir = QLabel()
        self.lbl_output_dir.setMinimumWidth(120)
        self.dir_input = QLineEdit()
        last_dir = self.settings.value("last_directory", "")
        if last_dir:
            self.dir_input.setText(last_dir)
        self.btn_browse = QPushButton()
        self.btn_browse.setFixedWidth(70)
        self.btn_browse.clicked.connect(self.select_directory)
        dir_row.addWidget(self.lbl_output_dir)
        dir_row.addWidget(self.dir_input)
        dir_row.addWidget(self.btn_browse)
        right_panel.addLayout(dir_row)

        # File name
        file_row = QHBoxLayout()
        self.lbl_file_name = QLabel()
        self.lbl_file_name.setMinimumWidth(120)
        self.file_input = QLineEdit("chars.txt")
        file_row.addWidget(self.lbl_file_name)
        file_row.addWidget(self.file_input)
        right_panel.addLayout(file_row)

        # Format
        fmt_row = QHBoxLayout()
        self.lbl_format = QLabel()
        self.lbl_format.setMinimumWidth(120)
        self.fmt_combo = QComboBox()
        fmt_row.addWidget(self.lbl_format)
        fmt_row.addWidget(self.fmt_combo)
        right_panel.addLayout(fmt_row)

        # Duplicate handling mode
        dup_row = QHBoxLayout()
        self.lbl_dup_mode = QLabel()
        self.lbl_dup_mode.setMinimumWidth(120)
        self.dup_combo = QComboBox()
        self.dup_combo.addItem("only_common", "only_common")   # Sadece ortak karakterler
        self.dup_combo.addItem("unique", "unique")             # Benzersiz karakterler
        self.dup_combo.addItem("all", "all")                   # Tüm karakterler (varsayılan)
        self.dup_combo.setCurrentIndex(2)  # Varsayılan: tüm karakterler
        self.dup_combo.currentIndexChanged.connect(self.update_preview)  # Preview güncelle
        dup_row.addWidget(self.lbl_dup_mode)
        dup_row.addWidget(self.dup_combo)
        right_panel.addLayout(dup_row)

        # Sort mode
        sort_row = QHBoxLayout()
        self.lbl_sort_mode = QLabel()
        self.lbl_sort_mode.setMinimumWidth(120)
        self.sort_combo = QComboBox()
        self.sort_combo.addItem("manual", "manual")            # Manuel sıralama
        self.sort_combo.addItem("unicode", "unicode")          # Unicode sıralama
        self.sort_combo.setCurrentIndex(0)  # Varsayılan: manuel
        self.sort_combo.currentIndexChanged.connect(self.update_preview)  # Preview güncelle
        self.sort_combo.setCurrentIndex(0)  # Varsayılan: manuel
        sort_row.addWidget(self.lbl_sort_mode)
        sort_row.addWidget(self.sort_combo)
        right_panel.addLayout(sort_row)

        # Unicode range
        range_row = QHBoxLayout()
        self.lbl_range = QLabel()
        self.lbl_range.setMinimumWidth(120)
        self.range_start = QLineEdit()
        self.range_start.setPlaceholderText("U+0000")
        self.range_start.setFixedWidth(80)
        self.range_end = QLineEdit()
        self.range_end.setPlaceholderText("U+10FFFF")
        self.range_end.setFixedWidth(90)
        self.lbl_range_dash = QLabel("–")
        range_row.addWidget(self.lbl_range)
        range_row.addWidget(self.range_start)
        range_row.addWidget(self.lbl_range_dash)
        range_row.addWidget(self.range_end)
        range_row.addStretch()
        right_panel.addLayout(range_row)

        # Quick range presets
        quick_range_row = QHBoxLayout()
        quick_range_row.addSpacing(120)
        quick_range_lbl = QLabel("Quick:")
        quick_range_row.addWidget(quick_range_lbl)
        
        self.btn_range_all = QPushButton("All")
        self.btn_range_all.setFixedWidth(50)
        self.btn_range_all.clicked.connect(lambda: self._set_range(0x0000, 0x10FFFF))
        quick_range_row.addWidget(self.btn_range_all)
        
        self.btn_range_5k = QPushButton("1-5K")
        self.btn_range_5k.setFixedWidth(50)
        self.btn_range_5k.clicked.connect(lambda: self._set_range(0x0000, 0x1387))
        quick_range_row.addWidget(self.btn_range_5k)
        
        self.btn_range_10k = QPushButton("1-10K")
        self.btn_range_10k.setFixedWidth(55)
        self.btn_range_10k.clicked.connect(lambda: self._set_range(0x0000, 0x2710))
        quick_range_row.addWidget(self.btn_range_10k)
        
        self.btn_range_basic_latin = QPushButton("ASCII")
        self.btn_range_basic_latin.setFixedWidth(50)
        self.btn_range_basic_latin.clicked.connect(lambda: self._set_range(0x0000, 0x007F))
        quick_range_row.addWidget(self.btn_range_basic_latin)
        
        quick_range_row.addStretch()
        right_panel.addLayout(quick_range_row)

        # Preview header
        prev_header = QHBoxLayout()
        self.lbl_preview = QLabel()
        self.char_count_label = QLabel()
        prev_header.addWidget(self.lbl_preview)
        prev_header.addStretch()
        
        # Copy butonları
        self.btn_copy_preview = QPushButton("Copy")
        self.btn_copy_preview.setFixedWidth(50)
        self.btn_copy_preview.setFixedHeight(24)
        self.btn_copy_preview.setToolTip("Copy preview to clipboard")
        self.btn_copy_preview.clicked.connect(self.copy_preview)
        prev_header.addWidget(self.btn_copy_preview)
        
        # Fullscreen preview butonu
        self.btn_fullscreen_preview = QPushButton("⛶")
        self.btn_fullscreen_preview.setFixedWidth(30)
        self.btn_fullscreen_preview.setFixedHeight(24)
        self.btn_fullscreen_preview.setToolTip("Open fullscreen preview")
        self.btn_fullscreen_preview.clicked.connect(self.show_fullscreen_preview)
        prev_header.addWidget(self.btn_fullscreen_preview)
        
        prev_header.addWidget(self.char_count_label)
        right_panel.addLayout(prev_header)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setFixedHeight(100)
        self.preview.setFont(QFont("Segoe UI", 14))
        right_panel.addWidget(self.preview)

        self.btn_save = QPushButton()
        self.btn_save.setFixedHeight(38)
        self.btn_save.clicked.connect(self.save_file)
        right_panel.addWidget(self.btn_save)

        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setFixedHeight(120)
        right_panel.addWidget(self.console)

        main_layout.addLayout(left_panel, 2)
        main_layout.addLayout(right_panel, 3)

        # İlk çeviriyi uygula
        self._retranslate_ui()

    # ── Çeviri güncelleme ─────────────────────────────────────────────────────

    def _retranslate_ui(self):
        self.setWindowTitle(self._t("window_title"))
        self.search_bar.setPlaceholderText(self._t("search_ph"))

        self.btn_select_all.setText(self._t("select_all"))
        self.btn_clear_all.setText(self._t("clear_all"))
        self.btn_add_set.setText(self._t("add_set"))
        self.btn_delete_set.setText(self._t("delete_set"))

        self.lbl_output_dir.setText(self._t("output_dir"))
        self.lbl_file_name.setText(self._t("file_name"))
        self.lbl_format.setText(self._t("format"))
        self.lbl_dup_mode.setText(self._t("dup_mode"))
        self.lbl_range.setText(self._t("unicode_range"))
        self.lbl_preview.setText(self._t("preview"))
        self.btn_browse.setText(self._t("browse"))
        self.btn_save.setText(self._t("save"))

        # Format combo — seçimi koru
        prev_idx = self.fmt_combo.currentIndex()
        self.fmt_combo.blockSignals(True)
        self.fmt_combo.clear()
        self.fmt_combo.addItems([self._t(f"fmt{i}") for i in range(4)])
        self.fmt_combo.setCurrentIndex(max(prev_idx, 0))
        self.fmt_combo.blockSignals(False)

        # Duplicate handling combo — seçimi koru
        prev_dup_idx = self.dup_combo.currentIndex()
        self.dup_combo.blockSignals(True)
        self.dup_combo.clear()
        self.dup_combo.addItem(self._t("dup_only_common"), "only_common")
        self.dup_combo.addItem(self._t("dup_unique"), "unique")
        self.dup_combo.addItem(self._t("dup_all"), "all")
        self.dup_combo.setCurrentIndex(max(prev_dup_idx, 2))  # Varsayılan: 3. seçenek
        self.dup_combo.blockSignals(False)

        # Sort mode combo
        self.lbl_sort_mode.setText(self._t("sort_mode"))
        prev_sort_idx = self.sort_combo.currentIndex()
        self.sort_combo.blockSignals(True)
        self.sort_combo.clear()
        self.sort_combo.addItem(self._t("sort_manual"), "manual")
        self.sort_combo.addItem(self._t("sort_unicode"), "unicode")
        self.sort_combo.setCurrentIndex(max(prev_sort_idx, 0))  # Varsayılan: manuel
        self.sort_combo.blockSignals(False)

        # Karakter sayısını güncelle
        self.update_preview()

        # Menü başlıklarını güncelle
        self._lang_menu.setTitle(self._t("menu_language"))


    # ── Buton fabrikası ────────────────────────────────────────────────────────

    def _make_btn(self, text, slot, accent=False, danger=False):
        btn = QPushButton(text)
        btn.clicked.connect(slot)
        return btn

    def _set_range(self, start: int, end: int):
        """Unicode aralığını ayarla (hex formatında)"""
        self.range_start.setText(f"U+{start:04X}")
        self.range_end.setText(f"U+{end:04X}")
        self.update_preview()

    def copy_preview(self):
        """Preview'deki karakterleri panoya kopyala"""
        text = self.preview.toPlainText()
        if text:
            QApp.instance().clipboard().setText(text)
            self.log_message("[OK] Preview copied to clipboard", kind="ok")
        else:
            self.log_message("[ERROR] Preview is empty", kind="error")

    def copy_all_chars(self):
        """Tüm seçili karakterleri panoya kopyala"""
        chars = self._collect_chars(respect_range=False)
        if chars:
            text = "".join(chars)
            QApp.instance().clipboard().setText(text)
            self.log_message(f"[OK] {len(chars)} characters copied to clipboard", kind="ok")
        else:
            self.log_message("[ERROR] No characters to copy", kind="error")

    # ── Yardımcı: tüm list öğeleri ────────────────────────────────────────────

    def _all_items(self):
        return [self.list_widget.item(i) for i in range(self.list_widget.count())]

    # ── Set Yükleme & Filtre ───────────────────────────────────────────────────

    def load_sets(self):
        self.list_widget.blockSignals(True)
        self.list_widget.clear()
        if not os.path.exists(SETS_DIR):
            os.makedirs(SETS_DIR)
        
        # Setleri iki gruba ayır: unicode ile başlayanlar ve diğerleri
        all_files = sorted(f for f in os.listdir(SETS_DIR) if f.endswith(".txt"))
        unicode_files = [f for f in all_files if f.startswith("unicode_")]
        other_files = [f for f in all_files if not f.startswith("unicode_")]
        
        # Önce unicode setlerini, sonra diğerlerini ekle
        for fname in unicode_files + other_files:
            set_name = fname.replace(".txt", "")
            item = QListWidgetItem(set_name)
            item.setFlags(
                Qt.ItemIsEnabled | Qt.ItemIsSelectable |
                Qt.ItemIsUserCheckable | Qt.ItemIsDragEnabled
            )
            item.setCheckState(Qt.Unchecked)
            
            # Tooltip: set dosyasından ilk 10 karakterin önizlemesi
            tooltip = self._get_set_preview(fname)
            item.setToolTip(tooltip)
            
            self.list_widget.addItem(item)
        self.list_widget.blockSignals(False)
        self.update_preview()
    
    def _get_set_preview(self, fname: str) -> str:
        """Set dosyasından ilk 10 karakteri al ve tooltip oluştur"""
        try:
            path = os.path.join(SETS_DIR, fname)
            with open(path, "r", encoding="utf-8") as f:
                chars = []
                for line in f:
                    ch = line.strip()
                    if ch:
                        chars.append(ch)
                    if len(chars) >= 10:
                        break
            
            preview_text = " ".join(chars[:10])
            char_count = sum(1 for _ in open(path, "r", encoding="utf-8"))
            return f"Preview: {preview_text}\nTotal: {char_count} characters"
        except Exception:
            return "Preview unavailable"

    def filter_sets(self, text):
        """Setleri arama metni ile filtrele"""
        text = text.lower()
        for item in self._all_items():
            item.setHidden(text not in item.text().lower())

    # ── Select All / Clear All ─────────────────────────────────────────────────

    def select_all(self):
        self.list_widget.blockSignals(True)
        for item in self._all_items():
            if not item.isHidden():
                item.setCheckState(Qt.Checked)
        self.list_widget.blockSignals(False)
        self.update_preview()

    def clear_all(self):
        self.list_widget.blockSignals(True)
        for item in self._all_items():
            item.setCheckState(Qt.Unchecked)
        self.list_widget.blockSignals(False)
        self.update_preview()

    # ── Set Yönetimi ───────────────────────────────────────────────────────────

    def add_set(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, self._t("dlg_add_title"), "", self._t("dlg_file_filter")
        )
        if not paths:
            return
        added = 0
        for path in paths:
            dest = os.path.join(SETS_DIR, os.path.basename(path))
            if os.path.abspath(path) == os.path.abspath(dest):
                continue
            if os.path.exists(dest):
                reply = QMessageBox.question(
                    self, self._t("dlg_file_exists"),
                    self._t("dlg_overwrite_q", name=os.path.basename(path)),
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply != QMessageBox.Yes:
                    continue
            try:
                with open(path, "rb") as src, open(dest, "wb") as dst:
                    dst.write(src.read())
                added += 1
            except Exception as e:
                self.log_message(self._t("err_copy", name=os.path.basename(path), e=e), kind="error")
                return
        self.load_sets()
        if added:
            self.log_message(self._t("ok_added", n=added), kind="ok")

    def delete_set(self):
        checked = [item for item in self._all_items() if item.checkState() == Qt.Checked]
        if not checked:
            self.log_message(self._t("err_no_delete"), kind="error")
            return
        names = ", ".join(item.text() for item in checked)
        reply = QMessageBox.question(
            self, self._t("dlg_delete_title"),
            self._t("dlg_delete_q", names=names),
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return
        for item in checked:
            try:
                os.remove(os.path.join(SETS_DIR, item.text() + ".txt"))
            except Exception as e:
                self.log_message(self._t("err_delete", name=item.text(), e=e), kind="error")
                return
        self.load_sets()
        self.log_message(self._t("ok_deleted", n=len(checked)), kind="ok")

    # ── Önizleme & Karakter Sayısı ─────────────────────────────────────────────

    def update_preview(self):
        chars = self._collect_chars(respect_range=False) or []
        self.char_count_label.setText(self._t("n_chars", n=len(chars)))
        text = " ".join(chars[:300])
        if len(chars) > 300:
            text += f"  ... (+{len(chars) - 300} more)"
        self.preview.setPlainText(text)

    # ── Dizin Seçimi ───────────────────────────────────────────────────────────

    def select_directory(self):
        directory = QFileDialog.getExistingDirectory(self, self._t("dlg_dir_title"))
        if directory:
            directory = os.path.abspath(directory)
            self.dir_input.setText(directory)
            self.settings.setValue("last_directory", directory)

    # ── Karakter Toplama & Format ──────────────────────────────────────────────

    def _parse_range(self):
        def parse_val(txt, default):
            txt = txt.strip().upper().replace("U+", "").replace("0X", "")
            return int(txt, 16) if txt else default
        try:
            return parse_val(self.range_start.text(), 0), parse_val(self.range_end.text(), 0x10FFFF)
        except ValueError:
            return None, None

    def _collect_chars(self, respect_range=True):
        chars = []
        for item in self._all_items():
            if item.checkState() != Qt.Checked:
                continue
            try:
                with open(os.path.join(SETS_DIR, item.text() + ".txt"), "r", encoding="utf-8") as f:
                    for line in f:
                        ch = line.strip()
                        if ch:
                            chars.append(ch)
            except Exception:
                pass
        
        if respect_range:
            start, end = self._parse_range()
            if start is None:
                return None
            chars = [ch for ch in chars if start <= ord(ch[0]) <= end]
        
        # Duplicate handling seçeneğini uygula
        dup_mode = self.dup_combo.currentData()
        
        if dup_mode == "only_common":
            # Sadece ortak karakterleri tutmak (intersection)
            # Birden fazla set seçilmişse ortak olanları al
            checked_items = [item for item in self._all_items() if item.checkState() == Qt.Checked]
            if len(checked_items) > 1:
                # Her setty oku ve ortak karakterleri bul
                all_sets_chars = []
                for item in checked_items:
                    set_chars = []
                    try:
                        with open(os.path.join(SETS_DIR, item.text() + ".txt"), "r", encoding="utf-8") as f:
                            for line in f:
                                ch = line.strip()
                                if ch:
                                    set_chars.append(ch)
                    except Exception:
                        pass
                    if respect_range:
                        start, end = self._parse_range()
                        if start is not None:
                            set_chars = [ch for ch in set_chars if start <= ord(ch[0]) <= end]
                    all_sets_chars.append(set(set_chars))
                
                # Tüm setlerin kesişimini al
                if all_sets_chars:
                    common = set.intersection(*all_sets_chars)
                    chars = list(common)
        
        elif dup_mode == "unique":
            # Benzersiz karakterler (deduplication) - sırası orijinal olacak şekilde
            seen = set()
            unique_chars = []
            for ch in chars:
                if ch not in seen:
                    seen.add(ch)
                    unique_chars.append(ch)
            chars = unique_chars
        
        # dup_mode == "all" ise hiçbir filtreleme yapma (varsayılan davranış)
        
        # Sıralama seçeneğini uygula
        sort_mode = self.sort_combo.currentData()
        if sort_mode == "unicode":
            # Unicode code point'lerine göre sırala
            chars = sorted(chars, key=lambda ch: ord(ch[0]))
        # sort_mode == "manual" ise orijinal sıralamayı koru
        
        return chars

    def _format_chars(self, chars):
        idx = self.fmt_combo.currentIndex()
        if idx == 0: return "\n".join(chars)
        if idx == 1: return ", ".join(chars)
        if idx == 2: return " ".join(chars)
        if idx == 3: return json.dumps(chars, ensure_ascii=False, indent=2)
        return "\n".join(chars)

    # ── Kaydetme ───────────────────────────────────────────────────────────────

    def save_file(self):
        directory = self.dir_input.text().strip()
        filename  = self.file_input.text().strip()

        if not any(item.checkState() == Qt.Checked for item in self._all_items()):
            self.log_message(self._t("err_select_set"), kind="error"); return
        if not os.path.isdir(directory):
            self.log_message(self._t("err_invalid_dir"), kind="error"); return
        if not filename:
            self.log_message(self._t("err_no_filename"), kind="error"); return

        start, end = self._parse_range()
        if start is None:
            self.log_message(self._t("err_invalid_range"), kind="error"); return

        chars = self._collect_chars(respect_range=True)
        if not chars:
            self.log_message(self._t("err_no_chars"), kind="error"); return

        hedef = os.path.join(directory, filename)
        if os.path.exists(hedef):
            reply = QMessageBox.question(
                self, self._t("dlg_file_exists"),
                self._t("dlg_overwrite_q", name=filename),
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
            )
            if reply in (QMessageBox.No, QMessageBox.Cancel):
                self.log_message(self._t("err_cancelled"), kind="error"); return

        try:
            with open(hedef, "w", encoding="utf-8") as f:
                f.write(self._format_chars(chars))
            self.settings.setValue("last_directory", directory)
            self.log_message(self._t("ok_saved", n=len(chars), path=hedef), kind="ok")
        except Exception as e:
            self.log_message(self._t("err_save_file", e=e), kind="error")

    # ── Drag & Drop (dosya sürükleme) ─────────────────────────────────────────

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            if any(u.toLocalFile().endswith(".txt") for u in event.mimeData().urls()):
                event.acceptProposedAction()

    def dropEvent(self, event):
        paths = [u.toLocalFile() for u in event.mimeData().urls()
                 if u.toLocalFile().endswith(".txt")]
        if not paths:
            return
        added = 0
        for path in paths:
            dest = os.path.join(SETS_DIR, os.path.basename(path))
            if os.path.abspath(path) == os.path.abspath(dest):
                continue
            if os.path.exists(dest):
                reply = QMessageBox.question(
                    self, self._t("dlg_file_exists"),
                    self._t("dlg_overwrite_q", name=os.path.basename(path)),
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply != QMessageBox.Yes:
                    continue
            try:
                with open(path, "rb") as src, open(dest, "wb") as dst:
                    dst.write(src.read())
                added += 1
            except Exception as e:
                self.log_message(self._t("err_drop", e=e), kind="error"); return
        if added:
            self.load_sets()
            self.log_message(self._t("ok_drop", n=added), kind="ok")

    # ── Konsol ─────────────────────────────────────────────────────────────────

    _CONSOLE_STYLES = {
        "idle":  ("#1a1a1a", "#444"),
        "error": ("#2d0a0a", "#7a1a1a"),
        "ok":    ("#0a2d15", "#1a6b35"),
    }

    def _apply_console_style(self, kind: str):
        # Native: Stil temizle, yazı rengine karışma (OS kontrolü)
        self.console.setStyleSheet("")

    def log_message(self, msg: str, kind: str = "idle"):
        self._apply_console_style(kind)
        self.console.clear()
        
        kw_color = {"error": "#cc0000", "ok": "#008800"}.get(kind, "#0000bb")
        parts = msg.split(" ", 1)
        first = parts[0].replace("&", "&amp;").replace("<", "&lt;")
        rest  = (" " + parts[1].replace("&", "&amp;").replace("<", "&lt;").replace("\n", "<br>")
                 ) if len(parts) > 1 else ""

        self.console.setHtml(
            f'<span style="color:{kw_color}; font-weight:bold;">{first}</span>'
            f'<span>{rest}</span>'
        )
        self.console.verticalScrollBar().setValue(
            self.console.verticalScrollBar().maximum()
        )

    def show_fullscreen_preview(self):
        """Tam ekran önizleme modalı aç"""
        chars = self._collect_chars(respect_range=False) or []
        if not chars:
            self.log_message("Error No characters to preview", "error")
            return
        
        # Modal pencereyi oluştur
        modal = FullscreenPreviewDialog(self, chars, self._t)
        modal.exec_()


class FullscreenPreviewDialog(QDialog):
    """Tam ekran karakterler önizleme penceresi - pagination ve arama destekli"""
    
    CHARS_PER_PAGE = 10000  # 10K karakterden sonra sayfalanır
    
    def __init__(self, parent, chars, translate_func):
        super().__init__(parent)
        self.chars = chars
        self._t = translate_func
        self.current_page = 0
        self.search_text = ""
        self.filtered_chars = chars
        
        self.setWindowTitle(self._t("preview_fullscreen"))
        self.setGeometry(50, 50, 1400, 800)  # Tam ekrana yakın boyut
        self.setModal(True)
        
        # Ana layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # Arama satırı
        search_layout = QHBoxLayout()
        search_label = QLabel(self._t("preview_search") + ":")
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self._on_search_changed)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        
        # Karakterler gösterme alanı
        self.display_text = QTextEdit()
        self.display_text.setReadOnly(True)
        self.display_text.setFont(QFont("Segoe UI", 12))
        layout.addWidget(self.display_text)
        
        # Sayfa bilgisi ve kontrolleri
        page_layout = QHBoxLayout()
        page_layout.addStretch()
        
        self.btn_prev = QPushButton(self._t("preview_prev"))
        self.btn_prev.clicked.connect(self._prev_page)
        page_layout.addWidget(self.btn_prev)
        
        self.page_label = QLabel()
        self.page_label.setMinimumWidth(150)
        self.page_label.setAlignment(Qt.AlignCenter)
        page_layout.addWidget(self.page_label)
        
        self.btn_next = QPushButton(self._t("preview_next"))
        self.btn_next.clicked.connect(self._next_page)
        page_layout.addWidget(self.btn_next)
        
        page_layout.addStretch()
        layout.addLayout(page_layout)
        
        # Kapat butonu
        btn_close = QPushButton(self._t("preview_close"))
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)
        
        # İlk sayfayı göster
        self._update_display()
    
    
    def _on_search_changed(self, text):
        """Arama metni değiştiğinde filtrele"""
        self.search_text = text.lower()
        self.current_page = 0
        
        if self.search_text:
            # Arama yapılan karakterleri filtrele
            self.filtered_chars = [ch for ch in self.chars if self.search_text in ch.lower()]
        else:
            self.filtered_chars = self.chars
        
        self._update_display()
    
    def _prev_page(self):
        """Önceki sayfaya git"""
        if self.current_page > 0:
            self.current_page -= 1
            self._update_display()
    
    def _next_page(self):
        """Sonraki sayfaya git"""
        max_page = (len(self.filtered_chars) - 1) // self.CHARS_PER_PAGE
        if self.current_page < max_page:
            self.current_page += 1
            self._update_display()
    
    def _update_display(self):
        """Geçerli sayfayı göster"""
        if not self.filtered_chars:
            self.display_text.setText("No characters match your search.")
            self.page_label.setText("")
            self.btn_prev.setEnabled(False)
            self.btn_next.setEnabled(False)
            return
        
        # Sayfanın karakterlerini al
        start = self.current_page * self.CHARS_PER_PAGE
        end = start + self.CHARS_PER_PAGE
        page_chars = self.filtered_chars[start:end]
        
        # Metni oluştur - sayfanın tamamını göster
        display_text = " ".join(page_chars)
        self.display_text.setPlainText(display_text)
        
        # Sayfa bilgisini güncelle
        total_pages = (len(self.filtered_chars) - 1) // self.CHARS_PER_PAGE + 1
        self.page_label.setText(
            self._t("preview_page", current=self.current_page + 1, total=total_pages)
        )
        
        # Butonları aktifleştir/deaktifleştir
        self.btn_prev.setEnabled(self.current_page > 0)
        self.btn_next.setEnabled(self.current_page < total_pages - 1)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = CharLister()
    pencere.show()
    sys.exit(app.exec_())
