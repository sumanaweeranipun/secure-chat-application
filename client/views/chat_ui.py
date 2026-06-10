# chat_ui.py
import tkinter as tk
from client.viewmodel import ViewModel

try:
    from config import SERVER_HOST, SERVER_PORT
except ImportError:
    SERVER_HOST = "127.0.0.1"
    SERVER_PORT = 6000

# ── Theme ─────────────────────────────────────────────────────────────────────
GRADIENT_LEFT  = (91,  96,  200)
GRADIENT_RIGHT = (150, 80,  200)
CARD_COLOR     = "#F0F0F5"
PRIMARY        = "#6C63FF"
PRIMARY_HOVER  = "#5a52e0"
TEXT_DARK      = "#1a1a2e"
TEXT_MID       = "#555555"
TEXT_MUTED     = "#888888"
TEXT_LINK      = "#3366CC"
SEP_IDLE       = "#BBBBCC"
ONLINE_GREEN   = "#22c55e"
DARK_CARD      = "#1F1F2E"
DARK_TEXT      = "#E0E0F0"
DARK_MUTED     = "#7A7A9A"
DARK_SEP       = "#3A3A5A"
MIN_INPUT_H    = 2
MAX_INPUT_H    = 6
RADIUS         = 18


# ── Drawing helpers ───────────────────────────────────────────────────────────
def draw_gradient(canvas, w, h, col_left, col_right):
    r1, g1, b1 = col_left
    r2, g2, b2 = col_right
    for i in range(w):
        t = i / w
        canvas.create_line(i, 0, i, h,
            fill="#{:02x}{:02x}{:02x}".format(
                int(r1 + (r2-r1)*t),
                int(g1 + (g2-g1)*t),
                int(b1 + (b2-b1)*t),
            ))


def rounded_rect(canvas, x, y, w, h, r, **kwargs):
    pts = [
        x+r, y,   x+w-r, y,
        x+w, y,   x+w, y+r,
        x+w, y+h-r, x+w, y+h,
        x+w-r, y+h, x+r, y+h,
        x, y+h,  x, y+h-r,
        x, y+r,  x, y,
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)




