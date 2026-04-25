import sys, os, ctypes, json
try:
    import winreg
except ImportError:
    winreg = None

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QFileDialog, QDialog, QListWidgetItem, QMainWindow,
    QActionGroup, QAction
)
from PyQt5.QtGui import QColor, QFont, QIcon
from PyQt5.QtCore import Qt, QSettings, QTimer

from qfluentwidgets import (
    LineEdit, PushButton, PrimaryPushButton, ComboBox,
    ListWidget, TextEdit, MessageBox, BodyLabel, CaptionLabel,
    setTheme, setThemeColor, Theme, FluentIcon,
    ScrollArea, isDarkTheme, RoundMenu, Action
)

SETS_DIR = "sets"

# ── Registry helpers ──────────────────────────────────────────────────────────

def _reg_dword(hive, path, name, default=None):
    if winreg is None:
        return default
    try:
        key = winreg.OpenKey(hive, path)
        val, _ = winreg.QueryValueEx(key, name)
        winreg.CloseKey(key)
        return val
    except Exception:
        return default

def _get_system_theme() -> str:
    val = _reg_dword(
        winreg.HKEY_CURRENT_USER if winreg else None,
        r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        "AppsUseLightTheme", default=1
    )
    return "dark" if val == 0 else "light"

def _get_accent_color() -> str:
    """Windows 11 accent rengini registry'den al (ABGR → #RRGGBB)."""
    val = _reg_dword(
        winreg.HKEY_CURRENT_USER if winreg else None,
        r"Software\Microsoft\Windows\DWM",
        "AccentColor", default=None
    )
    if val is None:
        return "#0078d4"
    # ABGR formatı → RGB
    val = val & 0xFFFFFFFF
    b = (val >> 16) & 0xFF
    g = (val >> 8) & 0xFF
    r = val & 0xFF
    return f"#{r:02X}{g:02X}{b:02X}"

# ── Çeviriler ─────────────────────────────────────────────────────────────────

