"""Screenshot de uma rota do site, para verificação visual (por humanos e pelo Claude).

Uso (com `pnpm --filter web preview` ou outro servidor rodando):
  uv run --no-project --with playwright python -I scripts/screenshot.py URL SAIDA.png [LARGURA ALTURA] [--hover X,Y]

Usa o Google Chrome instalado (channel="chrome"), sem baixar navegador.
Obs.: `google-chrome --headless --screenshot` captura cedo demais e omite o mapa — use este script.
"""

import asyncio
import sys

from playwright.async_api import async_playwright


async def main(url: str, out: str, w: int = 1440, h: int = 860, hover: str | None = None) -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome")
        page = await browser.new_page(viewport={"width": w, "height": h})
        page.on("pageerror", lambda e: print("pageerror:", e))
        await page.goto(url)
        await page.wait_for_timeout(int(__import__("os").environ.get("WAIT","2500")))  # fade de entrada do mapa + câmera
        if hover:
            x, y = map(int, hover.split(","))
            await page.mouse.move(x - 60, y - 60)  # o hover só dispara com movimento real
            await page.mouse.move(x, y, steps=8)
            await page.wait_for_timeout(400)
        await page.screenshot(path=out)
        await browser.close()


if __name__ == "__main__":
    args = sys.argv[1:]
    hover = None
    if "--hover" in args:
        i = args.index("--hover")
        hover = args[i + 1]
        del args[i : i + 2]
    url, out, *dims = args
    asyncio.run(main(url, out, *(int(d) for d in dims), hover=hover))
