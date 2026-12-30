import sqlite3
from datetime import datetime
from pathlib import Path
from kivy.app import App
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

DB = Path.home() / "trader_journal.db"
DEFAULT_RATE = 9.25
DEFAULT_TRADE_BAL = 230.0
DEFAULT_EXP_BAL = 500.0
Window.clearcolor = (0.04, 0.07, 0.09, 1)
Window.softinput_mode = "below_target"

RESULT_MAP = {
    "БОЛО (+)": "WIN",
    "ПОЁН (-)": "LOSS",
}

STATUS_MAP = {
    "ACTIVE": "ФАЪОЛ",
    "STOP_LOSS": "ЛИМИТИ ЗАРАР",
    "MAX_TRADES": "МАКСИМУМ САВДО",
}

KV = """
<CardBox@BoxLayout>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: 0.08, 0.13, 0.16, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(14)]

<PaneTrade>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    size_hint_x: 1
    size_hint_y: None
    height: dp(256)
    canvas.before:
        Color:
            rgba: 0.08, 0.13, 0.16, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(14)]

    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        spacing: dp(3)
        size_hint_x: 1
        size_hint_y: None
        height: dp(104)
        canvas.before:
            Color:
                rgba: 0.06, 0.20, 0.18, 1
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(12)]

        Label:
            id: trade_bal_lbl
            text: ""
            font_size: "13sp"
            color: 0.78, 0.94, 0.90, 1
            size_hint_y: None
            height: dp(22)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

        Label:
            id: trade_pnl_lbl
            text: ""
            font_size: "22sp"
            bold: True
            color: 0.18, 0.95, 0.58, 1
            size_hint_y: None
            height: dp(36)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

        Label:
            id: trade_plan_lbl
            text: ""
            font_size: "12sp"
            color: 0.88, 0.94, 0.96, 1
            size_hint_y: None
            height: dp(22)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

    ProgressBar:
        id: prog
        max: 10
        value: 0
        size_hint_x: 1
        size_hint_y: None
        height: dp(12)

    BoxLayout:
        orientation: "horizontal"
        size_hint_x: 1
        size_hint_y: None
        height: dp(44)
        spacing: dp(8)

        TextInput:
            id: pair_in
            text: "EUR/USD"
            multiline: False
            font_size: "15sp"
            size_hint_x: 0.42

        Spinner:
            id: res_sp
            text: "БОЛО (+)"
            values: ("БОЛО (+)", "ПОЁН (-)")
            size_hint_x: 0.33
            font_size: "13sp"

        TextInput:
            id: pnl_in
            text: "42.5"
            multiline: False
            input_filter: "float"
            font_size: "15sp"
            size_hint_x: 0.25

    Button:
        text: "Сабти савдо (+ / -)"
        size_hint_x: 1
        size_hint_y: None
        height: dp(42)
        bold: True
        background_normal: ""
        background_color: 0.10, 0.66, 0.44, 1
        on_release: app.root.save_trade()

<PaneExp>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    size_hint_x: 1
    size_hint_y: None
    height: dp(256)
    canvas.before:
        Color:
            rgba: 0.08, 0.13, 0.16, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(14)]

    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        spacing: dp(4)
        size_hint_x: 1
        size_hint_y: None
        height: dp(96)
        canvas.before:
            Color:
                rgba: 0.22, 0.09, 0.09, 1
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(12)]

        Label:
            id: exp_bal_lbl
            text: ""
            font_size: "20sp"
            bold: True
            color: 1.0, 0.62, 0.56, 1
            size_hint_y: None
            height: dp(36)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

        Label:
            id: exp_usd_lbl
            text: ""
            font_size: "13sp"
            color: 0.92, 0.85, 0.84, 1
            size_hint_y: None
            height: dp(28)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

    BoxLayout:
        orientation: "horizontal"
        size_hint_x: 1
        size_hint_y: None
        height: dp(44)
        spacing: dp(8)

        TextInput:
            id: cat_in
            text: "Фоиз"
            hint_text: "Намуди хароҷот"
            multiline: False
            font_size: "14sp"
            size_hint_x: 0.48

        Spinner:
            id: cur_sp
            text: "TJS"
            values: ("TJS", "USD")
            size_hint_x: 0.24
            font_size: "13sp"

        TextInput:
            id: amt_in
            text: "50.0"
            multiline: False
            input_filter: "float"
            font_size: "15sp"
            size_hint_x: 0.28

    Button:
        text: "Сабти хароҷот"
        size_hint_x: 1
        size_hint_y: None
        height: dp(42)
        bold: True
        background_normal: ""
        background_color: 0.78, 0.28, 0.24, 1
        on_release: app.root.save_exp()

<PanePlan>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    size_hint_x: 1
    size_hint_y: None
    height: dp(256)
    canvas.before:
        Color:
            rgba: 0.08, 0.13, 0.16, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(14)]

    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        spacing: dp(4)
        size_hint_x: 1
        size_hint_y: None
        height: dp(136)
        canvas.before:
            Color:
                rgba: 0.07, 0.17, 0.26, 1
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(12)]

        Label:
            id: plan_trade_lbl
            text: ""
            font_size: "17sp"
            bold: True
            color: 0.25, 0.95, 0.62, 1
            size_hint_y: None
            height: dp(30)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

        Label:
            id: plan_exp_lbl
            text: ""
            font_size: "17sp"
            bold: True
            color: 1.0, 0.62, 0.56, 1
            size_hint_y: None
            height: dp(30)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

        Label:
            id: plan_rate_lbl
            text: ""
            font_size: "13sp"
            color: 0.88, 0.94, 0.96, 1
            size_hint_y: None
            height: dp(26)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

        Label:
            id: plan_limits_lbl
            text: ""
            font_size: "13sp"
            color: 0.78, 0.94, 0.90, 1
            size_hint_y: None
            height: dp(26)
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

    Button:
        text: "Тағйири нақша ва балансҳо"
        size_hint_x: 1
        size_hint_y: None
        height: dp(46)
        bold: True
        background_normal: ""
        background_color: 0.14, 0.46, 0.68, 1
        on_release: app.root.open_plan_popup()

<AppUI>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(10)

    BoxLayout:
        orientation: "horizontal"
        size_hint_y: None
        height: dp(36)
        spacing: dp(8)

        Label:
            text: "НАҚШАИ САВДО  •  1д / ОТС"
            font_size: "16sp"
            bold: True
            color: 0.95, 0.99, 0.98, 1
            text_size: (self.width, None)
            halign: "left"
            valign: "middle"

        Label:
            text: "Муаллифи барнома: Юсуфчон"
            size_hint_x: None
            width: dp(185)
            font_size: "10sp"
            bold: True
            color: 0.55, 0.88, 1.0, 1
            text_size: (self.width, None)
            halign: "right"
            valign: "middle"

    BoxLayout:
        orientation: "horizontal"
        size_hint_y: None
        height: dp(42)
        spacing: dp(6)

        Button:
            id: tab_trade
            text: "Савдо"
            bold: True
            font_size: "13sp"
            background_normal: ""
            background_color: 0.10, 0.66, 0.44, 1
            on_release: root.switch_tab("trade")

        Button:
            id: tab_exp
            text: "Хароҷот"
            bold: True
            font_size: "13sp"
            background_normal: ""
            background_color: 0.18, 0.24, 0.29, 1
            on_release: root.switch_tab("exp")

        Button:
            id: tab_plan
            text: "Нақша"
            bold: True
            font_size: "13sp"
            background_normal: ""
            background_color: 0.18, 0.24, 0.29, 1
            on_release: root.switch_tab("plan")

    BoxLayout:
        id: menu_container
        orientation: "vertical"
        size_hint_x: 1
        size_hint_y: None
        height: dp(256)

    CardBox:
        size_hint_y: 1
        BoxLayout:
            orientation: "horizontal"
            size_hint_y: None
            height: dp(32)

            Label:
                id: hist_title
                text: "Таърихи савдои имрӯз"
                font_size: "15sp"
                bold: True
                color: 0.85, 0.92, 0.96, 1
                text_size: (self.width, None)
                halign: "left"
                valign: "middle"

            Button:
                text: "Тоза кардан"
                size_hint_x: None
                width: dp(110)
                font_size: "12sp"
                background_normal: ""
                background_color: 0.22, 0.28, 0.34, 1
                on_release: root.clear_current_tab()

        ScrollView:
            do_scroll_x: False
            BoxLayout:
                id: hist_box
                orientation: "vertical"
                size_hint_y: None
                height: self.minimum_height
                spacing: dp(6)
"""