TRANSLATIONS = {
    "en": {
        "window_title": "YNCharList",
        "search_ph": "Search sets...",
        "select_all": "Select All",
        "clear_all": "Clear All",
        "add_set": "+ Add Set",
        "delete_set": "- Delete Set",
        "output_dir": "Output directory:",
        "file_name": "File name:",
        "format": "Format:",
        "unicode_range": "Unicode range:",
        "preview": "Preview:",
        "browse": "Browse",
        "save": "Save",
        "n_chars": "{n} characters",
        "fmt0": "One per line",
        "fmt1": "Comma separated",
        "fmt2": "Space separated",
        "fmt3": "JSON array",
        "dup_mode": "Duplicate handling:",
        "dup_only_common": "Only common characters",
        "dup_unique": "Unique (deduplicate)",
        "dup_all": "All characters (no filtering)",
        "sort_mode": "Sort by:",
        "sort_manual": "Manual (original order)",
        "sort_unicode": "Unicode (by code point)",
        "preview_fullscreen": "Fullscreen Preview",
        "preview_search": "Search in preview",
        "preview_page": "Page {current} of {total}",
        "preview_close": "Close",
        "preview_next": "Next",
        "preview_prev": "Previous",
        "menu_theme": "Theme",
        "theme_dark": "Dark",
        "theme_light": "Light",
        "theme_auto": "Auto (System)",
        "menu_language": "Language",
        "err_select_set": "Error: Please select at least one set.",
        "err_invalid_dir": "Error: Please select a valid output directory.",
        "err_no_filename": "Error: Please enter a file name.",
        "err_invalid_range": "Error: Invalid Unicode range. Use format U+XXXX.",
        "err_no_chars": "Error: No characters match the selected range/sets.",
        "err_cancelled": "Error: Save cancelled by user.",
        "err_no_delete": "Error: No sets selected to delete.",
        "err_copy": "Error copying {name}: {e}",
        "err_delete": "Error deleting {name}: {e}",
        "err_save_file": "Error saving file: {e}",
        "err_drop": "Error: {e}",
        "ok_added": "OK: Added {n} set(s) successfully.",
        "ok_deleted": "OK: Deleted {n} set(s).",
        "ok_saved": "OK: Saved {n} characters to:\n{path}",
        "ok_drop": "OK: Added {n} set(s) via drag & drop.",
        "dlg_file_exists": "File exists",
        "dlg_overwrite_q": "'{name}' already exists. Overwrite?",
        "dlg_delete_title": "Delete Sets",
        "dlg_delete_q": "Delete the following sets?\n{names}",
        "dlg_file_filter": "Text Files (*.txt)",
        "dlg_add_title": "Add Set(s)",
        "dlg_dir_title": "Select Output Directory",
    },
    "tr": {
        "window_title": "YNCharList",
        "search_ph": "Set ara...",
        "select_all": "Tümünü Seç",
        "clear_all": "Seçimi Kaldır",
        "add_set": "+ Set Ekle",
        "delete_set": "- Set Sil",
        "output_dir": "Çıktı dizini:",
        "file_name": "Dosya adı:",
        "format": "Format:",
        "unicode_range": "Unicode aralığı:",
        "preview": "Önizleme:",
        "browse": "Gözat",
        "save": "Kaydet",
        "n_chars": "{n} karakter",
        "fmt0": "Her satıra bir",
        "fmt1": "Virgülle ayrılmış",
        "fmt2": "Boşlukla ayrılmış",
        "fmt3": "JSON dizisi",
        "dup_mode": "Çoklama işleme:",
        "dup_only_common": "Sadece ortak karakterler",
        "dup_unique": "Benzersiz (çokalanları sil)",
        "dup_all": "Tüm karakterler (filtreleme yok)",
        "sort_mode": "Sırala:",
        "sort_manual": "Manuel (orijinal sıra)",
        "sort_unicode": "Unicode (kod noktasına göre)",
        "preview_fullscreen": "Tam Ekran Önizleme",
        "preview_search": "Önizlemede ara",
        "preview_page": "{current}. sayfa / {total}",
        "preview_close": "Kapat",
        "preview_next": "Sonraki",
        "preview_prev": "Önceki",
        "menu_theme": "Tema",
        "theme_dark": "Koyu",
        "theme_light": "Açık",
        "theme_auto": "Otomatik (Sistem)",
        "menu_language": "Dil",
        "err_select_set": "Hata: Lütfen en az bir set seçin.",
        "err_invalid_dir": "Hata: Lütfen geçerli bir çıktı dizini seçin.",
        "err_no_filename": "Hata: Lütfen bir dosya adı girin.",
        "err_invalid_range": "Hata: Geçersiz Unicode aralığı. U+XXXX formatını kullanın.",
        "err_no_chars": "Hata: Seçilen aralık/setlerde eşleşen karakter yok.",
        "err_cancelled": "Hata: Kaydetme kullanıcı tarafından iptal edildi.",
        "err_no_delete": "Hata: Silinecek set seçilmedi.",
        "err_copy": "Hata kopyalanırken {name}: {e}",
        "err_delete": "Hata silinirken {name}: {e}",
        "err_save_file": "Dosya kaydedilirken hata: {e}",
        "err_drop": "Hata: {e}",
        "ok_added": "OK: {n} set başarıyla eklendi.",
        "ok_deleted": "OK: {n} set silindi.",
        "ok_saved": "OK: {n} karakter kaydedildi:\n{path}",
        "ok_drop": "OK: Sürükle-bırak ile {n} set eklendi.",
        "dlg_file_exists": "Dosya mevcut",
        "dlg_overwrite_q": "'{name}' zaten mevcut. Üzerine yazılsın mı?",
        "dlg_delete_title": "Setleri Sil",
        "dlg_delete_q": "Aşağıdaki setler silinsin mi?\n{names}",
        "dlg_file_filter": "Metin Dosyaları (*.txt)",
        "dlg_add_title": "Set Ekle",
        "dlg_dir_title": "Çıktı Dizini Seç",
    },
    "fr": {
        "window_title": "YNCharList",
        "search_ph": "Rechercher des ensembles...",
        "select_all": "Tout sélectionner",
        "clear_all": "Tout effacer",
        "add_set": "+ Ajouter",
        "delete_set": "- Supprimer",
        "output_dir": "Répertoire de sortie:",
        "file_name": "Nom du fichier:",
        "format": "Format:",
        "unicode_range": "Plage Unicode:",
        "preview": "Aperçu:",
        "browse": "Parcourir",
        "save": "Sauvegarder",
        "n_chars": "{n} caractères",
        "fmt0": "Un par ligne",
        "fmt1": "Séparés par des virgules",
        "fmt2": "Séparés par des espaces",
        "fmt3": "Tableau JSON",
        "dup_mode": "Gestion des doublons:",
        "dup_only_common": "Uniquement les caractères communs",
        "dup_unique": "Unique (supprimer les doublons)",
        "dup_all": "Tous les caractères (pas de filtre)",
        "sort_mode": "Trier par:",
        "sort_manual": "Manuel (ordre d'origine)",
        "sort_unicode": "Unicode (par point de code)",
        "preview_fullscreen": "Aperçu plein écran",
        "preview_search": "Rechercher dans l'aperçu",
        "preview_page": "Page {current} sur {total}",
        "preview_close": "Fermer",
        "preview_next": "Suivant",
        "preview_prev": "Précédent",
        "menu_theme": "Thème",
        "theme_dark": "Sombre",
        "theme_light": "Clair",
        "theme_auto": "Auto (Système)",
        "menu_language": "Langue",
        "err_select_set": "Erreur: Veuillez sélectionner au moins un ensemble.",
        "err_invalid_dir": "Erreur: Veuillez sélectionner un répertoire de sortie valide.",
        "err_no_filename": "Erreur: Veuillez entrer un nom de fichier.",
        "err_invalid_range": "Erreur: Plage Unicode invalide. Utilisez le format U+XXXX.",
        "err_no_chars": "Erreur: Aucun caractère ne correspond à la plage/ensembles sélectionnés.",
        "err_cancelled": "Erreur: Sauvegarde annulée par l'utilisateur.",
        "err_no_delete": "Erreur: Aucun ensemble sélectionné pour la suppression.",
        "err_copy": "Erreur lors de la copie de {name}: {e}",
        "err_delete": "Erreur lors de la suppression de {name}: {e}",
        "err_save_file": "Erreur lors de la sauvegarde du fichier: {e}",
        "err_drop": "Erreur: {e}",
        "ok_added": "OK: {n} ensemble(s) ajouté(s) avec succès.",
        "ok_deleted": "OK: {n} ensemble(s) supprimé(s).",
        "ok_saved": "OK: {n} caractères sauvegardés dans:\n{path}",
        "ok_drop": "OK: {n} ensemble(s) ajouté(s) via glisser-déposer.",
        "dlg_file_exists": "Le fichier existe déjà",
        "dlg_overwrite_q": "'{name}' existe déjà. Remplacer?",
        "dlg_delete_title": "Supprimer les ensembles",
        "dlg_delete_q": "Supprimer les ensembles suivants?\n{names}",
        "dlg_file_filter": "Fichiers texte (*.txt)",
        "dlg_add_title": "Ajouter des ensembles",
        "dlg_dir_title": "Sélectionner le répertoire de sortie",
    },
    "es": {
        "window_title": "YNCharList",
        "search_ph": "Buscar conjuntos...",
        "select_all": "Seleccionar todo",
        "clear_all": "Limpiar todo",
        "add_set": "+ Añadir conjunto",
        "delete_set": "- Borrar conjunto",
        "output_dir": "Directorio de salida:",
        "file_name": "Nombre del archivo:",
        "format": "Formato:",
        "unicode_range": "Rango Unicode:",
        "preview": "Vista previa:",
        "browse": "Explorar",
        "save": "Guardar",
        "n_chars": "{n} caracteres",
        "fmt0": "Uno por línea",
        "fmt1": "Separado por comas",
        "fmt2": "Separado por espacios",
        "fmt3": "Matriz JSON",
        "dup_mode": "Manejo de duplicados:",
        "dup_only_common": "Solo caracteres comunes",
        "dup_unique": "Único (eliminar duplicados)",
        "dup_all": "Todos los caracteres (sin filtrar)",
        "sort_mode": "Ordenar por:",
        "sort_manual": "Manual (orden original)",
        "sort_unicode": "Unicode (por punto de código)",
        "preview_fullscreen": "Vista previa a pantalla completa",
        "preview_search": "Buscar en vista previa",
        "preview_page": "Página {current} de {total}",
        "preview_close": "Cerrar",
        "preview_next": "Siguiente",
        "preview_prev": "Anterior",
        "menu_theme": "Tema",
        "theme_dark": "Oscuro",
        "theme_light": "Claro",
        "theme_auto": "Auto (Sistema)",
        "menu_language": "Idioma",
        "err_select_set": "Error: Seleccione al menos un conjunto.",
        "err_invalid_dir": "Error: Seleccione un directorio de salida válido.",
        "err_no_filename": "Error: Ingrese un nombre de archivo.",
        "err_invalid_range": "Error: Rango Unicode inválido. Use el formato U+XXXX.",
        "err_no_chars": "Error: Ningún carácter coincide con el rango/conjuntos seleccionados.",
        "err_cancelled": "Error: Guardado cancelado por el usuario.",
        "err_no_delete": "Error: No hay conjuntos seleccionados para borrar.",
        "err_copy": "Error al copiar {name}: {e}",
        "err_delete": "Error al borrar {name}: {e}",
        "err_save_file": "Error al guardar el archivo: {e}",
        "err_drop": "Error: {e}",
        "ok_added": "OK: {n} conjunto(s) añadido(s) con éxito.",
        "ok_deleted": "OK: {n} conjunto(s) borrado(s).",
        "ok_saved": "OK: {n} caracteres guardados en:\n{path}",
        "ok_drop": "OK: {n} conjunto(s) añadido(s) mediante arrastrar y soltar.",
        "dlg_file_exists": "El archivo ya existe",
        "dlg_overwrite_q": "'{name}' ya existe. ¿Sobrescribir?",
        "dlg_delete_title": "Borrar conjuntos",
        "dlg_delete_q": "¿Borrar los siguientes conjuntos?\n{names}",
        "dlg_file_filter": "Archivos de texto (*.txt)",
        "dlg_add_title": "Añadir conjunto(s)",
        "dlg_dir_title": "Seleccionar directorio de salida",
    },
    "it": {
        "window_title": "YNCharList",
        "search_ph": "Cerca set...",
        "select_all": "Seleziona tutto",
        "clear_all": "Cancella tutto",
        "add_set": "+ Aggiungi set",
        "delete_set": "- Elimina set",
        "output_dir": "Directory di output:",
        "file_name": "Nome file:",
        "format": "Formato:",
        "unicode_range": "Intervallo Unicode:",
        "preview": "Anteprima:",
        "browse": "Sfoglia",
        "save": "Salva",
        "n_chars": "{n} caratteri",
        "fmt0": "Uno per riga",
        "fmt1": "Separati da virgola",
        "fmt2": "Separati da spazio",
        "fmt3": "Array JSON",
        "dup_mode": "Gestione duplicati:",
        "dup_only_common": "Solo caratteri comuni",
        "dup_unique": "Unico (rimuovi duplicati)",
        "dup_all": "Tutti i caratteri (nessun filtro)",
        "sort_mode": "Ordina per:",
        "sort_manual": "Manuale (ordine originale)",
        "sort_unicode": "Unicode (per punto di codice)",
        "preview_fullscreen": "Anteprima a schermo intero",
        "preview_search": "Cerca nell'anteprima",
        "preview_page": "Pagina {current} di {total}",
        "preview_close": "Chiudi",
        "preview_next": "Avanti",
        "preview_prev": "Precedente",
        "menu_theme": "Tema",
        "theme_dark": "Scuro",
        "theme_light": "Chiaro",
        "theme_auto": "Auto (Sistema)",
        "menu_language": "Lingua",
        "err_select_set": "Errore: Seleziona almeno un set.",
        "err_invalid_dir": "Errore: Seleziona una directory di output valida.",
        "err_no_filename": "Errore: Inserisci un nome file.",
        "err_invalid_range": "Errore: Intervallo Unicode non valido. Usa il formato U+XXXX.",
        "err_no_chars": "Errore: Nessun carattere corrisponde all'intervallo/set selezionati.",
        "err_cancelled": "Errore: Salvataggio annullato dall'utente.",
        "err_no_delete": "Errore: Nessun set selezionato per l'eliminazione.",
        "err_copy": "Errore durante la copia di {name}: {e}",
        "err_delete": "Errore durante l'eliminazione di {name}: {e}",
        "err_save_file": "Errore durante il salvataggio del file: {e}",
        "err_drop": "Errore: {e}",
        "ok_added": "OK: {n} set aggiunto/i con successo.",
        "ok_deleted": "OK: {n} set eliminato/i.",
        "ok_saved": "OK: {n} caratteri salvati in:\n{path}",
        "ok_drop": "OK: {n} set aggiunto/i tramite drag & drop.",
        "dlg_file_exists": "Il file esiste già",
        "dlg_overwrite_q": "'{name}' esiste già. Sovrascrivere?",
        "dlg_delete_title": "Elimina set",
        "dlg_delete_q": "Eliminare i seguenti set?\n{names}",
        "dlg_file_filter": "File di testo (*.txt)",
        "dlg_add_title": "Aggiungi set",
        "dlg_dir_title": "Seleziona directory di output",
    },
    "ru": {
        "window_title": "YNCharList",
        "search_ph": "Поиск наборов...",
        "select_all": "Выбрать все",
        "clear_all": "Очистить все",
        "add_set": "+ Добавить набор",
        "delete_set": "- Удалить набор",
        "output_dir": "Выходной каталог:",
        "file_name": "Имя файла:",
        "format": "Формат:",
        "unicode_range": "Диапазон Юникода:",
        "preview": "Предпросмотр:",
        "browse": "Обзор",
        "save": "Сохранить",
        "n_chars": "{n} символов",
        "fmt0": "По одному в строке",
        "fmt1": "Через запятую",
        "fmt2": "Через пробел",
        "fmt3": "Массив JSON",
        "dup_mode": "Обработка дубликатов:",
        "dup_only_common": "Только общие символы",
        "dup_unique": "Уникальные (без повторов)",
        "dup_all": "Все символы (без фильтрации)",
        "sort_mode": "Сортировать по:",
        "sort_manual": "Вручную (исходный порядок)",
        "sort_unicode": "Юникод (по коду)",
        "preview_fullscreen": "Полноэкранный предпросмотр",
        "preview_search": "Поиск в предпросмотре",
        "preview_page": "Страница {current} из {total}",
        "preview_close": "Закрыть",
        "preview_next": "Следующая",
        "preview_prev": "Предыдущая",
        "menu_theme": "Тема",
        "theme_dark": "Тёмная",
        "theme_light": "Светлая",
        "theme_auto": "Авто (Система)",
        "menu_language": "Язык",
        "err_select_set": "Ошибка: Выберите хотя бы один набор.",
        "err_invalid_dir": "Ошибка: Выберите корректный выходной каталог.",
        "err_no_filename": "Ошибка: Введите имя файла.",
        "err_invalid_range": "Ошибка: Недопустимый диапазон Юникода. Используйте формат U+XXXX.",
        "err_no_chars": "Ошибка: Нет символов, соответствующих выбранному диапазону/наборам.",
        "err_cancelled": "Ошибка: Сохранение отменено пользователем.",
        "err_no_delete": "Ошибка: Не выбраны наборы для удаления.",
        "err_copy": "Ошибка копирования {name}: {e}",
        "err_delete": "Ошибка удаления {name}: {e}",
        "err_save_file": "Ошибка сохранения файла: {e}",
        "err_drop": "Ошибка: {e}",
        "ok_added": "OK: {n} набор(ов) успешно добавлено.",
        "ok_deleted": "OK: {n} набор(ов) удалено.",
        "ok_saved": "OK: {n} символов сохранено в:\n{path}",
        "ok_drop": "OK: {n} набор(ов) добавлено через drag & drop.",
        "dlg_file_exists": "Файл существует",
        "dlg_overwrite_q": "'{name}' уже существует. Перезаписать?",
        "dlg_delete_title": "Удалить наборы",
        "dlg_delete_q": "Удалить следующие наборы?\n{names}",
        "dlg_file_filter": "Текстовые файлы (*.txt)",
        "dlg_add_title": "Добавить наборы",
        "dlg_dir_title": "Выбрать выходной каталог",
    },
}

