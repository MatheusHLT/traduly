import ctypes, sys, threading
from ctypes import wintypes
from html import escape
from PySide6.QtCore import Qt, QEvent, QAbstractNativeEventFilter, QTimer, QRect, QPoint, QSize, QPropertyAnimation, QSettings, QBuffer, QIODevice, Signal
from PySide6.QtGui import QPainter, QColor, QPen, QKeySequence, QCursor, QPixmap, QIcon, QFont
from PySide6.QtWidgets import *
import ia

COR = "#22c7e8"
def estilo(claro):
    fundo, texto, linha = ("#f4f6f8", "#14191f", "#b9c2cc") if claro else ("#171c23", "#e8edf2", "#333d49")
    return f"""QWidget{{background:{fundo};color:{texto};font:10pt 'Segoe UI'}}
QPushButton,QComboBox,QLineEdit,QTextBrowser{{border:1px solid {linha};border-radius:6px;padding:6px}}
QPushButton:hover{{border-color:{COR}}}"""

def icone_t():
    img = QPixmap(64, 64)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setBrush(QColor("black"))
    p.setPen(QPen(QColor(COR), 4))
    p.drawRoundedRect(3, 3, 58, 58, 10, 10)
    p.setFont(QFont("Segoe UI", 30, QFont.Bold))
    p.drawText(img.rect(), Qt.AlignCenter, "T")
    p.end()
    return QIcon(img)

IDIOMAS = ["Português (Brasil)", "Inglês", "Espanhol", "Francês", "Alemão", "Italiano", "Japonês", "Coreano", "Chinês"]

def ocultar_da_captura(w):
    # Windows 10 2004+: as janelas do Traduly não aparecem na própria leitura
    if sys.platform == "win32":
        ctypes.windll.user32.SetWindowDisplayAffinity(int(w.winId()), 0x11)

class Janela(QWidget):
    def showEvent(self, e):
        super().showEvent(e)
        ocultar_da_captura(self)

def botao(texto, acao, layout):
    b = QPushButton(texto)
    b.clicked.connect(lambda _=False: acao())
    layout.addWidget(b)
    return b

class Moldura(Janela):
    def __init__(self, estilo):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.estilo = estilo
    def paintEvent(self, _):
        p = QPainter(self)
        p.setPen(QPen(QColor(COR), 2, self.estilo))
        p.drawRect(self.rect().adjusted(1, 1, -2, -2))

class Seletor(Janela):
    escolhido = Signal(object, QRect)
    def __init__(self, tela):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.tela, self.a, self.b = tela, None, None
        self.setGeometry(tela.geometry())
        self.setWindowOpacity(0.4)
        self.setCursor(Qt.CrossCursor)
    def mousePressEvent(self, e):
        self.a = self.b = e.position().toPoint()
    def mouseMoveEvent(self, e):
        self.b = e.position().toPoint()
        self.update()
    def mouseReleaseEvent(self, e):
        r = QRect(self.a, e.position().toPoint()).normalized()
        self.close()
        if r.width() > 20 and r.height() > 20:
            self.escolhido.emit(self.tela, r)
    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.close()
    def paintEvent(self, _):
        p = QPainter(self)
        p.drawText(30, 40, "Arraste para marcar a área. Esc cancela.")
        if self.a:
            p.setPen(QPen(QColor(COR), 3))
            p.drawRect(QRect(self.a, self.b).normalized())