def _ensure_columns(conn: sqlite3.Connection) -> None:
    t_cols = {row[1] for row in conn.execute("PRAGMA table_info(trades)").fetchall()}
    if "created_at" not in t_cols:
        conn.execute("ALTER TABLE trades ADD COLUMN created_at TEXT DEFAULT ''")

    e_cols = {row[1] for row in conn.execute("PRAGMA table_info(expenses)").fetchall()}
    if "created_at" not in e_cols:
        conn.execute("ALTER TABLE expenses ADD COLUMN created_at TEXT DEFAULT ''")
    if "currency" not in e_cols:
        conn.execute("ALTER TABLE expenses ADD COLUMN currency TEXT DEFAULT 'USD'")

    p_cols = {row[1] for row in conn.execute("PRAGMA table_info(plans)").fetchall()}
    if "usd_rate" not in p_cols:
        conn.execute(f"ALTER TABLE plans ADD COLUMN usd_rate REAL DEFAULT {DEFAULT_RATE}")
    if "exp_bal" not in p_cols:
        conn.execute(f"ALTER TABLE plans ADD COLUMN exp_bal REAL DEFAULT {DEFAULT_EXP_BAL}")


def init_db():
    with sqlite3.connect(DB) as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS plans "
            f"(d TEXT PRIMARY KEY, bal REAL, exp_bal REAL DEFAULT {DEFAULT_EXP_BAL}, "
            f"target REAL, loss_lim REAL, max_t INTEGER, usd_rate REAL DEFAULT {DEFAULT_RATE})"
        )
        c.execute(
            "CREATE TABLE IF NOT EXISTS trades "
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, d TEXT, pair TEXT, pnl REAL, created_at TEXT DEFAULT '')"
        )
        c.execute(
            "CREATE TABLE IF NOT EXISTS expenses "
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, d TEXT, cat TEXT, amt REAL, currency TEXT DEFAULT 'USD', created_at TEXT DEFAULT '')"
        )
        _ensure_columns(c)