# ── Main Application ──────────────────────────────────────────────────────────
class ChatUI(tk.Tk):
    def __init__(self,vm, username: str):
        super().__init__()
        self.vm = vm 
        self.username    = username
        
        if not self.vm.net.sock:
            self.vm.net.connect()

        self.active_chat = None
        self.dark_mode   = False
        self.closed = False
        self.rendered_users = None

        self.title(f"Chat  –  {username}")
        self.geometry("900x620")
        self.resizable(False, False)

        
        #self.vm = ViewModel()
        #self.vm.username = username
        


        self._build_ui()
        self._apply_theme()
        
        self.after(300, self._request_active_users)
        self.after(100, self._poll_messages)
        

    def _append(self, sender: str, body: str, time: str = ""):
        self.chat_log.configure(state="normal")
        tag = "self_sender" if sender == self.username else "sender"
        time_str = f"  {time[-8:-3]}" if time else ""   # HH:MM
        self.chat_log.insert(tk.END, f"{sender}{time_str}\n", tag)
        self.chat_log.insert(tk.END, f"{body}\n\n", "msg")
        self.chat_log.configure(state="disabled")
        self.chat_log.see(tk.END)

    # ── Build UI ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.bg_canvas = tk.Canvas(self, highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)

        SC_X, SC_Y, SC_W, SC_H = 20, 20, 220, 580
        self.sidebar_card = tk.Frame(self, bg=CARD_COLOR, bd=0)
        self.sidebar_card.place(x=SC_X, y=SC_Y, width=SC_W, height=SC_H)

        self.sidebar_title = tk.Label(
            self.sidebar_card, text="Online Users",
            font=("Helvetica", 13, "bold"), bg=CARD_COLOR, fg=TEXT_DARK,
        )
        self.sidebar_title.pack(anchor="w", padx=18, pady=(16, 8))

        self.sep_sidebar = tk.Frame(self.sidebar_card, height=1, bg=SEP_IDLE)
        self.sep_sidebar.pack(fill="x", padx=18, pady=(0, 8))

        self.users_frame = tk.Frame(self.sidebar_card, bg=CARD_COLOR)
        self.users_frame.pack(fill="both", expand=True, padx=10, pady=(0, 16))

        MC_X, MC_Y, MC_W, MC_H = 260, 20, 620, 580
        self.main_card = tk.Frame(self, bg=CARD_COLOR, bd=0)
        self.main_card.place(x=MC_X, y=MC_Y, width=MC_W, height=MC_H)

        self._SC = (SC_X, SC_Y, SC_W, SC_H)
        self._MC = (MC_X, MC_Y, MC_W, MC_H)

        hdr = tk.Frame(self.main_card, bg=CARD_COLOR)
        hdr.pack(fill="x", padx=20, pady=(16, 0))

        self.chat_title = tk.Label(
            hdr, text="Select a user →",
            font=("Helvetica", 16, "bold"), bg=CARD_COLOR, fg=TEXT_DARK,
        )
        self.chat_title.pack(side="left")

        self.theme_btn_cv = tk.Canvas(
            hdr, width=32, height=32,
            bg=CARD_COLOR, highlightthickness=0, cursor="hand2",
        )
        self.theme_btn_cv.pack(side="right", padx=(6, 0))
        self.theme_icon = self.theme_btn_cv.create_text(
            16, 16, text="☾", font=("Helvetica", 14), fill=TEXT_MID)
        self.theme_btn_cv.bind("<Button-1>", lambda e: self._toggle_theme())

        self.logout_lbl = tk.Label(
            hdr, text="Logout",
            font=("Helvetica", 10, "bold"), bg=CARD_COLOR, fg=TEXT_LINK, cursor="hand2",
        )
        self.logout_lbl.pack(side="right", padx=4)
        self.logout_lbl.bind("<Button-1>", lambda e: self.on_close())

        self.sep_header = tk.Frame(self.main_card, height=1, bg=SEP_IDLE)
        self.sep_header.pack(fill="x", padx=20, pady=(10, 0))

        self.chat_log = tk.Text(
            self.main_card, state="disabled", wrap="word",
            bd=0, highlightthickness=0, font=("Helvetica", 11),
            bg=CARD_COLOR, fg=TEXT_DARK, insertbackground=TEXT_DARK,
        )
        self.chat_log.pack(fill="both", expand=True, padx=20, pady=12)
        self.chat_log.tag_config("sender",      font=("Helvetica", 10, "bold"), foreground=PRIMARY)
        self.chat_log.tag_config("self_sender", font=("Helvetica", 10, "bold"), foreground="#888")
        self.chat_log.tag_config("msg",         font=("Helvetica", 11), foreground=TEXT_DARK)
        self.chat_log.tag_config("muted",       font=("Helvetica", 10, "italic"), foreground=TEXT_MUTED)

        self.sep_input = tk.Frame(self.main_card, height=1, bg=SEP_IDLE)
        self.sep_input.pack(side="bottom", fill="x", padx=20)

        input_row = tk.Frame(self.main_card, bg=CARD_COLOR)
        input_row.pack(side="bottom", fill="x", padx=20, pady=(0, 16))

        self.send_btn = tk.Button(
            input_row, text="➤  Send", command=self.send_message,
            font=("Helvetica", 11, "bold"), fg="white",
            bg=PRIMARY, activebackground=PRIMARY_HOVER, activeforeground="white",
            relief="flat", bd=0, padx=18, pady=10, cursor="hand2",
        )
        self.send_btn.pack(side="right", padx=(10, 0))
        self.send_btn.bind("<Enter>", lambda e: self.send_btn.config(bg=PRIMARY_HOVER))
        self.send_btn.bind("<Leave>", lambda e: self.send_btn.config(bg=PRIMARY))

        self._entry_wrap = tk.Frame(
            input_row, bg=CARD_COLOR,
            highlightbackground=SEP_IDLE, highlightcolor=PRIMARY, highlightthickness=1,
        )
        self._entry_wrap.pack(side="left", fill="both", expand=True)

        self.message_entry = tk.Text(
            self._entry_wrap, height=MIN_INPUT_H, wrap="word",
            bd=0, highlightthickness=0, font=("Helvetica", 11),
            bg=CARD_COLOR, fg=TEXT_DARK, insertbackground=TEXT_DARK,
            padx=8, pady=8,
        )
        self.message_entry.pack(fill="x", padx=2, pady=2)
        self.message_entry.bind("<FocusIn>",
            lambda e: self._entry_wrap.config(highlightbackground=PRIMARY))
        self.message_entry.bind("<FocusOut>",
            lambda e: self._entry_wrap.config(highlightbackground=SEP_IDLE))
        self.message_entry.bind("<KeyRelease>",  self._auto_resize)
        self.message_entry.bind("<Return>",       self.send_message)
        self.message_entry.bind("<Shift-Return>", self._new_line)

        self._input_row = input_row


    def _render_users(self, users: list):
        users = tuple(sorted(set(users)))
        if users == self.rendered_users:
            return
        self.rendered_users = users

        for w in self.users_frame.winfo_children():
            w.destroy()
        bg  = DARK_CARD if self.dark_mode else CARD_COLOR

        users = list(users)
        if self.username and self.username not in users:
            users.insert(0, self.username)

        others = [u for u in users if u != self.username]
        if self.username:
            tk.Label(
                self.users_frame,
                text=f"●  {self.username} (You)",
                font=("Helvetica", 11, "bold"),
                bg=bg,
                fg=ONLINE_GREEN,
            ).pack(anchor="w", padx=8, pady=(4, 8))

        if not others:
            tk.Label(self.users_frame, text="No other users online",
                     font=("Helvetica", 9, "italic"),
                     bg=bg, fg=DARK_MUTED if self.dark_mode else TEXT_MUTED,
                     wraplength=180
                     ).pack(anchor="w", padx=8, pady=4)
            return

        for user in others:
            btn = tk.Button(
                self.users_frame, text=f"●  {user}", anchor="w",
                font=("Helvetica", 11), fg=ONLINE_GREEN, bg=bg,
                activebackground=PRIMARY, activeforeground="white",
                relief="flat", bd=0, padx=8, pady=5, cursor="hand2",
                command=lambda u=user: self.open_chat(u),
            )
            btn.pack(fill="x", pady=2)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=PRIMARY, fg="white"))
            btn.bind("<Leave>", lambda e, b=btn, bg_=bg:
                     b.config(bg=bg_, fg=ONLINE_GREEN))

    # ── Chat actions ──────────────────────────────────────────────────────────
    def open_chat(self, user: str):
        self.active_chat = user
        self.chat_title.config(text=user)
        
        self.chat_log.configure(state="normal")
        self.chat_log.delete("1.0", tk.END)
        self.chat_log.configure(state="disabled")
        self.vm.net.send({
            "type": "history",
            "me": self.username,
            "other": user,
        })
        
    
    # repeat every 2 seconds
        

       

    def send_message(self, event=None):
        if not self.active_chat:
            return "break"
        msg = self.message_entry.get("1.0", tk.END).strip()
        if not msg:
            return "break"

        self.message_entry.delete("1.0", tk.END)
        self.message_entry.config(height=MIN_INPUT_H)

        # The server broadcasts the saved message back to the sender and receiver.
        # Rendering only that packet prevents duplicate local messages.
        self.vm.send_message(msg, self.active_chat)
        
        return "break"

    

    # ── Theme ─────────────────────────────────────────────────────────────────
    def _apply_theme(self):
        dm  = self.dark_mode
        bg  = DARK_CARD  if dm else CARD_COLOR
        txt = DARK_TEXT  if dm else TEXT_DARK
        mid = DARK_MUTED if dm else TEXT_MID
        sep = DARK_SEP   if dm else SEP_IDLE

        self.bg_canvas.delete("all")
        if dm:
            draw_gradient(self.bg_canvas, 900, 620, (18, 18, 42), (40, 20, 60))
        else:
            draw_gradient(self.bg_canvas, 900, 620, GRADIENT_LEFT, GRADIENT_RIGHT)

        rounded_rect(self.bg_canvas, *self._SC, RADIUS, fill=bg, outline=bg)
        rounded_rect(self.bg_canvas, *self._MC, RADIUS, fill=bg, outline=bg)

        self.sidebar_card.configure(bg=bg)
        self.sidebar_title.configure(bg=bg, fg=txt)
        self.sep_sidebar.configure(bg=sep)
        self.users_frame.configure(bg=bg)

        self.main_card.configure(bg=bg)
        self.chat_title.configure(bg=bg, fg=txt)
        self.logout_lbl.configure(bg=bg, fg=TEXT_LINK)
        self.theme_btn_cv.configure(bg=bg)
        self.theme_btn_cv.itemconfig(self.theme_icon,
            text="☀︎" if dm else "☾", fill=mid)
        self.sep_header.configure(bg=sep)

        self.chat_log.configure(bg=bg, fg=txt, insertbackground=txt)
        self.chat_log.tag_config("sender",      foreground=PRIMARY)
        self.chat_log.tag_config("self_sender", foreground=mid)
        self.chat_log.tag_config("msg",         foreground=txt)
        self.chat_log.tag_config("muted",       foreground=mid)

        self.sep_input.configure(bg=sep)
        self._input_row.configure(bg=bg)
        self._entry_wrap.configure(bg=bg, highlightbackground=sep)
        self.message_entry.configure(bg=bg, fg=txt, insertbackground=txt)
        self.send_btn.configure(bg=PRIMARY, fg="white",
            activebackground=PRIMARY_HOVER, activeforeground="white")
        self.rendered_users = None

    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self._apply_theme()

    def _auto_resize(self, event=None):
        lines  = int(self.message_entry.index("end-1c").split(".")[0])
        self.message_entry.config(height=min(max(lines, MIN_INPUT_H), MAX_INPUT_H))

    def _new_line(self, event):
        self.message_entry.insert("insert", "\n")
        self._auto_resize()
        return "break"
    
    
    

    # kept for backward compat
    def refresh_active_users(self):
        self._request_active_users()

    def _request_active_users(self):
        if self.closed:
            return
        try:
            if self.vm.net.sock:
                self.vm.net.send({"type": "active_users"})
        except Exception:
            pass
        self.after(2000, self._request_active_users)

    
    def on_close(self):
        self.closed = True
        try:
            if self.vm.net.sock:
                self.vm.net.sock.close()
        
        except Exception:
            pass

        self.destroy()



    
    def _poll_messages(self):
        
        while self.vm.messages:
            msg = self.vm.messages.pop(0)
            
            
            sender = msg.get("sender") or msg.get("from") or msg.get("username", "User")
            body = msg.get("body", "")
            to = msg.get("to")

            if sender == "Server":
                continue

            if to and self.active_chat not in (sender, to):
                continue

            if not to and self.active_chat and sender not in (self.username, self.active_chat):
                continue

            self._append(sender, body, msg.get("time", ""))
            
            
        self._render_users(list(self.vm.online_users))
            
                # run again after 100ms
        self.after(100, self._poll_messages)



if __name__ == "__main__":
    import sys
    
    from client.viewmodel import ViewModel
    
    uname = sys.argv[1] if len(sys.argv) > 1 else "You"
    
    vm = ViewModel()
    vm.login(uname, "123")   # ✅ TEMP login for testing
     
                
    app = ChatUI(vm, uname)
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