class BotaoT(Janela):
    """Quadrado flutuante: clique traduz, arraste move."""
    def __init__(self, acao):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.acao, self.inicio = acao, None
        self.setFixedSize(52, 52)
        self.setCursor(Qt.PointingHandCursor)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        self.letra = QLabel("T", alignment=Qt.AlignCenter)
        self.letra.setStyleSheet(f"background:black;color:{COR};border:2px solid {COR};border-radius:8px;font:bold 22pt 'Segoe UI'")
        v.addWidget(self.letra)
        self.tem_traducao = lambda: False
        self.x = QPushButton("✕", self)
        self.x.setGeometry(33, 3, 16, 16)
        self.x.setStyleSheet("background:#c0392b;color:white;border:0;border-radius:8px;padding:0;font:8pt 'Segoe UI'")
        self.x.hide()
        self.raio = QPushButton("⚡", self)
        self.raio.setGeometry(3, 3, 16, 16)
        self.raio.setToolTip("Selecionar região e traduzir na hora")
        self.raio.setStyleSheet("background:#f5b301;color:black;border:0;border-radius:4px;padding:0;font:9pt 'Segoe UI Symbol'")
        self.raio.hide()
        g = QApplication.primaryScreen().availableGeometry()
        self.move(g.right() - 70, g.center().y())
    def enterEvent(self, e):
        aberta = self.tem_traducao()
        self.x.setText("✕" if aberta else "⛶")
        self.x.setToolTip("Fechar tradução" if aberta else "Selecionar região")
        cor = "#c0392b" if aberta else "#1565c0"
        self.x.setStyleSheet(f"background:{cor};color:white;border:0;border-radius:4px;padding:0;font:9pt 'Segoe UI Symbol'")
        self.x.show()
        self.raio.show()
    def leaveEvent(self, e):
        self.x.hide()
        self.raio.hide()
    def mousePressEvent(self, e):
        self.inicio = e.globalPosition().toPoint()
        self.canto, self.moveu = self.pos(), False
    def mouseMoveEvent(self, e):
        d = e.globalPosition().toPoint() - self.inicio
        if self.moveu or d.manhattanLength() > 6:
            self.moveu = True
            self.move(self.canto + d)
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and not self.moveu:
            self.acao()