# ── Fullscreen Preview Dialog ────────────────────────────────────────────────

class FullscreenPreviewDialog(QDialog):
    CHARS_PER_PAGE = 10000

    def __init__(self, parent, chars, translate_func):
        super().__init__(parent)
        self.chars = chars
        self._t = translate_func
        self.current_page = 0
        self.search_text = ""
        self.filtered_chars = chars

        self.setWindowTitle(self._t("preview_fullscreen"))
        self.resize(1200, 800)
        
        layout = QVBoxLayout(self)
        
        # Search
        search_layout = QHBoxLayout()
        search_label = BodyLabel(self._t("preview_search") + ":")
        self.search_input = LineEdit()
        self.search_input.textChanged.connect(self._on_search_changed)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        
        # Display
        self.display_text = TextEdit()
        self.display_text.setReadOnly(True)
        self.display_text.setFont(QFont("Segoe UI", 12))
        layout.addWidget(self.display_text)
        
        # Pagination
        page_layout = QHBoxLayout()
        self.btn_prev = PushButton(self._t("preview_prev"))
        self.btn_prev.clicked.connect(self._prev_page)
        page_layout.addStretch()
        page_layout.addWidget(self.btn_prev)
        
        self.page_label = BodyLabel()
        self.page_label.setAlignment(Qt.AlignCenter)
        page_layout.addWidget(self.page_label)
        
        self.btn_next = PushButton(self._t("preview_next"))
        self.btn_next.clicked.connect(self._next_page)
        page_layout.addWidget(self.btn_next)
        page_layout.addStretch()
        layout.addLayout(page_layout)
        
        # Close
        self.btn_close = PushButton(self._t("preview_close"))
        self.btn_close.clicked.connect(self.accept)
        layout.addWidget(self.btn_close)
        
        self._update_display()
        
        is_dark = isDarkTheme()
        bg_color = "#202020" if is_dark else "#f3f3f3"
        self.setStyleSheet(f"FullscreenPreviewDialog {{ background-color: {bg_color}; }}")
        
        # Title bar fix for dialog
        try:
            hwnd = int(self.winId())
            value = ctypes.c_int(1 if is_dark else 0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(value), ctypes.sizeof(value))
        except:
            pass

    def _on_search_changed(self, text):
        self.search_text = text.lower()
        self.current_page = 0
        if self.search_text:
            self.filtered_chars = [ch for ch in self.chars if self.search_text in ch.lower()]
        else:
            self.filtered_chars = self.chars
        self._update_display()

    def _prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self._update_display()

    def _next_page(self):
        max_page = (len(self.filtered_chars) - 1) // self.CHARS_PER_PAGE
        if self.current_page < max_page:
            self.current_page += 1
            self._update_display()

    def _update_display(self):
        if not self.filtered_chars:
            self.display_text.setPlainText("No characters match your search.")
            self.page_label.setText("")
            self.btn_prev.setEnabled(False)
            self.btn_next.setEnabled(False)
            return
        
        start = self.current_page * self.CHARS_PER_PAGE
        end = start + self.CHARS_PER_PAGE
        page_chars = self.filtered_chars[start:end]
        self.display_text.setPlainText(" ".join(page_chars))
        
        total_pages = (len(self.filtered_chars) - 1) // self.CHARS_PER_PAGE + 1
        self.page_label.setText(self._t("preview_page", current=self.current_page + 1, total=total_pages))
        self.btn_prev.setEnabled(self.current_page > 0)
        self.btn_next.setEnabled(self.current_page < total_pages - 1)

