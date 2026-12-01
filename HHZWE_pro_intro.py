import tkinter as tk
import random
import math

WIDTH, HEIGHT = 900, 500

root = tk.Tk()
root.title("HHZWE")
root.geometry("{}x{}".format(WIDTH, HEIGHT))
root.resizable(False, False)
root.configure(bg="black")

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                   bg="black", highlightthickness=0)
canvas.pack()

CX, CY = WIDTH // 2, HEIGHT // 2

letters = ["H", "H", "Z", "W", "E"]
letter_items = []
current = 0
impact_text = None
drop_y = -180
velocity = 1
shock_size = 20
particle_list = []
bounce_values = [-30, -20, -12, -6, -2, 0, -8, -4, 0]
bounce_index = 0
glow_colors = ["#444444", "#666666", "#888888", "#aaaaaa", "#cccccc", "#ffffff"]
glow_index = 0

def fade_letter(item, value):
    if value >= 255:
        canvas.itemconfig(item, fill="white")
        return
    color = "#{:02x}{:02x}{:02x}".format(value, value, value)
    canvas.itemconfig(item, fill=color)
    root.after(20, lambda: fade_letter(item, value + 15))

def show_letters():
    global current
    if current < len(letters):
        x = CX - 145 + current * 72
        item = canvas.create_text(
            x, CY, text=letters[current],
            fill="#050505", font=("Arial Black", 72, "bold")
        )
        letter_items.append(item)
        fade_letter(item, 5)
        current += 1
        root.after(180, show_letters)
    else:
        root.after(700, prepare_drop)

def prepare_drop():
    global impact_text, drop_y, velocity
    for item in letter_items:
        canvas.itemconfig(item, fill="#555555")
    drop_y = -180
    velocity = 1
    impact_text = canvas.create_text(
        CX, drop_y, text="HHZWE",
        fill="white", font=("Impact", 115)
    )
    drop()

def drop():
    global drop_y, velocity
    velocity += 1.7
    drop_y += velocity
    canvas.coords(impact_text, CX, drop_y)
    if drop_y < CY:
        root.after(16, drop)
    else:
        drop_y = CY
        canvas.coords(impact_text, CX, CY)
        root.after(10, impact)

def impact():
    flash = canvas.create_rectangle(0, 0, WIDTH, HEIGHT,
                                    fill="white", outline="")
    root.after(45, lambda: canvas.delete(flash))
    shockwave()
    particles()
    screen_shake(12, 0)
    root.after(180, bounce)

def shockwave():
    global shock_size
    if shock_size > 500:
        return
    ring = canvas.create_oval(
        CX - shock_size, CY - shock_size,
        CX + shock_size, CY + shock_size,
        outline="#aaaaaa", width=3
    )
    root.after(80, lambda: canvas.delete(ring))
    shock_size += 45
    root.after(20, shockwave)

def particles():
    for _ in range(70):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(3, 12)
        size = random.randint(2, 6)
        particle = canvas.create_oval(
            CX - size, CY - size, CX + size, CY + size,
            fill="#888888", outline=""
        )
        particle_list.append([particle, CX, CY, angle, speed])
    animate_particles()

def animate_particles():
    alive = False
    for p in particle_list:
        item, x, y, angle, speed = p
        x += math.cos(angle) * speed
        y += math.sin(angle) * speed
        speed *= 0.94
        p[1], p[2], p[4] = x, y, speed
        canvas.coords(item, x - 3, y - 3, x + 3, y + 3)
        if speed > 0.5:
            alive = True
    if alive:
        root.after(25, animate_particles)

def screen_shake(power, count):
    if count >= 12:
        root.geometry("{}x{}+0+0".format(WIDTH, HEIGHT))
        return
    x = random.randint(-power, power)
    y = random.randint(-power, power)
    root.geometry("{}x{}+{}+{}".format(WIDTH, HEIGHT, x, y))
    root.after(25, lambda: screen_shake(max(1, power - 1), count + 1))

def bounce():
    global bounce_index
    if bounce_index >= len(bounce_values):
        canvas.coords(impact_text, CX, CY)
        finish_effect()
        return
    canvas.coords(impact_text, CX, CY + bounce_values[bounce_index])
    bounce_index += 1
    root.after(45, bounce)

def finish_effect():
    global glow_index
    if glow_index >= len(glow_colors):
        canvas.itemconfig(impact_text, fill="white")
        return
    canvas.itemconfig(impact_text, fill=glow_colors[glow_index])
    glow_index += 1
    root.after(70, finish_effect)

root.after(500, show_letters)
root.mainloop()