class Popup(Janela):
    BORDA = 8
    def __init__(self, app):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setMouseTracking(True)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.cor_fundo = QColor("#171c23")
        self.tam, self.arrasto, self.manual = 13, None, False
        self.lugar, self.interno, self.editando = None, False, False
        self.antes = self.aberta_em = None
        self.setMinimumSize(380, 130)
        self.resize(460, 180)
        fora = QVBoxLayout(self)
        fora.setContentsMargins(*[self.BORDA] * 4)
        miolo = QWidget()
        miolo.setCursor(Qt.ArrowCursor)
        fora.addWidget(miolo)
        v = QVBoxLayout(miolo)
        v.setContentsMargins(0, 0, 0, 0)
        self.textos = QWidget()
        t = QVBoxLayout(self.textos)
        t.setContentsMargins(0, 0, 0, 0)
        self.orig, self.trad = QLabel(), QLabel()
        for l in (self.orig, self.trad):
            l.setTextFormat(Qt.PlainText)
            l.setWordWrap(True)
            t.addWidget(l)
        t.addStretch()
        self.rolagem = QScrollArea(widgetResizable=True, frameShape=QFrame.NoFrame)
        self.rolagem.setWidget(self.textos)
        v.addWidget(self.rolagem, 1)
        self.area_ia = QWidget()
        ia_v = QVBoxLayout(self.area_ia)
        ia_v.setContentsMargins(0, 0, 0, 0)
        self.saida = QTextBrowser()
        ia_v.addWidget(self.saida)
        linha = QHBoxLayout()
        ia_v.addLayout(linha)
        self.pergunta = QLineEdit(placeholderText="Pergunte algo sobre este texto...")
        self.pergunta.returnPressed.connect(app.perguntar)
        linha.addWidget(self.pergunta)
        botao("Perguntar", app.perguntar, linha)
        botao("A-", lambda: self.fonte_ia(-1), linha)
        botao("A+", lambda: self.fonte_ia(1), linha)
        v.addWidget(self.area_ia, 3)
        self.area_ia.hide()
        h = QHBoxLayout()
        h.setSpacing(4)
        v.addLayout(h)
        botao("◀", lambda: app.ir(-1), h).setFixedWidth(34)
        self.num = QLabel()
        self.num.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        h.addWidget(self.num)
        botao("▶", lambda: app.ir(1), h).setFixedWidth(34)
        botao("Copiar original", lambda: QApplication.clipboard().setText(self.orig.text()), h)
        botao("A-", lambda: self.fonte(-1), h)
        botao("A+", lambda: self.fonte(1), h)
        self.btn_ia = botao("IA", app.abrir_ia, h)
        self.edicao = QWidget()
        e = QVBoxLayout(self.edicao)
        e.setContentsMargins(0, 0, 0, 0)
        self.fixar = QCheckBox("Sempre abrir neste local e configurações")
        e.addWidget(self.fixar)
        linha_e = QHBoxLayout()
        e.addLayout(linha_e)
        botao("Cancelar", app.fechar, linha_e)
        botao("Salvar", app.salvar_local, linha_e)
        v.addWidget(self.edicao)
        self.edicao.hide()
        self.cfg, self.tam_ia = app.cfg, int(app.cfg.value("fonte_ia", 10))
        self.fonte_ia(0)
        self.fonte(0)
    def fonte_ia(self, d):
        self.tam_ia = max(8, min(30, self.tam_ia + d))
        self.saida.setStyleSheet(f"QTextBrowser{{font-size:{self.tam_ia}pt}}")
        if not self.editando:
            self.cfg.setValue("fonte_ia", self.tam_ia)
    def fonte(self, d):
        self.tam = max(9, min(30, self.tam + d))
        self.trad.setStyleSheet(f"font-size:{self.tam}pt")
        self.orig.setStyleSheet(f"font-size:{self.tam - 3}pt;color:#8e9aa8")
        self.ajustar()
    def ajustar(self):
        # altura automática até o usuário redimensionar pela borda
        if not self.manual:
            largura = self.width() - 2 * self.BORDA
            texto = min(260, max(60, self.textos.layout().totalHeightForWidth(largura)))
            self.resize(self.width(), texto + 60 + (300 if self.area_ia.isVisibleTo(self) else 0))
        self.na_tela(self.lugar or self.pos())
    def na_tela(self, p):
        g = (QApplication.screenAt(p) or QApplication.primaryScreen()).availableGeometry()
        self.interno = True
        self.move(max(g.x(), min(p.x(), g.right() - self.width())),
                  max(g.y(), min(p.y(), g.bottom() - self.height())))
        self.interno = False
    def moveEvent(self, e):
        if self.isVisible() and not self.interno:
            self.lugar = self.pos()  # movido pelo usuário
    def alternar_ia(self, abrir):
        if abrir == self.area_ia.isVisibleTo(self):
            return
        if abrir:
            self.antes = self.pos()
        voltar = not abrir and self.pos() == self.aberta_em
        self.area_ia.setVisible(abrir)
        if self.manual:
            self.resize(self.width(), self.height() + (300 if abrir else -300))
        self.ajustar()
        if abrir:
            self.aberta_em = self.pos()
        elif voltar:
            self.na_tela(self.antes)
    def aplicar(self, claro, opacidade):
        fundo = "#f4f6f8" if claro else "#171c23"
        self.cor_fundo = QColor(fundo)
        # alfa mínimo 1: pixel totalmente transparente deixaria o clique passar
        self.cor_fundo.setAlpha(max(1, round(opacidade * 2.55)))
        self.setStyleSheet(f"QWidget{{background:transparent}} QPushButton,QLineEdit{{background:{fundo}}}")
        self.update()
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(self.cor_fundo)
        p.drawRoundedRect(self.rect(), 10, 10)
    def bordas(self, p):
        b, e = self.BORDA, Qt.Edges()
        if p.x() <= b: e |= Qt.LeftEdge
        if p.x() >= self.width() - b: e |= Qt.RightEdge
        if p.y() <= b: e |= Qt.TopEdge
        if p.y() >= self.height() - b: e |= Qt.BottomEdge
        return e
    def mousePressEvent(self, ev):
        e = self.bordas(ev.position())
        self.arrasto = None
        if e:
            self.manual = True
            self.windowHandle().startSystemResize(e)
        else:
            self.arrasto = ev.globalPosition().toPoint() - self.pos()
    def mouseMoveEvent(self, ev):
        if ev.buttons() & Qt.LeftButton:
            if self.arrasto:
                self.move(ev.globalPosition().toPoint() - self.arrasto)
            return
        e = self.bordas(ev.position())
        lado = bool(e & (Qt.LeftEdge | Qt.RightEdge))
        topo = bool(e & (Qt.TopEdge | Qt.BottomEdge))
        if lado and topo:
            diagonal = bool(e & Qt.LeftEdge) == bool(e & Qt.TopEdge)
            self.setCursor(Qt.SizeFDiagCursor if diagonal else Qt.SizeBDiagCursor)
        else:
            self.setCursor(Qt.SizeHorCursor if lado else Qt.SizeVerCursor if topo else Qt.ArrowCursor)

