import flet as ft
import random

def main(page: ft.Page):
    page.title = "Unitatry"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    state = {"s": 0, "ok": 0, "ans": 0}
    txt = ft.Text(size=40, weight=ft.FontWeight.BOLD)
    inp = ft.TextField(
        label="Ответ",
        keyboard_type=ft.KeyboardType.NUMBER,
        width=200,
        text_align=ft.TextAlign.CENTER,
    )

    def go(e):
        if state["s"] > 0 and inp.value.strip() == str(state["ans"]):
            state["ok"] += 1
        state["s"] + = 1
        a, b = random.randint(1, 10), random.randint(1, 10)
        state["ans"] = a + b
        txt.value = f"{a} + {b} = ?"
        inp.value = ""
        page.update()
                step()

    inp.on_submit = go
    btn = ft.Button(content="ОК", on_click=go)
        state.update({"err": 0, "c": 0, "pts": 0, "d": 2, "cards": [], "nums": [], "ops": [], "sel": set()})
    banner = ft.Text("", size=18, color=ft.Colors.AMBER_400)
    hud = ft.Text("")
    row = ft.Row(alignment=ft.MainAxisAlignment.CENTER)
    shop = ft.Column(visible=False)

    def new_ex():
        state["sel"].clear()
        state["d"] = 2 + ("Выкид" in state["cards"])
        n = 3 if (state["err"] and random.random() < 0.5) else 2
        state["nums"] = [random.randint(2, 12) for _ in range(n)]
        op = random.choice(["+", "-", "*"]) if state["err"] else "+"
        state["ops"] = [op] * (n - 1)
        if "Чёрный Юмор" in state["cards"] and n == 3 and state["ops"][0] != "+":
            state["ops"][0] = "+"
        draw()

    def draw():
        res = state["nums"][0]
        for i, op in enumerate(state["ops"]):
            b = state["nums"][i + 1]
            res = res + b if op == "+" else (res - b if op == "-" else res * b)
        state["ans"] = res
        row.controls.clear()
        if not state["err"]:
            txt.value = f"{state['nums'][0]} + {state['nums'][1]} = ?"
            return
        txt.value = ""
        for i, x in enumerate(state["nums"]):
            col = ft.Colors.ORANGE_700 if i in state["sel"] else None
            row.controls.append(ft.Button(content=str(x), bgcolor=col, on_click=lambda e, k=i: sel_num(k)))
            if i < len(state["ops"]):
                row.controls.append(ft.Text(f" {state['ops'][i]} ", size=22))
        row.controls.append(ft.Text(" = ?", size=22))
        btn_d.content = f"Выкид ({state['d']})"
        hud.value = f"Очки: {state['pts']} | Мон: {state['c']} | {state['cards']}"

    def sel_num(k):
        state["sel"].symmetric_difference_update({k})
        draw()
        page.update()

    def discard(e):
        if state["d"] > 0 and state["sel"]:
            for i in state["sel"]:
                state["nums"][i] = random.randint(1, 12)
            state["d"] -= 1
            draw()
            page.update()

    btn_d = ft.Button(content="Выкид (2)", on_click=discard, visible=False)

    def show_shop(first=False):
        inp.visible = btn.visible = btn_d.visible = row.visible = txt.visible = False
        shop.visible = True
        shop.controls.clear()
        if first:
            shop.controls.append(ft.Button(content="[!] Математическая Ошибка (0)", on_click=lambda e: buy("ERR", 0)))
        else:
            for nm, cs in [("Выкид", 4), ("Мало математик", 5), ("Чёрный Юмор", 6)]:
                if nm not in state["cards"]:
                    shop.controls.append(ft.Button(content=f"{nm} ({cs})", on_click=lambda e, n=nm, c=cs: buy(n, c)))
            shop.controls.append(ft.Button(content="Дальше ->", on_click=lambda e: buy("", 0)))
        page.update()

    def buy(nm, cs):
        if nm == "ERR":
            state["err"] = 1
            banner.value = "Ты. Открыл. БОЛЬШЕ ВОЗМОЖНОСТЕЙ!"
        elif nm and state["c"] >= cs:
            state["c"] -= cs
            state["cards"].append(nm)
        shop.visible = False
        inp.visible = btn.visible = row.visible = txt.visible = True
        btn_d.visible = bool(state["err"])
        new_ex()
        page.update()

    def step():
        if state["err"]:
            state["pts"] += max(10, abs(state["ans"]) * 10)
            bonus = 2 if ("Мало математик" in state["cards"] and state["ans"] in (1, 2, 3)) else 0
            state["c"] += 2 + bonus
        if state["s"] == 3 and not state["err"]:
            show_shop(True)
        elif state["err"] and state["s"] % 2 == 1:
            show_shop(False)
        else:
            new_ex()
            page.update()

    page.add(banner, hud, txt, row, btn_d, inp, btn, shop)
    go(None)

ft.run(main)
