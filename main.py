import flet as ft, random

def main(page: ft.Page):
    page.title = "Unitatry"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    st = {"s": 1, "ans": 0, "err": 0, "c": 0, "pts": 0, "d": 2, "cards": [], "nums": [], "ops": [], "sel": set()}
    DB = {"Выкид": ("vikyd.jpg", 4), "Мало математик": ("malo.jpg", 5), "Чёрный Юмор": ("chyorni.jpg", 6), "Подарок": ("podarok.jpg", 4)}

    ban = ft.Text("Ты. Открыл. БОЛЬШЕ ВОЗМОЖНОСТЕЙ!", size=18, weight="bold", color="amber400", visible=False)
    hud, info = ft.Text("", visible=False), ft.Text("")
    crow, erow, srow = ft.Row(alignment="center", visible=False), ft.Row(alignment="center", visible=False), ft.Row(alignment="center")
    txt = ft.Text("", size=32, weight="bold")
    btnd = ft.Button("Выкид (2)", visible=False)
    inp = ft.TextField(label="Ответ", width=200, keyboard_type=ft.KeyboardType.NUMBER)
    btn, skip = ft.Button("OK"), ft.Button("Дальше ->")
    stitle = ft.Text("", size=20, weight="bold")
    sbox = ft.Column([stitle, srow, skip], horizontal_alignment="center", visible=False)

    def cimg(src, w=120, h=180):
        return ft.Container(width=w, height=h, border_radius=8, clip_behavior=ft.ClipBehavior.HARD_EDGE, border=ft.border.all(2, "amber400"), content=ft.Image(src=src, width=w, height=h, fit=ft.ImageFit.COVER, filter_quality=ft.FilterQuality.NONE))

    def draw():
        res = st["nums"]
        for i, op in enumerate(st["ops"]):
            b = st["nums"][i + 1]
            res = res + b if op == "+" else (res - b if op == "-" else res * b)
        st["ans"] = res
        if not st["err"]:
            txt.value, txt.visible, erow.visible = f"{st['nums']} + {st['nums']} = ?", True, False
            return
        txt.visible, erow.visible = False, True
        erow.controls = [ft.Button(str(x), bgcolor="orange700" if i in st["sel"] else None, on_click=lambda e, k=i: (st["sel"].symmetric_difference_update({k}), draw(), page.update())) for i, x in enumerate(st["nums"])]
        for i, op in enumerate(st["ops"]): erow.controls.insert(i * 2 + 1, ft.Text(f" {op} ", size=22))
        erow.controls.append(ft.Text(" = ?", size=22))
        btnd.content, hud.value = f"Выкид ({st['d']})", f"Очки: {st['pts']} | Монеты: {st['c']}$"
        crow.controls = [cimg(DB[c], 75, 112) for c in st["cards"]]
        def new_ex():
            st["sel"].clear()
            st["d"] = 2 + ("Выкид" in st["cards"])
            n = 3 if (st["err"] and random.random() < 0.45) else 2
            st["nums"] = [random.randint(2, 12) for _ in range(n)]
            st["ops"] = [random.choice(["+", "-", "*"]) if st["err"] else "+"] * (n - 1)
            if "Чёрный Юмор" in st["cards"] and n == 3 and st["ops"] != "+": st["ops"] = "+"
            draw()
    
        def discard(e):
            if st["d"] > 0 and st["sel"]:
                for i in st["sel"]: st["nums"][i] = random.randint(1, 12)
                st["sel"].clear(); st["d"] -= 1; draw(); page.update()
        btnd.on_click = discard
    
        def shop(first=0):
            txt.visible = erow.visible = btnd.visible = inp.visible = btn.visible = False
            sbox.visible = True; srow.controls.clear()
            if first:
                stitle.value, skip.content, skip.disabled = "??? МАГАЗИН ???", "[НЕЛЬЗЯ ПРОПУСТИТЬ]", True
                srow.controls.append(ft.GestureDetector(on_tap=lambda e: buy("ERR", 0), content=cimg("math eror.jpg", 130, 192)))
            else:
                stitle.value, skip.content, skip.disabled = f"МАГАЗИН ({st['c']}$)", "Дальше ->", False
                av = [k for k in DB if k not in st["cards"]]
                for nm in random.sample(av, min(2, len(av))):
                    im, cs = DB[nm]
                    srow.controls.append(ft.Column([ft.GestureDetector(on_tap=lambda e, n=nm, c=cs: buy(n, c), content=cimg(im)), ft.Button(f"{cs}$", on_click=lambda e, n=nm, c=cs: buy(n, c))], horizontal_alignment="center"))
            page.update()
    
        def buy(nm, cs):
            if nm == "ERR": st["err"] = ban.visible = hud.visible = crow.visible = 1
            elif nm and st["c"] >= cs: st["c"] -= cs; st["cards"].append(nm); shop(0); return
            elif nm: info.value = f"Нужно {cs}$!"; page.update(); return
            sbox.visible = False; inp.visible = btn.visible = True; btnd.visible = bool(st["err"]); new_ex(); page.update()
        skip.on_click = lambda e: buy("", 0)
    
        def go(e):
            if not inp.value.strip().lstrip("-").isdigit(): info.value = "Введи число!"; page.update(); return
            if int(inp.value) == st["ans"]:
                if not st["err"]: info.value = "Верно!"
                else:
                    ch, ml = max(10, abs(st["ans"]) * 5), 1
                    if "Подарок" in st["cards"]:
                        ch += 50
                        if random.randint(1, 5) == 1: st["cards"].remove("Подарок"); st["c"] += 5
                    if "Чёрный Юмор" in st["cards"] and len(st["ops"]) == 2 and "+" in st["ops"]: ml *= 2
                    st["pts"] += ch * ml; st["c"] += 2 + (2 if "Мало математик" in st["cards"] and st["ans"] in (1, 2, 3) else 0)
                    info.value = f"+{ch * ml} ({ch}x{ml}) | Монеты: {st['c']}$"
            else: info.value = f"Неверно! Было {st['ans']}"
            inp.value = ""; st["s"] += 1
            if st["s"] == 3 and not st["err"]: shop(1); return
            if st["err"] and st["s"] % 2 == 1: shop(0); return
            new_ex(); page.update()

    inp.on_submit = btn.on_click = go
    new_ex(); page.add(ban, hud, crow, txt, erow, btnd, inp, btn, info, sbox)

ft.run(main, assets_dir="assets")