ATALHOS = {1: "Traduzir", 2: "Fechar tradução", 6: "Tela Inteira", 3: "Selecionar região", 4: "Selecionar e traduzir", 5: "Modo IA"}

class CampoAtalho(QLineEdit):
    """Grava a combinação apertada como 'modificadores;código;texto'."""
    def __init__(self, cfg, chave):
        super().__init__(readOnly=True, placeholderText="Clique para definir um atalho")
        self.cfg, self.chave = cfg, chave
        self.setContextMenuPolicy(Qt.NoContextMenu)
        self.setStyleSheet(f"QLineEdit:focus{{border:2px solid {COR};border-radius:6px}}")
        self.setText(cfg.value(chave, "").partition(";")[2].partition(";")[2])

    def event(self, e):
        # captura também Tab e Esc, que o Qt trataria antes
        if e.type() == QEvent.ShortcutOverride:
            e.accept()
            return True
        if e.type() == QEvent.KeyPress:
            self.keyPressEvent(e)
            return True
        return super().event(e)

    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:  # apaga o atalho
            self.cfg.remove(self.chave)
            self.clear()
        else:
            super().mousePressEvent(e)

    def keyPressEvent(self, e):
        vk, m = e.nativeVirtualKey(), e.modifiers()
        if e.key() in (Qt.Key_Control, Qt.Key_Shift, Qt.Key_Alt, Qt.Key_AltGr, Qt.Key_Meta):
            return
        mods = sum(v for q, v in ((Qt.AltModifier, 1), (Qt.ControlModifier, 2),
                                  (Qt.ShiftModifier, 4), (Qt.MetaModifier, 8)) if m & q)
        texto = QKeySequence(e.keyCombination()).toString()
        self.cfg.setValue(self.chave, f"{mods};{vk};{texto}")
        self.setText(texto)

class Atalhos(QAbstractNativeEventFilter):
    """Atalhos globais do Windows: funcionam com o jogo em foco."""
    def __init__(self, acao):
        super().__init__()
        self.acao = acao

    def nativeEventFilter(self, tipo, mensagem):
        if bytes(tipo) == b"windows_generic_MSG":
            m = wintypes.MSG.from_address(int(mensagem))
            if m.message == 0x0312:  # WM_HOTKEY
                n = m.wParam
                QTimer.singleShot(0, lambda: self.acao(n))
        return False, 0