# ── Ana Pencere ───────────────────────────────────────────────────────────────

class CharLister(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(200, 200, 1000, 650)
        self.setAcceptDrops(True)

        self.settings = QSettings("YNCharList", "CharLister")
        self._current_lang = str(self.settings.value("language", "en"))
        self._current_theme = str(self.settings.value("theme", "auto"))

        icon_path = "yncharlist.ico"
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Windows 11 accent color
        accent = _get_accent_color()
        setThemeColor(accent)
        
        self.menuBar().setNativeMenuBar(False)
        self._apply_theme(self._current_theme)

        central = QWidget()
        self.setCentralWidget(central)
        
        self._build_menubar()
        self._build_ui(central)
        
        self._retranslate_ui()
        self.load_sets()

    def _t(self, key, **kw):
        text = TRANSLATIONS.get(self._current_lang, TRANSLATIONS["en"]).get(key, key)
        return text.format(**kw) if kw else text

    def _apply_theme(self, theme_str):
        self._current_theme = theme_str
        if theme_str == "dark":
            setTheme(Theme.DARK)
        elif theme_str == "light":
            setTheme(Theme.LIGHT)
        else: # auto
            sys_t = _get_system_theme()
            setTheme(Theme.DARK if sys_t == "dark" else Theme.LIGHT)
        
        is_dark = isDarkTheme()
        bg_color = "#202020" if is_dark else "#f3f3f3"
        
        # Modern QMenuBar styling
        if is_dark:
            mb_style = """
                QMenuBar {
                    background-color: transparent;
                    color: white;
                    padding: 0px;
                }
                QMenuBar::item {
                    background: transparent;
                    padding: 6px 12px;
                    border-radius: 4px;
                }
                QMenuBar::item:selected {
                    background: rgba(255, 255, 255, 0.1);
                }
                QMenuBar::item:pressed {
                    background: rgba(255, 255, 255, 0.15);
                }
            """
        else:
            mb_style = """
                QMenuBar {
                    background-color: transparent;
                    color: black;
                    padding: 0px;
                }
                QMenuBar::item {
                    background: transparent;
                    padding: 6px 12px;
                    border-radius: 4px;
                }
                QMenuBar::item:selected {
                    background: rgba(0, 0, 0, 0.05);
                }
                QMenuBar::item:pressed {
                    background: rgba(0, 0, 0, 0.1);
                }
            """
        
        self.setStyleSheet(f"CharLister {{ background-color: {bg_color}; }}")
        self.menuBar().setStyleSheet(mb_style)
        
        self._set_title_bar_dark(is_dark)

    def _set_title_bar_dark(self, dark):
        try:
            hwnd = int(self.winId())
            value = ctypes.c_int(1 if dark else 0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(value), ctypes.sizeof(value))
        except:
            pass

    def _build_menubar(self):
        mb = self.menuBar()
        mb.setMinimumHeight(32)
        # Clean up existing menus
        if hasattr(self, 'theme_menu') and self.theme_menu:
            self.theme_menu.deleteLater()
            self.theme_menu = None
        if hasattr(self, 'lang_menu') and self.lang_menu:
            self.lang_menu.deleteLater()
            self.lang_menu = None
            
        mb.clear()

        # Use the class variables which are updated in _on_theme / _on_language
        curr_theme = self._current_theme
        curr_lang = self._current_lang

        # Theme Menu
        self.theme_menu = RoundMenu(self._t("menu_theme"), self)
        self.theme_menu.setIcon(FluentIcon.PALETTE)
        
        tg = QActionGroup(self)
        tg.setExclusive(True)
        
        theme_icons = {
            "auto": FluentIcon.SYNC,
            "light": FluentIcon.BRIGHTNESS,
            "dark": FluentIcon.QUIET_HOURS
        }
        
        for k, l_k in [("auto", "theme_auto"), ("light", "theme_light"), ("dark", "theme_dark")]:
            is_selected = (str(k) == str(self._current_theme))
            icon = FluentIcon.ACCEPT if is_selected else theme_icons[k]
            
            act = Action(icon, self._t(l_k), self, checkable=True)
            act.setChecked(is_selected)
            act.triggered.connect(lambda checked, val=k: self._on_theme(val))
            tg.addAction(act)
            self.theme_menu.addAction(act)
        
        self.theme_menu.aboutToHide.connect(lambda: QTimer.singleShot(50, lambda: mb.setActiveAction(None)))
        mb.addMenu(self.theme_menu)

        # Language Menu
        self.lang_menu = RoundMenu(self._t("menu_language"), self)
        self.lang_menu.setIcon(FluentIcon.LANGUAGE)
        
        lg = QActionGroup(self)
        lg.setExclusive(True)
        
        for k, l in [("en", "English"), ("tr", "Türkçe"), ("fr", "Français"), ("es", "Español"), ("it", "Italiano"), ("ru", "Русский")]:
            is_selected = (str(k) == str(self._current_lang))
            icon = FluentIcon.ACCEPT if is_selected else FluentIcon.GLOBE
            
            act = Action(icon, l, self, checkable=True)
            act.setChecked(is_selected)
            act.triggered.connect(lambda checked, val=k: self._on_language(val))
            lg.addAction(act)
            self.lang_menu.addAction(act)
            
        self.lang_menu.aboutToHide.connect(lambda: QTimer.singleShot(50, lambda: mb.setActiveAction(None)))
        mb.addMenu(self.lang_menu)

    def _on_theme(self, theme):
        self._current_theme = str(theme)
        self.settings.setValue("theme", self._current_theme)
        self.settings.sync()
        self._apply_theme(self._current_theme)
        self._build_menubar()

    def _on_language(self, lang):
        self._current_lang = lang
        self.settings.setValue("language", lang)
        self._retranslate_ui()

    def _build_ui(self, central):
        main_layout = QHBoxLayout(central)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(15, 15, 15, 15)

        # Left Panel
        left_panel = QVBoxLayout()
        left_panel.setSpacing(10)

        self.search_bar = LineEdit()
        self.search_bar.textChanged.connect(self.filter_sets)
        left_panel.addWidget(self.search_bar)

        self.list_widget = ListWidget()
        self.list_widget.setDragDropMode(ListWidget.InternalMove)
        self.list_widget.setDefaultDropAction(Qt.MoveAction)
        self.list_widget.itemChanged.connect(self.update_preview)
        # rowsMoved is not directly on ListWidget in some versions, but model has it
        self.list_widget.model().rowsMoved.connect(self.update_preview)
        left_panel.addWidget(self.list_widget)

        btn_row1 = QHBoxLayout()
        self.btn_select_all = PushButton()
        self.btn_select_all.clicked.connect(self.select_all)
        self.btn_clear_all = PushButton()
        self.btn_clear_all.clicked.connect(self.clear_all)
        btn_row1.addWidget(self.btn_select_all)
        btn_row1.addWidget(self.btn_clear_all)
        left_panel.addLayout(btn_row1)

        btn_row2 = QHBoxLayout()
        self.btn_add_set = PrimaryPushButton()
        self.btn_add_set.clicked.connect(self.add_set)
        self.btn_delete_set = PushButton()
        self.btn_delete_set.clicked.connect(self.delete_set)
        # Style delete button red manually if possible or just use fluent style
        btn_row2.addWidget(self.btn_add_set)
        btn_row2.addWidget(self.btn_delete_set)
        left_panel.addLayout(btn_row2)

        main_layout.addLayout(left_panel, 1)

        # Right Panel
        right_panel = QVBoxLayout()
        right_panel.setSpacing(12)

        # Output Dir
        dir_row = QHBoxLayout()
        self.lbl_output_dir = BodyLabel()
        self.dir_input = LineEdit()
        last_dir = self.settings.value("last_directory", "")
        if last_dir:
            self.dir_input.setText(last_dir)
        self.btn_browse = PushButton()
        self.btn_browse.clicked.connect(self.select_directory)
        dir_row.addWidget(self.lbl_output_dir)
        dir_row.addWidget(self.dir_input)
        dir_row.addWidget(self.btn_browse)
        right_panel.addLayout(dir_row)

        # File Name
        file_row = QHBoxLayout()
        self.lbl_file_name = BodyLabel()
        self.file_input = LineEdit()
        self.file_input.setText("chars.txt")
        file_row.addWidget(self.lbl_file_name)
        file_row.addWidget(self.file_input)
        right_panel.addLayout(file_row)

        # Format
        fmt_row = QHBoxLayout()
        self.lbl_format = BodyLabel()
        self.fmt_combo = ComboBox()
        fmt_row.addWidget(self.lbl_format)
        fmt_row.addWidget(self.fmt_combo)
        right_panel.addLayout(fmt_row)

        # Duplicate Handling
        dup_row = QHBoxLayout()
        self.lbl_dup_mode = BodyLabel()
        self.dup_combo = ComboBox()
        self.dup_combo.currentIndexChanged.connect(self.update_preview)
        dup_row.addWidget(self.lbl_dup_mode)
        dup_row.addWidget(self.dup_combo)
        right_panel.addLayout(dup_row)

        # Sort Mode
        sort_row = QHBoxLayout()
        self.lbl_sort_mode = BodyLabel()
        self.sort_combo = ComboBox()
        self.sort_combo.currentIndexChanged.connect(self.update_preview)
        sort_row.addWidget(self.lbl_sort_mode)
        sort_row.addWidget(self.sort_combo)
        right_panel.addLayout(sort_row)

        # Unicode Range
        range_row = QHBoxLayout()
        self.lbl_range = BodyLabel()
        self.range_start = LineEdit()
        self.range_start.setPlaceholderText("U+0000")
        self.range_start.setFixedWidth(100)
        self.range_start.textChanged.connect(self.update_preview)
        self.lbl_range_dash = BodyLabel(" – ")
        self.range_end = LineEdit()
        self.range_end.setPlaceholderText("U+10FFFF")
        self.range_end.setFixedWidth(100)
        self.range_end.textChanged.connect(self.update_preview)
        range_row.addWidget(self.lbl_range)
        range_row.addWidget(self.range_start)
        range_row.addWidget(self.lbl_range_dash)
        range_row.addWidget(self.range_end)
        range_row.addStretch()
        right_panel.addLayout(range_row)

        # Quick Range
        quick_row = QHBoxLayout()
        quick_row.addSpacing(120)
        self.lbl_quick = CaptionLabel("Quick:")
        quick_row.addWidget(self.lbl_quick)
        for text, start, end in [("All", 0, 0x10FFFF), ("1-5K", 0, 0x1387), ("1-10K", 0, 0x2710), ("ASCII", 0, 0x007F)]:
            btn = PushButton(text)
            btn.setFixedWidth(60)
            btn.clicked.connect(lambda checked, s=start, e=end: self._set_range(s, e))
            quick_row.addWidget(btn)
        quick_row.addStretch()
        right_panel.addLayout(quick_row)

        # Preview Header
        prev_header = QHBoxLayout()
        self.lbl_preview = BodyLabel()
        prev_header.addWidget(self.lbl_preview)
        prev_header.addStretch()
        
        self.btn_copy_preview = PushButton("Copy")
        self.btn_copy_preview.setFixedWidth(70)
        self.btn_copy_preview.clicked.connect(self.copy_preview)
        prev_header.addWidget(self.btn_copy_preview)

        self.btn_fullscreen = PushButton("⛶")
        self.btn_fullscreen.setFixedWidth(40)
        self.btn_fullscreen.clicked.connect(self.show_fullscreen_preview)
        prev_header.addWidget(self.btn_fullscreen)

        self.char_count_label = CaptionLabel()
        prev_header.addWidget(self.char_count_label)
        right_panel.addLayout(prev_header)

        # Preview Box
        self.preview = TextEdit()
        self.preview.setReadOnly(True)
        self.preview.setFixedHeight(120)
        self.preview.setFont(QFont("Segoe UI", 14))
        right_panel.addWidget(self.preview)

        # Save Button
        self.btn_save = PrimaryPushButton()
        self.btn_save.setFixedHeight(45)
        self.btn_save.clicked.connect(self.save_file)
        right_panel.addWidget(self.btn_save)

        # Console
        self.console = TextEdit()
        self.console.setReadOnly(True)
        self.console.setFixedHeight(100)
        self.console.setFont(QFont("Consolas", 10))
        right_panel.addWidget(self.console)

        main_layout.addLayout(right_panel, 2)

    def _retranslate_ui(self):
        self.setWindowTitle(self._t("window_title"))
        self.search_bar.setPlaceholderText(self._t("search_ph"))
        self.btn_select_all.setText(self._t("select_all"))
        self.btn_clear_all.setText(self._t("clear_all"))
        self._build_menubar()
        self.btn_add_set.setText(self._t("add_set"))
        self.btn_delete_set.setText(self._t("delete_set"))
        self.lbl_output_dir.setText(self._t("output_dir"))
        self.lbl_file_name.setText(self._t("file_name"))
        self.lbl_format.setText(self._t("format"))
        self.lbl_dup_mode.setText(self._t("dup_mode"))
        self.lbl_sort_mode.setText(self._t("sort_mode"))
        self.lbl_range.setText(self._t("unicode_range"))
        self.lbl_preview.setText(self._t("preview"))
        self.btn_browse.setText(self._t("browse"))
        self.btn_save.setText(self._t("save"))

        # Combos
        self.fmt_combo.clear()
        self.fmt_combo.addItems([self._t(f"fmt{i}") for i in range(4)])
        
        self.dup_combo.clear()
        self.dup_combo.addItem(self._t("dup_only_common"), "only_common")
        self.dup_combo.addItem(self._t("dup_unique"), "unique")
        self.dup_combo.addItem(self._t("dup_all"), "all")
        self.dup_combo.setCurrentIndex(2)

        self.sort_combo.clear()
        self.sort_combo.addItem(self._t("sort_manual"), "manual")
        self.sort_combo.addItem(self._t("sort_unicode"), "unicode")

        # Menus
        # Titles are already set in _build_menubar, so we don't need to set them here
        pass

    def _set_range(self, start, end):
        self.range_start.setText(f"U+{start:04X}")
        self.range_end.setText(f"U+{end:04X}")

    def load_sets(self):
        self.list_widget.blockSignals(True)
        self.list_widget.clear()
        if not os.path.exists(SETS_DIR):
            os.makedirs(SETS_DIR)
        
        files = sorted([f for f in os.listdir(SETS_DIR) if f.endswith(".txt")])
        for f in files:
            name = f.replace(".txt", "")
            item = QListWidgetItem(name)
            item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsUserCheckable | Qt.ItemIsDragEnabled)
            item.setCheckState(Qt.Unchecked)
            self.list_widget.addItem(item)
        self.list_widget.blockSignals(False)
        self.update_preview()

    def copy_preview(self):
        text = self.preview.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
            self.log_message("OK: Preview copied to clipboard", "ok")
        else:
            self.log_message("Error: Preview is empty", "error")

    def filter_sets(self, text):
        text = text.lower()
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            item.setHidden(text not in item.text().lower())

    def select_all(self):
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if not item.isHidden():
                item.setCheckState(Qt.Checked)

    def clear_all(self):
        for i in range(self.list_widget.count()):
            self.list_widget.item(i).setCheckState(Qt.Unchecked)

    def add_set(self):
        paths, _ = QFileDialog.getOpenFileNames(self, self._t("dlg_add_title"), "", self._t("dlg_file_filter"))
        if not paths: return
        for p in paths:
            dest = os.path.join(SETS_DIR, os.path.basename(p))
            if os.path.exists(dest):
                w = MessageBox(self._t("dlg_file_exists"), self._t("dlg_overwrite_q", name=os.path.basename(p)), self)
                if w.exec():
                    try:
                        with open(p, "rb") as s, open(dest, "wb") as d: d.write(s.read())
                    except Exception as e: self.log_message(f"Error: {e}", "error")
            else:
                try:
                    with open(p, "rb") as s, open(dest, "wb") as d: d.write(s.read())
                except Exception as e: self.log_message(f"Error: {e}", "error")
        self.load_sets()

    def delete_set(self):
        checked = [self.list_widget.item(i) for i in range(self.list_widget.count()) if self.list_widget.item(i).checkState() == Qt.Checked]
        if not checked: return
        names = ", ".join([i.text() for i in checked])
        w = MessageBox(self._t("dlg_delete_title"), self._t("dlg_delete_q", names=names), self)
        if w.exec():
            for i in checked:
                try: os.remove(os.path.join(SETS_DIR, i.text() + ".txt"))
                except Exception as e: self.log_message(f"Error: {e}", "error")
            self.load_sets()

    def update_preview(self):
        chars = self._collect_chars(respect_range=False) or []
        self.char_count_label.setText(self._t("n_chars", n=len(chars)))
        text = " ".join(chars[:300])
        if len(chars) > 300:
            text += f"  ... (+{len(chars) - 300} more)"
        self.preview.setPlainText(text)

    def select_directory(self):
        directory = QFileDialog.getExistingDirectory(self, self._t("dlg_dir_title"))
        if directory:
            directory = os.path.abspath(directory)
            self.dir_input.setText(directory)
            self.settings.setValue("last_directory", directory)

    def _parse_range(self):
        def parse_val(txt, default):
            txt = txt.strip().upper().replace("U+", "").replace("0X", "")
            return int(txt, 16) if txt else default
        try:
            return parse_val(self.range_start.text(), 0), parse_val(self.range_end.text(), 0x10FFFF)
        except:
            return None, None

    def _collect_chars(self, respect_range=True):
        chars = []
        checked_items = [self.list_widget.item(i) for i in range(self.list_widget.count()) if self.list_widget.item(i).checkState() == Qt.Checked]
        
        if not checked_items: return []

        for item in checked_items:
            try:
                with open(os.path.join(SETS_DIR, item.text() + ".txt"), "r", encoding="utf-8") as f:
                    for line in f:
                        ch = line.strip()
                        if ch: chars.append(ch)
            except: pass
        
        if respect_range:
            start, end = self._parse_range()
            if start is not None:
                chars = [ch for ch in chars if start <= ord(ch[0]) <= end]
        
        dup_mode = self.dup_combo.currentData()
        if dup_mode == "only_common":
            if len(checked_items) > 1:
                all_sets = []
                for item in checked_items:
                    s_chars = []
                    try:
                        with open(os.path.join(SETS_DIR, item.text() + ".txt"), "r", encoding="utf-8") as f:
                            for line in f:
                                ch = line.strip()
                                if ch: s_chars.append(ch)
                    except: pass
                    if respect_range:
                        start, end = self._parse_range()
                        if start is not None:
                            s_chars = [ch for ch in s_chars if start <= ord(ch[0]) <= end]
                    all_sets.append(set(s_chars))
                if all_sets:
                    chars = list(set.intersection(*all_sets))
        elif dup_mode == "unique":
            seen = set()
            unique = []
            for ch in chars:
                if ch not in seen:
                    seen.add(ch)
                    unique.append(ch)
            chars = unique
        
        if self.sort_combo.currentData() == "unicode":
            chars = sorted(chars, key=lambda ch: ord(ch[0]))
        
        return chars

    def _format_chars(self, chars):
        idx = self.fmt_combo.currentIndex()
        if idx == 0: return "\n".join(chars)
        if idx == 1: return ", ".join(chars)
        if idx == 2: return " ".join(chars)
        if idx == 3: return json.dumps(chars, ensure_ascii=False, indent=2)
        return "\n".join(chars)

    def save_file(self):
        directory = self.dir_input.text().strip()
        filename = self.file_input.text().strip()
        if not os.path.isdir(directory):
            self.log_message(self._t("err_invalid_dir"), "error"); return
        if not filename:
            self.log_message(self._t("err_no_filename"), "error"); return
        
        chars = self._collect_chars(respect_range=True)
        if not chars:
            self.log_message(self._t("err_no_chars"), "error"); return
        
        path = os.path.join(directory, filename)
        if os.path.exists(path):
            w = MessageBox(self._t("dlg_file_exists"), self._t("dlg_overwrite_q", name=filename), self)
            if not w.exec():
                return
        
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._format_chars(chars))
            self.log_message(self._t("ok_saved", n=len(chars), path=path), "ok")
        except Exception as e:
            self.log_message(f"Error: {e}", "error")

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            if any(u.toLocalFile().endswith(".txt") for u in event.mimeData().urls()):
                event.acceptProposedAction()

    def dropEvent(self, event):
        paths = [u.toLocalFile() for u in event.mimeData().urls() if u.toLocalFile().endswith(".txt")]
        for p in paths:
            dest = os.path.join(SETS_DIR, os.path.basename(p))
            try:
                with open(p, "rb") as s, open(dest, "wb") as d: d.write(s.read())
            except: pass
        self.load_sets()

    def log_message(self, msg, kind="idle"):
        color = "#88ccff"
        if kind == "error": color = "#ff6b6b"
        elif kind == "ok": color = "#69e89b"
        
        self.console.append(f'<span style="color:{color};">{msg}</span>')
        self.console.verticalScrollBar().setValue(self.console.verticalScrollBar().maximum())

    def show_fullscreen_preview(self):
        chars = self._collect_chars(respect_range=False)
        if not chars: return
        FullscreenPreviewDialog(self, chars, self._t).exec()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CharLister()
    window.show()
    sys.exit(app.exec_())
