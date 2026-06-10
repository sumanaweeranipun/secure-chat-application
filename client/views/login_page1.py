# login_page1.py
import tkinter as tk
from tkinter import messagebox
import math
from client.viewmodel import ViewModel
from client.views.chat_ui import ChatUI

BG      = "#F5F6F8"
PRIMARY = "#6C63FF"


def main():
    root = tk.Tk()
    vm = ViewModel()
    root.title("Login")
    root.geometry("760x500")
    root.resizable(False, False)
    root.configure(bg=PRIMARY)

    # ── Gradient background ──────────────────────────────────────────────────
    bg_canvas = tk.Canvas(root, width=760, height=500, highlightthickness=0)
    bg_canvas.place(x=0, y=0)

    def draw_gradient(canvas, w, h,
                      color_left=(91, 96, 200),
                      color_right=(150, 80, 200)):
        r1, g1, b1 = color_left
        r2, g2, b2 = color_right
        for i in range(w):
            t = i / w
            r = int(r1 + (r2 - r1) * t)
            g = int(g1 + (g2 - g1) * t)
            b = int(b1 + (b2 - b1) * t)
            canvas.create_line(i, 0, i, h, fill=f"#{r:02x}{g:02x}{b:02x}")

    draw_gradient(bg_canvas, 760, 500)

    # ── Rounded card ─────────────────────────────────────────────────────────
    CARD_X, CARD_Y = 230, 38
    CARD_W, CARD_H = 300, 425
    RADIUS         = 18
    CARD_COLOR     = "#F0F0F5"

    def rounded_rect(canvas, x, y, w, h, r, **kwargs):
        points = [
            x+r, y,     x+w-r, y,
            x+w, y,     x+w,   y+r,
            x+w, y+h-r, x+w,   y+h,
            x+w-r, y+h, x+r,   y+h,
            x,   y+h,   x,     y+h-r,
            x,   y+r,   x,     y,
        ]
        return canvas.create_polygon(points, smooth=True, **kwargs)

    rounded_rect(bg_canvas, CARD_X, CARD_Y, CARD_W, CARD_H, RADIUS,
                 fill=CARD_COLOR, outline=CARD_COLOR)

    tk.Label(root, text="Welcome Back",
             font=("Helvetica", 22, "bold"),
             bg=CARD_COLOR, fg="#1a1a2e"
             ).place(x=CARD_X + CARD_W // 2, y=CARD_Y + 42, anchor="center")

    # ── Styled input fields ───────────────────────────────────────────────────
    def make_field(placeholder, y_pos, show=None):
        
        
        frame = tk.Frame(root, bg=CARD_COLOR)
        frame.place(x=CARD_X + 30, y=y_pos, width=CARD_W - 60, height=38)
        entry = tk.Entry(frame, font=("Helvetica", 11),
                         bg=CARD_COLOR, fg="#888", bd=0,
                         highlightthickness=0, insertbackground="#555")
        entry.insert(0, placeholder)
        entry.pack(fill="x")
        sep = tk.Frame(frame, bg="#BBBBCC", height=1)
        sep.pack(fill="x", side="bottom")

        def on_focus_in(e):
            if entry.get() == placeholder:
                entry.delete(0, "end")
                entry.config(fg="#222")
                if show:
                    entry.config(show=show)

        def on_focus_out(e):
            if entry.get() == "":
                entry.insert(0, placeholder)
                entry.config(fg="#888")
                if show:
                    entry.config(show="")

        entry.bind("<FocusIn>",  on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        entry.bind("<FocusIn>",  lambda e: sep.config(bg=PRIMARY), add="+")
        entry.bind("<FocusOut>", lambda e: sep.config(bg="#BBBBCC"), add="+")
        return entry

    username_entry = make_field("Username", CARD_Y + 105)
    password_entry = make_field("Password", CARD_Y + 170, show="•")

    # ── Gradient login button ─────────────────────────────────────────────────
    BTN_X = CARD_X + 30
    BTN_Y = CARD_Y + 230
    BTN_W = CARD_W - 60
    BTN_H = 42
    BTN_R = 10

    btn_canvas = tk.Canvas(root, width=BTN_W, height=BTN_H,
                            highlightthickness=0, bd=0, bg=CARD_COLOR)
    btn_canvas.place(x=BTN_X, y=BTN_Y)

    def draw_rounded_btn(canvas, w, h, r,
                         col_left=(90, 100, 220),
                         col_right=(180, 70, 210)):
        canvas.delete("all")
        for i in range(w):
            t  = i / w
            rc = int(col_left[0] + (col_right[0] - col_left[0]) * t)
            gc = int(col_left[1] + (col_right[1] - col_left[1]) * t)
            bc = int(col_left[2] + (col_right[2] - col_left[2]) * t)
            canvas.create_line(i, 0, i, h, fill=f"#{rc:02x}{gc:02x}{bc:02x}")
        steps = 30
        bg    = CARD_COLOR

        def arc_pts(cx, cy, a_start, a_end):
            pts = []
            for s in range(steps + 1):
                angle = math.radians(a_start + (a_end - a_start) * s / steps)
                pts.append(cx + r * math.cos(angle))
                pts.append(cy - r * math.sin(angle))
            return pts

        canvas.create_polygon([0, 0] + arc_pts(r, r, 90, 180) + [0, r],
                               fill=bg, outline=bg)
        canvas.create_polygon([w, 0] + arc_pts(w-r, r, 0, 90) + [w-r, 0],
                               fill=bg, outline=bg)
        canvas.create_polygon([0, h] + arc_pts(r, h-r, 180, 270) + [r, h],
                               fill=bg, outline=bg)
        canvas.create_polygon([w, h] + arc_pts(w-r, h-r, 270, 360) + [w, h-r],
                               fill=bg, outline=bg)
        canvas.create_text(w // 2, h // 2, text="Login",
                           font=("Helvetica", 12, "bold"), fill="white")

    draw_rounded_btn(btn_canvas, BTN_W, BTN_H, BTN_R)

    # ── Status label ──────────────────────────────────────────────────────────
    status_lbl = tk.Label(root, text="", font=("Helvetica", 8),
                           bg=CARD_COLOR, fg="red")
    status_lbl.place(x=CARD_X + CARD_W // 2, y=BTN_Y + 48, anchor="center")

    # ── Login logic (login_page1 auth: login_user + chat_ui) ─────────────────
    def do_login(event=None):
        username = username_entry.get().strip()
        password = password_entry.get().strip()

        if username in ("", "Username") or password in ("", "Password"):
            status_lbl.config(text="⚠ Please enter username and password.", fg="#cc4400")
            return

        status_lbl.config(text="Connecting to server...", fg="#555")
        root.update()

        vm.login(username, password)
        wait_for_auth(username, attempts=50)

    def wait_for_auth(username, attempts):
        resp = vm.auth_response
        if resp is None and attempts > 0:
            root.after(100, lambda: wait_for_auth(username, attempts - 1))
            return

        if resp and resp.get("ok"):
            root.destroy()
            app = ChatUI(vm, username)
            app.mainloop()
            return

        msg = resp.get("msg", "Login failed") if resp else "Server did not respond"
        status_lbl.config(text=msg, fg="#cc4400")
        
        
    # ── Button hover effects ──────────────────────────────────────────────────
    def btn_hover(event):
        
        btn_canvas.bind("<Button-1>", do_login)
        btn_canvas.bind("<Enter>", btn_hover)

        draw_rounded_btn(btn_canvas, BTN_W, BTN_H, BTN_R,
                         col_left=(70, 80, 200), col_right=(160, 50, 190))

    def btn_leave(event):
        draw_rounded_btn(btn_canvas, BTN_W, BTN_H, BTN_R)

    btn_canvas.bind("<Button-1>", do_login)
    btn_canvas.bind("<Enter>",    btn_hover)
    btn_canvas.bind("<Leave>",    btn_leave)
    root.bind("<Return>", do_login)

    # ── Links (Forgot Password / Sign Up) ─────────────────────────────────────
    LINK_Y = CARD_Y + 310

    forgot_frame = tk.Frame(root, bg=CARD_COLOR)
    forgot_frame.place(x=CARD_X + CARD_W // 2, y=LINK_Y, anchor="center")
    tk.Label(forgot_frame, text="Forgot ", bg=CARD_COLOR,
             fg="#555", font=("Helvetica", 9)).pack(side="left")
    lbl_forgot = tk.Label(forgot_frame, text="Password", bg=CARD_COLOR,
                           fg="#3366CC", font=("Helvetica", 9, "bold"),
                           cursor="hand2")
    lbl_forgot.pack(side="left")
    lbl_forgot.bind("<Button-1>",
                    lambda e: messagebox.showinfo("Forgot Password",
                                                  "Please contact the admin."))
    tk.Label(forgot_frame, text="?", bg=CARD_COLOR,
             fg="#555", font=("Helvetica", 9)).pack(side="left")

    signup_frame = tk.Frame(root, bg=CARD_COLOR)
    signup_frame.place(x=CARD_X + CARD_W // 2, y=LINK_Y + 24, anchor="center")
    tk.Label(signup_frame, text="Don't have an account? ",
             bg=CARD_COLOR, fg="#555", font=("Helvetica", 9)).pack(side="left")
    lbl_signup = tk.Label(signup_frame, text="Sign up", bg=CARD_COLOR,
                           fg="#3366CC", font=("Helvetica", 9, "bold"),
                           cursor="hand2")
    lbl_signup.pack(side="left")

    def go_signup(e):
        root.destroy()
        import signup_page
        signup_page.main()

    lbl_signup.bind("<Button-1>", go_signup)

    root.mainloop()


if __name__ == "__main__":
    main()