class Principal(Janela):
    pronto = Signal(object, object, object)
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Traduly")
        self.quer_ia = False
        self.cfg = QSettings("Traduly", "Traduly")
        self.tela, self.area = QApplication.primaryScreen(), None
        self.blocos, self.i, self.geracao, self.ocupado = [], 0, 0, False
        v = QVBoxLayout(self)
        v.addWidget(QLabel("Marque a área (opcional) e clique no quadrado T para traduzir."))
        h = QHBoxLayout()
        v.addLayout(h)
        self.origem, self.destino = QComboBox(), QComboBox()
        self.origem.addItems(["Detectar idioma"] + IDIOMAS)
        self.destino.addItems(IDIOMAS)
        para = QLabel("para")
        para.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        h.addWidget(self.origem, 1)
        h.addWidget(para)
        h.addWidget(self.destino, 1)
        h2 = QHBoxLayout()
        v.addLayout(h2)
        botao("Selecionar região", self.selecionar, h2)
        botao("Tela inteira", self.remover, h2)
        botao("Chave da IA", self.pedir_chave, h2)
        botao("•••", self.configurar, h2).setToolTip("Configurações")
        self.moldura = Moldura(Qt.DashLine)
        self.sumir = QPropertyAnimation(self.moldura, b"windowOpacity", self, duration=800, startValue=1.0, endValue=0.0)
        self.sumir.finished.connect(self.moldura.hide)
        self.espera = QTimer(self, singleShot=True, interval=5000)
        self.espera.timeout.connect(self.sumir.start)
        self.popup, self.t = Popup(self), BotaoT(self.traduzir)
        self.t.tem_traducao = self.popup.isVisible
        self.t.raio.clicked.connect(lambda _=False: (self.t.raio.hide(), self.selecionar(instantaneo=True)))
        self.t.x.clicked.connect(lambda _=False: self.atalho_canto())
        self.pronto.connect(self.receber)
        self.popup.lugar = self.cfg.value("lugar")
        self.aplicar_config()
        self.t.show()
        self.filtro = Atalhos(self.atalho)
        QApplication.instance().installNativeEventFilter(self.filtro)
        self.popup.pergunta.installEventFilter(self)
        self.registrar_atalhos(True)

    def aplicar_config(self):
        claro = self.cfg.value("tema") == "Claro"
        QApplication.instance().setStyleSheet(estilo(claro))
        self.popup.aplicar(claro, int(self.cfg.value("opacidade", 100)))

    def aplicar_local(self):
        p, geo = self.popup, self.cfg.value("geo_salva")
        if geo is None:
            return
        p.fonte(int(self.cfg.value("fonte_salva", p.tam)) - p.tam)
        p.fonte_ia(int(self.cfg.value("fonte_ia_salva", p.tam_ia)) - p.tam_ia)
        p.manual, p.lugar = True, None
        p.resize(geo.size())
        p.na_tela(geo.topLeft())

    def editar_local(self):
        self.fechar()
        p = self.popup
        self.fonte_antes, self.tam_antes = p.tam, p.size()
        self.manual_antes, self.lugar_antes = p.manual, p.lugar
        p.alternar_ia(False)
        p.orig.setText("This is an example of the text.")
        p.trad.setText("Exemplo do texto")
        p.num.setText("1/1")
        p.btn_ia.setEnabled(True)
        self.ia_antes = p.tam_ia
        p.fixar.setChecked(self.cfg.value("fixar", False, type=bool))
        p.edicao.show()
        if self.cfg.value("geo_salva") is not None:
            self.aplicar_local()
        else:
            p.manual = False
            p.ajustar()
            p.na_tela(p.lugar or self.tela.availableGeometry().center() - QPoint(p.width() // 2, p.height() // 2))
        p.manual = True
        p.resize(p.width(), p.height() + 70)  # espaço da barra de edição
        p.editando = True
        p.show()

    def salvar_local(self):
        p = self.popup
        p.alternar_ia(False)
        p.editando = False
        p.edicao.hide()
        p.fonte_ia(0)
        self.cfg.setValue("fonte_ia_salva", p.tam_ia)
        geo = QRect(p.pos(), QSize(p.width(), p.height() - 70))  # sem a barra de edição
        p.resize(geo.size())
        self.cfg.setValue("geo_salva", geo)
        self.cfg.setValue("fonte_salva", p.tam)
        self.cfg.setValue("fixar", p.fixar.isChecked())
        p.lugar = p.pos()
        self.fechar()

    def configurar(self):
        d = QDialog(self)
        d.setWindowTitle("Configurações")
        f = QFormLayout(d)
        tema = QComboBox()
        tema.addItems(["Escuro", "Claro"])
        tema.setCurrentText(self.cfg.value("tema", "Escuro"))
        barra = QSlider(Qt.Horizontal, minimum=0, maximum=100, minimumWidth=200)
        barra.setValue(int(self.cfg.value("opacidade", 100)))
        valor = QLabel(f"{barra.value()}%", alignment=Qt.AlignCenter)
        def mudou(*_):
            self.cfg.setValue("tema", tema.currentText())
            self.cfg.setValue("opacidade", barra.value())
            valor.setText(f"{barra.value()}%")
            self.aplicar_config()
        tema.currentTextChanged.connect(mudou)
        barra.valueChanged.connect(mudou)
        f.addRow("Tema", tema)
        rotulo = QLabel("Opacidade do fundo")
        # grade: texto e barra na mesma linha, sempre alinhados pelo centro
        grade = QGridLayout()
        grade.setVerticalSpacing(0)
        grade.setHorizontalSpacing(10)
        grade.addWidget(rotulo, 0, 0, Qt.AlignVCenter)
        grade.addWidget(barra, 0, 1, Qt.AlignVCenter)
        grade.addWidget(valor, 1, 1)
        rotulo.ensurePolished()
        grade.setColumnMinimumWidth(0, max(rotulo.fontMetrics().horizontalAdvance(t)
                                           for t in ["Opacidade do fundo", *ATALHOS.values()]))
        for w, altura in ((rotulo, 22), (barra, 22), (valor, 20)):
            w.setFixedHeight(altura)
        # trilho desenhado por nós: fica no centro exato da altura, em qualquer estilo
        barra.setStyleSheet(f"QSlider::groove:horizontal{{height:4px;background:{COR};border-radius:2px}}"
                            f"QSlider::handle:horizontal{{width:16px;margin:-6px 0;border-radius:8px;background:{COR}}}")
        f.setHorizontalSpacing(10)
        f.setVerticalSpacing(12)
        f.addRow(grade)
        fixar = QCheckBox()
        fixar.setToolTip("Sempre abrir neste local e configurações")
        fixar.setChecked(self.cfg.value("fixar", False, type=bool))
        fixar.toggled.connect(lambda v: self.cfg.setValue("fixar", v))
        escolher = []
        local = QPushButton("Definir local e configurações fixas de tradução", autoDefault=False)
        local.clicked.connect(lambda _=False: (escolher.append(True), d.accept()))
        linha = QHBoxLayout()
        linha.addWidget(fixar)
        linha.addWidget(local, 1)
        f.addRow(linha)
        f.addRow(QLabel("Atalhos (botão direito apaga)", alignment=Qt.AlignCenter))
        for n, nome in ATALHOS.items():
            f.addRow(nome, CampoAtalho(self.cfg, f"atalho{n}"))
        self.registrar_atalhos(False)  # libera as teclas para regravar
        d.exec()
        self.registrar_atalhos(True)
        if escolher:
            self.editar_local()

    def eventFilter(self, obj, e):
        if e.type() in (QEvent.FocusIn, QEvent.FocusOut):
            self.registrar_atalhos(e.type() == QEvent.FocusOut, avisar=False)
        return False

    def registrar_atalhos(self, ligar, avisar=True):
        if sys.platform != "win32":
            return
        falhas = []
        for n, nome in ATALHOS.items():
            ctypes.windll.user32.UnregisterHotKey(None, n)
            valor = self.cfg.value(f"atalho{n}", "")
            if ligar and valor:
                mods, vk, texto = valor.split(";", 2)
                if not ctypes.windll.user32.RegisterHotKey(None, n, int(mods) | 0x4000, int(vk)):
                    falhas.append(f"{nome}: {texto}")
        if falhas and avisar:
            QMessageBox.warning(self, "Atalhos", "Já em uso (escolha outra combinação):\n" + "\n".join(falhas))

    def atalho(self, n):
        if QApplication.activeModalWidget() or (getattr(self, "seletor", None) and self.seletor.isVisible()):
            return
        if n == 1:
            self.traduzir()
        elif n == 2:
            self.fechar()
        elif n == 6:
            self.remover()  # mesmo efeito do botão "Tela inteira"
        elif n == 5:
            self.atalho_ia()
        else:
            self.selecionar(instantaneo=n == 4)

    def atalho_ia(self):
        p = self.popup
        # com tradução aberta (ou na prévia), abre ou fecha a IA como o botão
        if p.isVisible() and (self.blocos or p.editando):
            self.abrir_ia()
        else:  # sem tradução: traduz e abre a IA em seguida
            self.traduzir()
            self.quer_ia = self.ocupado

    def pedir_chave(self):
        k, ok = QInputDialog.getText(self, "Chave da IA", "Cole sua chave do Google AI Studio:", QLineEdit.Password)
        if ok:
            self.cfg.setValue("chave", k.strip())

    def rodar(self, funcao, retorno):
        def tarefa():
            try:
                self.pronto.emit(retorno, funcao(), None)
            except Exception as e:
                self.pronto.emit(retorno, None, str(e))
        threading.Thread(target=tarefa, daemon=True).start()

    def receber(self, retorno, valor, erro):
        retorno(valor, erro)

    def selecionar(self, instantaneo=False):
        tela = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
        self.seletor = Seletor(tela)
        def escolhido(tela, r):
            self.definir(tela, r)
            if instantaneo:
                QTimer.singleShot(150, self.traduzir)
        self.seletor.escolhido.connect(escolhido)
        self.seletor.show()
        self.seletor.activateWindow()

    def definir(self, tela, r):
        self.remover()
        self.tela, self.area = tela, r
        self.moldura.setGeometry(r.translated(tela.geometry().topLeft()).adjusted(-3, -3, 3, 3))
        self.moldura.setWindowOpacity(1)
        self.moldura.show()
        self.espera.start()

    def remover(self):
        self.fechar()
        self.area = None
        self.espera.stop()
        self.sumir.stop()
        self.moldura.hide()

    def fechar(self):
        self.quer_ia = False
        p = self.popup
        if p.editando:  # cancelado: volta ao que era
            p.editando = False
            p.edicao.hide()
            p.alternar_ia(False)
            p.fonte_ia(self.ia_antes - p.tam_ia)
            p.fonte(self.fonte_antes - p.tam)
            p.resize(self.tam_antes)
            p.manual, p.lugar = self.manual_antes, self.lugar_antes
        self.geracao += 1
        self.blocos = []
        self.salvar_lugar()
        self.popup.hide()
        self.t.letra.setText("T")

    def salvar_lugar(self):
        if self.popup.lugar is not None:
            self.cfg.setValue("lugar", self.popup.lugar)

    def regiao(self):
        return self.area or QRect(QPoint(0, 0), self.tela.size())

    def atalho_canto(self):
        self.t.x.hide()
        self.fechar() if self.popup.isVisible() else self.selecionar()

    def traduzir(self):
        if self.ocupado:
            return
        if not self.cfg.value("chave"):
            self.pedir_chave()
            return
        if self.popup.editando:
            self.fechar()
        r = self.regiao()
        foto = self.tela.grabWindow(0, r.x(), r.y(), r.width(), r.height())
        if foto.width() > 1600:
            foto = foto.scaledToWidth(1600, Qt.SmoothTransformation)
        buf = QBuffer()
        buf.open(QIODevice.WriteOnly)
        foto.save(buf, "PNG")
        args = (self.cfg.value("chave"), bytes(buf.data()), self.origem.currentText(), self.destino.currentText())
        self.ocupado, g = True, self.geracao
        self.t.letra.setText("…")
        self.rodar(lambda: ia.traduzir(*args), lambda b, e: self.traduzido(g, b, e))

    def traduzido(self, g, blocos, erro):
        self.ocupado = False
        quer_ia, self.quer_ia = self.quer_ia, False
        self.t.letra.setText("T")
        if g != self.geracao:
            return
        self.geracao += 1
        self.blocos, self.i = blocos or [], 0
        self.popup.alternar_ia(False)
        self.popup.btn_ia.setEnabled(bool(self.blocos))
        if self.cfg.value("fixar", False, type=bool):
            self.aplicar_local()
        self.mostrar(erro or "Nenhum texto encontrado. Escolha outra região.", novo=True)
        if quer_ia and self.blocos:
            self.abrir_ia()

    def ir(self, d):
        if self.blocos:
            self.i = (self.i + d) % len(self.blocos)
            self.mostrar()

    def mostrar(self, aviso="", novo=False):
        p, tela = self.popup, self.tela.geometry()
        alvo = self.regiao().translated(tela.topLeft())
        if self.blocos:
            b, r = self.blocos[self.i], QRect(alvo)
            try:
                y1, x1, y2, x2 = [float(n) / 1000 for n in b.get("box_2d")]
            except (TypeError, ValueError):
                y1, x1, y2, x2 = 0, 0, 1, 1
            alvo = QRect(r.x() + int(x1 * r.width()), r.y() + int(y1 * r.height()),
                         int((x2 - x1) * r.width()), int((y2 - y1) * r.height()))
            p.orig.setText(b.get("original", ""))
            p.trad.setText(b.get("traducao", ""))
            p.num.setText(f"{self.i + 1}/{len(self.blocos)}")
        else:
            p.orig.setText("")
            p.trad.setText(aviso)
            p.num.setText("0/0")
        p.ajustar()
        y = alvo.bottom() + 10
        if y + p.height() > tela.bottom():
            y = alvo.top() - p.height() - 10
        fixo = self.cfg.value("fixar", False, type=bool)
        if fixo and self.cfg.value("geo_salva") is not None:
            if novo:
                p.na_tela(self.cfg.value("geo_salva").topLeft())
        elif p.lugar is None:
            p.na_tela(QPoint(alvo.x(), y))
        p.show()
        self.t.raise_()

    def abrir_ia(self):
        p = self.popup
        if p.area_ia.isVisible():
            return p.alternar_ia(False)
        if p.editando:
            p.saida.setHtml("<p>This is an example of the text.</p><p><small>Exemplo do texto</small></p>"
                            "<p>Aqui aparece a explicação da IA.</p><h4>Palavras e expressões</h4>"
                            "<p><b>example</b>: exemplo<br><small>Outros sentidos: modelo, amostra</small></p>")
            return p.alternar_ia(True)
        self.explicado = "\n".join(b.get("original", "") for b in self.blocos)
        traducao = "\n".join(b.get("traducao", "") for b in self.blocos)
        texto, destino, g = self.explicado, self.destino.currentText(), self.geracao
        chave = self.cfg.value("chave")
        p.saida.setPlainText("Explicando...")
        p.alternar_ia(True)
        def fim(d, erro):
            if g != self.geracao:
                return
            if erro:
                return p.saida.setPlainText(erro)
            h = lambda s: escape(str(s)).replace("\n", "<br>")
            termos = "".join(f"<p><b>{h(t.get('termo',''))}</b>: {h(t.get('aqui',''))}"
                             f"<br><small>Outros sentidos: {h(t.get('outros',''))}</small></p>" for t in d.get("termos", []))
            p.saida.setHtml(f"<p>{h(texto)}</p><p style='color:#8e9aa8'><small>{h(traducao)}</small></p>"
                            f"<p>{h(d.get('resumo',''))}</p><h4>Palavras e expressões</h4>{termos}")
        self.rodar(lambda: ia.explicar(chave, texto, destino), fim)

    def perguntar(self):
        pergunta = self.popup.pergunta.text().strip()
        if not pergunta or self.popup.editando:
            return
        args = (self.cfg.value("chave"), self.explicado, pergunta, self.destino.currentText())
        g = self.geracao
        self.popup.pergunta.clear()
        self.popup.saida.append(f"<p><b>Você:</b> {escape(pergunta)}</p>")
        def fim(t, erro):
            if g == self.geracao:
                self.popup.saida.append(f"<p>{escape(erro or t)}</p>")
        self.rodar(lambda: ia.perguntar(*args), fim)

    def closeEvent(self, e):
        self.salvar_lugar()
        QApplication.quit()

app = QApplication(sys.argv)
if sys.platform == "win32":  # ícone próprio também na barra de tarefas
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Traduly")
app.setWindowIcon(icone_t())
janela = Principal()
janela.show()
sys.exit(app.exec())
