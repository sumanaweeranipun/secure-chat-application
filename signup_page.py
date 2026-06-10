# signup_page.py
import tkinter as tk
from tkinter import messagebox
import math
from client.viewmodel import ViewModel


CARD_COLOR = "#F0F0F5"
ACCENT     = "#6C63FF"


def main():
    root = tk.Tk()
    vm = ViewModel()
    root.title("Sign Up – ChatApp")
    root.geometry("760x580")
    root.resizable(False, False)
    root.configure(bg=ACCENT)

    bg_canvas = tk.Canvas(root, width=760, height=580, highlightthickness=0)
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

    draw_gradient(bg_canvas, 760, 580)

    CARD_X, CARD_Y = 205, 30
    CARD_W, CARD_H = 350, 520
    RADIUS         = 18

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

    icon_canvas = tk.Canvas(root, width=44, height=44,
                             bg=CARD_COLOR, highlightthickness=0)
    icon_canvas.place(x=CARD_X + CARD_W // 2 - 22, y=CARD_Y + 22)
    icon_canvas.create_oval(0, 0, 40, 36, fill=ACCENT, outline=ACCENT)
    icon_canvas.create_polygon([8, 36, 18, 44, 20, 36], fill=ACCENT, outline=ACCENT)
    icon_canvas.create_oval(10, 12, 16, 18, fill="white", outline="white")
    icon_canvas.create_oval(19, 12, 25, 18, fill="white", outline="white")
    icon_canvas.create_oval(28, 12, 34, 18, fill="white", outline="white")

    tk.Label(root, text="Create Account",
             font=("Helvetica", 18, "bold"),
             bg=CARD_COLOR, fg="#1a1a2e"
             ).place(x=CARD_X + CARD_W // 2, y=CARD_Y + 80, anchor="center")

    tk.Label(root, text="Join the conversation today",
             font=("Helvetica", 9),
             bg=CARD_COLOR, fg="#888"
             ).place(x=CARD_X + CARD_W // 2, y=CARD_Y + 103, anchor="center")

    def make_field(placeholder, y_pos, show=None):
        frame = tk.Frame(root, bg=CARD_COLOR)
        frame.place(x=CARD_X + 30, y=y_pos, width=CARD_W - 60, height=40)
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
        entry.bind("<FocusIn>",  lambda e: sep.config(bg=ACCENT), add="+")
        entry.bind("<FocusOut>", lambda e: sep.config(bg="#BBBBCC"), add="+")
        return entry

    F_START = CARD_Y + 122
    F_GAP   = 58

    username_entry = make_field("Username",         F_START)
    password_entry = make_field("Password",         F_START + F_GAP,     show="•")
    confirm_entry  = make_field("Confirm Password", F_START + F_GAP * 2, show="•")

    BTN_X = CARD_X + 30
    BTN_Y = CARD_Y + 340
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
        bg = CARD_COLOR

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
        canvas.create_text(w // 2, h // 2, text="Sign Up",
                           font=("Helvetica", 12, "bold"), fill="white")

    draw_rounded_btn(btn_canvas, BTN_W, BTN_H, BTN_R)

    status_lbl = tk.Label(root, text="", font=("Helvetica", 8),
                           bg=CARD_COLOR, fg="red")
    status_lbl.place(x=CARD_X + CARD_W // 2, y=BTN_Y + 48, anchor="center")

    def do_signup(event=None):
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        confirm  = confirm_entry.get().strip()

        placeholders = {"Username", "Password", "Confirm Password"}
        if any(v in placeholders or v == "" for v in [username, password, confirm]):
            status_lbl.config(text="⚠  Please fill in all fields.", fg="#cc4400")
            return
        if len(username) < 3:
            status_lbl.config(text="⚠  Username must be at least 3 characters.", fg="#cc4400")
            return
        if len(password) < 4:
            status_lbl.config(text="⚠  Password must be at least 4 characters.", fg="#cc4400")
            return
        if password != confirm:
            status_lbl.config(text="⚠  Passwords do not match.", fg="#cc4400")
            return

# ✅ send signup request to server
        status_lbl.config(text="Creating account...", fg="#555")
        root.update()
        vm.auth_response = None
        vm.net.connect()
        vm.net.send({
            "type": "register",
            "username": username,
            "password": password
        })
        wait_for_register(username, attempts=50)
        return

        messagebox.showinfo(
    "ChatApp",
    f"🎉 Account created!\n\nUsername: {username}\n\nYou can now log in."
        )

        root.destroy()
        from client.views import login_page1
        login_page1.main()
        

    def wait_for_register(username, attempts):
        resp = vm.auth_response
        if resp is None and attempts > 0:
            root.after(100, lambda: wait_for_register(username, attempts - 1))
            return

        if resp and resp.get("ok"):
            messagebox.showinfo(
                "ChatApp",
                f"Account created!\n\nUsername: {username}\n\nYou can now log in."
            )
            root.destroy()
            from client.views import login_page1
            login_page1.main()
            return

        msg = resp.get("msg", "Registration failed") if resp else "Server did not respond"
        status_lbl.config(text=msg, fg="#cc4400")

    def btn_hover(e):
        draw_rounded_btn(btn_canvas, BTN_W, BTN_H, BTN_R,
                         col_left=(70, 80, 200), col_right=(160, 50, 190))

    def btn_leave(e):
        draw_rounded_btn(btn_canvas, BTN_W, BTN_H, BTN_R)

    btn_canvas.bind("<Button-1>", do_signup)
    btn_canvas.bind("<Enter>",    btn_hover)
    btn_canvas.bind("<Leave>",    btn_leave)
    root.bind("<Return>", do_signup)

    LINK_Y = BTN_Y + 68
    login_frame = tk.Frame(root, bg=CARD_COLOR)
    login_frame.place(x=CARD_X + CARD_W // 2, y=LINK_Y, anchor="center")
    tk.Label(login_frame, text="Already have an account? ",
             bg=CARD_COLOR, fg="#555", font=("Helvetica", 9)).pack(side="left")
    lbl_login = tk.Label(login_frame, text="Login",
                          bg=CARD_COLOR, fg="#3366CC",
                          font=("Helvetica", 9, "bold"), cursor="hand2")
    lbl_login.pack(side="left")

    def go_login(e):
        root.destroy()
        from client.views import login_page1
        login_page1.main()

    lbl_login.bind("<Button-1>", go_login)

    root.mainloop()


if __name__ == "__main__":
    main()