class PaneTrade(BoxLayout):
    pass


class PaneExp(BoxLayout):
    pass


class PanePlan(BoxLayout):
    pass


class AppUI(BoxLayout):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.today = datetime.now().strftime("%Y-%m-%d")
        self.active_tab = "trade"
        init_db()
        with sqlite3.connect(DB) as c:
            if not c.execute("SELECT 1 FROM plans WHERE d=?", (self.today,)).fetchone():
                c.execute(
                    "INSERT INTO plans(d, bal, exp_bal, target, loss_lim, max_t, usd_rate) VALUES(?,?,?,?,?,?,?)",
                    (self.today, DEFAULT_TRADE_BAL, DEFAULT_EXP_BAL, 100.0, 50.0, 10, DEFAULT_RATE),
                )
        self._panes = {
            "trade": PaneTrade(),
            "exp": PaneExp(),
            "plan": PanePlan(),
        }
        self.switch_tab("trade")

    def switch_tab(self, tab_name: str):
        self.active_tab = tab_name
        container = self.ids.menu_container
        container.clear_widgets()
        pane = self._panes[tab_name]
        container.add_widget(pane)

        buttons = {
            "trade": (self.ids.tab_trade, (0.10, 0.66, 0.44, 1)),
            "exp": (self.ids.tab_exp, (0.78, 0.28, 0.24, 1)),
            "plan": (self.ids.tab_plan, (0.14, 0.46, 0.68, 1)),
        }
        for key, (btn, active_col) in buttons.items():
            btn.background_color = active_col if key == tab_name else (0.18, 0.24, 0.29, 1)

        titles = {
            "trade": "Таърихи савдои имрӯз",
            "exp": "Таърихи хароҷоти имрӯз",
            "plan": "Ҳолати ду баланси алоҳида",
        }
        self.ids.hist_title.text = titles.get(tab_name, "Таърихи имрӯз")
        self.refresh()

    def _now_stamp(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def open_plan_popup(self):
        with sqlite3.connect(DB) as c:
            row = c.execute(
                f"SELECT bal, COALESCE(exp_bal, {DEFAULT_EXP_BAL}), target, loss_lim, max_t, COALESCE(usd_rate, {DEFAULT_RATE}) "
                "FROM plans WHERE d=?",
                (self.today,),
            ).fetchone()
        bal, exp_bal, target, loss_lim, max_t, usd_rate = (
            row if row else (DEFAULT_TRADE_BAL, DEFAULT_EXP_BAL, 100.0, 50.0, 10, DEFAULT_RATE)
        )

        root_box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        content.bind(minimum_height=content.setter("height"))

        def add_field(title, val, is_int=False):
            lbl = Label(text=title, size_hint_y=None, height=dp(22), halign="left", valign="middle")
            lbl.bind(size=lambda w, s: setattr(w, "text_size", (s[0], None)))
            content.add_widget(lbl)
            ti = TextInput(
                text=str(int(val) if is_int else val),
                multiline=False,
                input_filter="int" if is_int else "float",
                size_hint_y=None,
                height=dp(44),
            )
            content.add_widget(ti)
            return ti

        bal_in = add_field("Баланси 1: Савдо ($)", bal)
        exp_bal_in = add_field("Баланси 2: Хароҷот (TJS)", exp_bal)
        target_in = add_field("Ҳадафи рӯзона ($)", target)
        loss_in = add_field("Лимити зарар ($)", loss_lim)
        max_in = add_field("Максимум савдо дар рӯз", max_t, is_int=True)
        rate_in = add_field("Қурби 1$ ба сомонӣ (TJS)", usd_rate)

        scroll.add_widget(content)
        root_box.add_widget(scroll)

        popup = Popup(
            title="Нақшаи савдо ва балансҳо",
            content=root_box,
            size_hint=(0.94, 0.86),
            auto_dismiss=False,
        )

        btns = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        save_btn = Button(
            text="Сабт кардан",
            bold=True,
            background_normal="",
            background_color=(0.10, 0.66, 0.44, 1),
        )
        cancel_btn = Button(
            text="Бекор кардан",
            background_normal="",
            background_color=(0.28, 0.32, 0.36, 1),
        )

        def on_save(_btn):
            new_bal = float(bal_in.text or 0)
            new_exp_bal = float(exp_bal_in.text or 0)
            new_target = abs(float(target_in.text or 0))
            new_loss = abs(float(loss_in.text or 0))
            new_max = max(int(float(max_in.text or 1)), 1)
            new_rate = max(float(rate_in.text or DEFAULT_RATE), 0.01)
            with sqlite3.connect(DB) as c:
                c.execute(
                    "INSERT INTO plans(d, bal, exp_bal, target, loss_lim, max_t, usd_rate) VALUES(?,?,?,?,?,?,?) "
                    "ON CONFLICT(d) DO UPDATE SET bal=excluded.bal, exp_bal=excluded.exp_bal, "
                    "target=excluded.target, loss_lim=excluded.loss_lim, max_t=excluded.max_t, "
                    "usd_rate=excluded.usd_rate",
                    (self.today, new_bal, new_exp_bal, new_target, new_loss, new_max, new_rate),
                )
            popup.dismiss()
            self.refresh()

        save_btn.bind(on_release=on_save)
        cancel_btn.bind(on_release=lambda _btn: popup.dismiss())
        btns.add_widget(cancel_btn)
        btns.add_widget(save_btn)
        root_box.add_widget(btns)

        popup.open()

    def save_trade(self):
        pane = self._panes["trade"]
        v = abs(float(pane.ids.pnl_in.text or 0))
        result_code = RESULT_MAP.get(pane.ids.res_sp.text, "WIN")
        if result_code == "LOSS":
            v = -v
        pair_text = (pane.ids.pair_in.text or "EUR/USD").strip()
        stamp = self._now_stamp()
        with sqlite3.connect(DB) as c:
            c.execute(
                "INSERT INTO trades(d, pair, pnl, created_at) VALUES(?,?,?,?)",
                (self.today, pair_text, v, stamp),
            )
        self.refresh()

    def save_exp(self):
        pane = self._panes["exp"]
        v = abs(float(pane.ids.amt_in.text or 0))
        cat_text = (pane.ids.cat_in.text or "Фоиз").strip()
        cur_code = pane.ids.cur_sp.text or "TJS"
        stamp = self._now_stamp()
        with sqlite3.connect(DB) as c:
            c.execute(
                "INSERT INTO expenses(d, cat, amt, currency, created_at) VALUES(?,?,?,?,?)",
                (self.today, cat_text, v, cur_code, stamp),
            )
        self.refresh()

    def clear_current_tab(self):
        with sqlite3.connect(DB) as c:
            if self.active_tab == "trade":
                c.execute("DELETE FROM trades WHERE d=?", (self.today,))
            elif self.active_tab == "exp":
                c.execute("DELETE FROM expenses WHERE d=?", (self.today,))
            else:
                c.execute("DELETE FROM trades WHERE d=?", (self.today,))
                c.execute("DELETE FROM expenses WHERE d=?", (self.today,))
        self.refresh()

    def refresh(self):
        with sqlite3.connect(DB) as c:
            bal, exp_init_bal, target, loss_lim, max_t, usd_rate = c.execute(
                f"SELECT bal,COALESCE(exp_bal,{DEFAULT_EXP_BAL}),target,loss_lim,max_t,COALESCE(usd_rate,{DEFAULT_RATE}) "
                "FROM plans WHERE d=?",
                (self.today,),
            ).fetchone()
            cnt, raw = c.execute(
                "SELECT COUNT(*), COALESCE(SUM(pnl),0) FROM trades WHERE d=?", (self.today,)
            ).fetchone()
            exp_rows = c.execute(
                "SELECT cat, amt, COALESCE(currency,'USD'), created_at FROM expenses WHERE d=? ORDER BY id DESC LIMIT 20",
                (self.today,),
            ).fetchall()
            trades = c.execute(
                "SELECT pair, pnl, created_at FROM trades WHERE d=? ORDER BY id DESC LIMIT 20",
                (self.today,),
            ).fetchall()

        rate = max(float(usd_rate or DEFAULT_RATE), 0.01)
        exp_tjs_total = 0.0
        for _cat, amt, cur, _ts in exp_rows:
            amt_f = float(amt or 0)
            if (cur or "USD").upper() == "TJS":
                exp_tjs_total += amt_f
            else:
                exp_tjs_total += amt_f * rate

        trade_bal = bal + raw
        status_code = "STOP_LOSS" if raw <= -loss_lim else ("MAX_TRADES" if cnt >= max_t else "ACTIVE")
        status_tj = STATUS_MAP.get(status_code, "ФАЪОЛ")
        exp_bal_now = exp_init_bal - exp_tjs_total

        p_trade = self._panes["trade"]
        p_trade.ids.trade_bal_lbl.text = f"Баланси савдо: ${trade_bal:.2f}"
        p_trade.ids.trade_pnl_lbl.text = f"{'+' if raw >= 0 else ''}${raw:.2f}  (PnL)"
        p_trade.ids.trade_pnl_lbl.color = (0.18, 0.95, 0.58, 1) if raw >= 0 else (1.0, 0.36, 0.36, 1)
        p_trade.ids.trade_plan_lbl.text = (
            f"Савдо: {cnt}/{max_t} | Ҳадаф: ${target:.0f} | Лимит: -${loss_lim:.0f}"
        )
        p_trade.ids.prog.max = max(max_t, 1)
        p_trade.ids.prog.value = min(cnt, max_t)

        p_exp = self._panes["exp"]
        p_exp.ids.exp_bal_lbl.text = f"Баланси хароҷот: {exp_bal_now:.2f} смн"
        p_exp.ids.exp_usd_lbl.text = f"Сарфшудаи имрӯз: -{exp_tjs_total:.2f} смн  (Қурб: {rate:.2f})"

        p_plan = self._panes["plan"]
        p_plan.ids.plan_trade_lbl.text = f"Баланси 1 (Савдо): ${trade_bal:.2f}"
        p_plan.ids.plan_exp_lbl.text = f"Баланси 2 (Хароҷот): {exp_bal_now:.2f} смн"
        p_plan.ids.plan_rate_lbl.text = f"PnL савдо: {'+' if raw >= 0 else ''}${raw:.2f} | Ҳолат: {status_tj}"
        p_plan.ids.plan_limits_lbl.text = f"Қурб: 1$ = {rate:.2f} смн | Ҳадаф: ${target:.0f}"

        box = self.ids.hist_box
        box.clear_widgets()

        if self.active_tab == "trade":
            rows = [
                (
                    ts or self.today,
                    f"[{ts or self.today}] {pair} ({'Харид / Боло' if pnl >= 0 else 'Фурӯш / Поён'}) • {'+' if pnl >= 0 else ''}${pnl:.2f}",
                    (0.25, 0.95, 0.62, 1) if pnl >= 0 else (1.0, 0.42, 0.42, 1),
                )
                for pair, pnl, ts in trades
            ]
        elif self.active_tab == "exp":
            rows = []
            for cat, amt, cur, ts in exp_rows:
                is_tjs = (cur or "USD").upper() == "TJS"
                val_txt = f"{amt:.2f} смн" if is_tjs else f"${amt:.2f}"
                rows.append((ts or self.today, f"[{ts or self.today}] {cat} • -{val_txt}", (1.0, 0.65, 0.42, 1)))
        else:
            combined = []
            for pair, pnl, ts in trades:
                combined.append((
                    ts or self.today,
                    f"[{ts or self.today}] Савдо {pair} • {'+' if pnl >= 0 else ''}${pnl:.2f}",
                    (0.25, 0.95, 0.62, 1) if pnl >= 0 else (1.0, 0.42, 0.42, 1),
                ))
            for cat, amt, cur, ts in exp_rows:
                is_tjs = (cur or "USD").upper() == "TJS"
                val_txt = f"{amt:.2f} смн" if is_tjs else f"${amt:.2f}"
                combined.append((ts or self.today, f"[{ts or self.today}] Хароҷот {cat} • -{val_txt}", (1.0, 0.65, 0.42, 1)))
            combined.sort(key=lambda item: item[0], reverse=True)
            rows = combined

        for _ts, txt, col in rows[:25]:
            lbl = Label(
                text=txt,
                font_size="12sp",
                color=col,
                size_hint_y=None,
                height=dp(32),
                text_size=(box.width, None),
                halign="left",
                valign="middle",
            )
            lbl.bind(width=lambda w, val: setattr(w, "text_size", (val, None)))
            box.add_widget(lbl)


class TraderApp(App):
    def build(self):
        Builder.load_string(KV)
        return AppUI()


if __name__ == "__main__":
    TraderApp().run()
