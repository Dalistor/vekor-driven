"""Command line of vekor-driven."""
import argparse
import json
import shutil
import subprocess
import sys
import time

from . import __version__, check, contracts, defold, docs, forge, licenses, luatest, play, project, versions, workspace

PLATFORMS = {"windows": "x86_64-win32", "linux": "x86_64-linux", "macos": "arm64-macos", "web": "wasm-web", "android": "armv7-android", "ios": "arm64-ios"}


def show_problems(problems):
    for where, text in problems:
        print(f"  {where}: {text}")
    print(f"Verificação: {len(problems)} problema(s)" if problems else "Verificação: tudo certo")
    return not problems


def show_tests(results, ok):
    for status, name, detail in results:
        if status == "fail":
            print(f"  FALHOU {name}: {detail}")
        elif status == "note":
            print(f"  {name}: {detail}")
    print(f"Testes: {sum(r[0] == 'pass' for r in results)} passaram, {sum(r[0] == 'fail' for r in results)} falharam")
    return ok


def show_reports(reports):
    for r in reports:
        print(f"{'OK    ' if r['ok'] else 'FALHOU'} {r['scenario']} ({r['seconds']} s)")
        for text in r["failures"] + r["errors"][:8]:
            print(f"    {text}")
        if "rules" in r:
            forged = sum(f["ms"] for f in r["forge"])
            loose = sorted({f["name"] for f in r["forge"] if not f["ready"]})
            print(f"    regras: {r['rules']['average_ms']:.3f} ms por passo (pior {r['rules']['worst_ms']:.2f}) · memória Lua: {r['lua_kb_start']} → {r['lua_kb']} KB · forja: {len(r['forge'])} itens em {forged:.0f} ms")
            if loose:
                print(f"    montados durante o jogo (ponha em 'variants' da receita para já saírem prontos): {', '.join(loose)}")
        for shot in r["shots"]:
            print(f"    captura: {shot}")
    return all(r["ok"] for r in reports)


def cmd_new(a):
    root = project.new(a.name, a.template, a.dir)
    print(f"Jogo criado em {root}\n\n  cd '{root}'\n  vekor           abre o chat; peça '$vekor-start' para definir o jogo\n  vekor run       joga\n  vekor verify    confere tudo")


def cmd_chat(a):
    return workspace.open_chat(defold.project_root(a.path), [o for o in a.options if o != "--"])


def cmd_contracts(a):
    words = {"proved": "comprovada", "failed": "FALHOU", "missing": "SEM PROVA", "person": "depende de uma pessoa"}
    found = contracts.report(defold.project_root())
    if not found:
        print("Nenhum contrato ainda. No chat, use '$spec' para criar o primeiro.")
    for c, rows in found:
        print(f"{c.get('id')} v{c.get('version', '?')} · {c.get('title', '')} [{'aprovado' if c.get('status') == 'approved' else 'rascunho' if c.get('status') == 'draft' else c.get('status')}]")
        for rule, text, state, detail in rows:
            print(f"  {rule:8} {words[state]:22} {text}" + (f"\n{'':12}{detail}" if detail else ""))
    return all(state in ("proved", "person") for c, rows in found for _, _, state, _ in rows)


def cmd_doctor(a):
    rows = []
    try:
        rows.append(("Defold", f"{defold.version()} em {defold.install()[0]}", True))
        for name, use in (("luajit-64", "análise, testes e forja"), ("gltf_validator", "validação de modelos"), ("dmengine", "jogar")):
            try:
                defold.tool(name)
                rows.append((name, f"incluído no Defold ({use})", True))
            except defold.VekorError as e:
                rows.append((name, str(e), False))
    except defold.VekorError as e:
        rows.append(("Defold", str(e), False))
    for name, use, need in (("Xvfb", "vekor play", True), ("ffmpeg", "capturas", True), ("blender", "modelagem complexa (opcional)", False)):
        found = shutil.which(name)
        rows.append((name, f"{found} ({use})" if found else f"não encontrado ({use})", bool(found) or not need))
    found = [name for name in ("claude", "codex") if shutil.which(name)]
    rows.append(("chat", ("IA disponível: " + ", ".join(found) if found else "sem Claude nem Codex instalados") + "; OpenRouter funciona com uma chave", True))
    if shutil.which("blender"):
        r = subprocess.run(["blender", "-b", "--factory-startup", "--python-expr", "import numpy"], capture_output=True, text=True, timeout=60)
        if "No module named" in r.stdout + r.stderr:
            rows.append(("blender/numpy", "falta: sem ele o Blender não exporta .glb (no Ubuntu: sudo apt install python3-numpy)", True))
    for name, text, ok in rows:
        print(f"{'ok ' if ok else '!! '} {name:15} {text}")
    return all(r[2] for r in rows)


def cmd_build(a):
    number, compiled = defold.build(defold.project_root(), a.force)
    print(f"Versão {number} compilada" if compiled else f"Versão {number}: nada mudou desde a última compilação")


def cmd_run(a):
    root = defold.project_root()
    number, _ = defold.build(root)
    print(f"Versão {number}", flush=True)
    return subprocess.run([defold.engine(root), *(f"--config={c}" for c in a.config), str(root / "build/default/game.projectc")], cwd=root).returncode == 0


def cmd_versions(a):
    root = defold.project_root()
    past, now = versions.history(root), versions.Version(root)
    for v in past[-a.last:] if a.last > 0 else past:
        changed = v.get("changed", [])
        what = f"{len(changed) + v.get('more', 0)} arquivo(s)" if changed else "sem lista de mudanças"      # the first one, or a new copy of the project
        print(f"{v['version']:10} {v['date'][:16].replace('T', ' ')}  {what}" + ("  <- atual" if v["version"] == now.number else ""))
        for name in changed if a.files else ():
            print(f"    {name}")
        if a.files and v.get("more"):
            print(f"    e mais {v['more']}")
    if now.new:
        print(f"{now.number:10} ainda não compilada")


def cmd_check(a):
    return show_problems(check.run(defold.project_root()))


def cmd_test(a):
    return show_tests(*luatest.run(defold.project_root()))


def cmd_play(a):
    reports = play.run(defold.project_root(), a.scenario, a.config)
    if a.json:
        print(json.dumps(reports, ensure_ascii=False))
        return all(r["ok"] for r in reports)
    return show_reports(reports)


def cmd_verify(a):
    root, started = defold.project_root(), time.time()
    ok = show_problems(check.run(root))
    ok = show_tests(*luatest.run(root)) and ok
    if not ok:
        print("Corrija os itens acima antes dos cenários.")
        return False
    ok = show_reports(play.run(root))
    print(f"{'Tudo certo' if ok else 'Há falhas'} em {time.time() - started:.0f} s. Abra as capturas para conferir a aparência.")
    return ok


def cmd_bundle(a):
    root, platform = defold.project_root(), PLATFORMS[a.platform]
    problems = check.run(root)
    if not show_problems(problems):
        return False
    out = root / "bundle" / a.platform
    out.mkdir(parents=True, exist_ok=True)
    now = versions.Version(root)
    steps = ["resolve"] if "dependencies" in (root / "game.project").read_text() else []
    defold.bob(root, "--archive", "--platform", platform, "--architectures", platform, "--variant", "release", "--output", f"build/{a.platform}", "--bundle-output", str(out), *now.settings(), *steps, "build", "bundle")
    now.save()
    (out / "CREDITS.md").write_text(licenses.credits(root) + "\n", encoding="utf-8")
    size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    print(f"Versão {now.number} pronta: {out} ({size / 1e6:.1f} MB)")


def cmd_forge_list(a):
    root = defold.project_root()
    total = [0, 0, 0]
    for name in forge.recipes(root):
        i = forge.info(root, name, a.detail)
        code = (root / (forge.module(root, name).replace(".", "/") + ".lua")).stat().st_size
        what = f"{i['triangles']} triângulos, {i['size']} m" if i["kind"] == "model" else f"{i['seconds']} s, pico {i['peak']}"
        print(f"{name:16} {i['kind']:6} código {code / 1024:6.1f} KB → {int(i['memory']) / 1024:7.1f} KB montado em {float(i['ms']):6.1f} ms   {what}")
        total = [total[0] + code, total[1] + int(i["memory"]), total[2] + float(i["ms"])]
    print(f"{'total':23} código {total[0] / 1024:6.1f} KB → {total[1] / 1024:7.1f} KB montado em {total[2]:6.1f} ms")


def cmd_forge_preview(a):
    root = defold.project_root()
    for k, v in forge.info(root, a.name, a.detail, a.param).items():
        print(f"{k}: {v}")
    path, views = forge.preview(root, a.name, a.detail, a.param)
    print(f"imagem: {path.relative_to(root)} ({views})")


def cmd_forge_export(a):
    print(f"Escrito: {forge.export(defold.project_root(), a.name, a.target, a.detail, a.param)}")


def cmd_forge_import(a):
    root = defold.project_root()
    target, r = forge.import_file(root, a.file, a.name, a.triangles, a.replace)
    (b0, b1), (c0, c1) = r["bytes"], r["compressed"]
    print(f"Receita: {target.relative_to(root)}\ntamanho: {b0 / 1024:.1f} KB → {b1 / 1024:.1f} KB (comprimidos: {c0 / 1024:.1f} → {c1 / 1024:.1f} KB)")
    print("triângulos: {} → {}".format(*r["triangles"]))
    for n in r["notes"]:
        print(f"atenção: {n}")
    print(f"Confira: vekor forge preview {target.stem}")


def cmd_assets_add(a):
    licenses.add(defold.project_root(), a.file, a.license, a.source, a.author)
    print("Registrado em assets/manifest.json")


def cmd_assets_credits(a):
    print(licenses.credits(defold.project_root()))


def cmd_docs(a):
    found, others = docs.search(" ".join(a.query))
    print("\n\n".join(found) if found else "Nada encontrado")
    if others:
        print("\nTambém: " + ", ".join(others))
    return bool(found)


def cmd_upgrade(a):
    project.upgrade(defold.project_root(), a.force)
    print(f"vekor/ e skills atualizados para {__version__}. Rode 'vekor verify'.")


def parser():
    p = argparse.ArgumentParser(prog="vekor", description="Cria jogos com IA sobre o Defold.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", metavar="comando", help="sem comando: abre o chat do jogo")

    def add(group, name, fn, help):
        c = group.add_parser(name, help=help, description=help)
        c.set_defaults(fn=fn)
        return c

    c = add(sub, "new", cmd_new, "cria um jogo que já roda")
    c.add_argument("name")
    c.add_argument("--template", choices=["2d", "3d"], default="3d")
    c.add_argument("--dir", default=".", help="pasta onde criar")
    c = add(sub, "chat", cmd_chat, "abre o chat do jogo, com o time de agentes")
    c.add_argument("path", nargs="?", default=".")
    c.add_argument("options", nargs=argparse.REMAINDER, help="opções do chat, depois de -- (por exemplo --backend claude)")
    add(sub, "contracts", cmd_contracts, "confere cada regra dos contratos")
    add(sub, "doctor", cmd_doctor, "confere o que está instalado")
    c = add(sub, "build", cmd_build, "compila")
    c.add_argument("--force", action="store_true")
    c = add(sub, "run", cmd_run, "compila e abre o jogo")
    c.add_argument("--config", action="append", default=[], metavar="chave=valor")
    c = add(sub, "versions", cmd_versions, "histórico das versões, numeradas sozinhas a cada mudança")
    c.add_argument("--last", type=int, default=10, metavar="N", help="quantas mostrar (0: todas)")
    c.add_argument("--files", action="store_true", help="mostra os arquivos que mudaram")
    add(sub, "check", cmd_check, "procura erros sem abrir o jogo")
    add(sub, "test", cmd_test, "roda os testes das regras")
    c = add(sub, "play", cmd_play, "joga os cenários sozinho e tira fotos")
    c.add_argument("scenario", nargs="*")
    c.add_argument("--config", action="append", default=[], metavar="chave=valor")
    c.add_argument("--json", action="store_true")
    add(sub, "verify", cmd_verify, "check + test + play")
    c = add(sub, "bundle", cmd_bundle, "gera a versão para distribuir")
    c.add_argument("platform", choices=PLATFORMS)

    f = sub.add_parser("forge", help="objetos e sons em código").add_subparsers(dest="action", required=True, metavar="ação")
    c = add(f, "list", cmd_forge_list, "tamanho e custo de cada receita")
    c.add_argument("--detail", type=float, default=1)
    c = add(f, "preview", cmd_forge_preview, "desenha a receita em uma imagem")
    e = add(f, "export", cmd_forge_export, "grava a receita como .glb ou .wav")
    for x in (c, e):
        x.add_argument("name")
    e.add_argument("target")
    for x in (c, e):
        x.add_argument("--detail", type=float, default=1)
        x.add_argument("--param", action="append", default=[], metavar="nome=valor")
    c = add(f, "import", cmd_forge_import, "converte um modelo .glb em receita")
    c.add_argument("file")
    c.add_argument("--name")
    c.add_argument("--triangles", type=int, help="limite de triângulos")
    c.add_argument("--replace", action="store_true")

    s = sub.add_parser("assets", help="origem e licença dos arquivos").add_subparsers(dest="action", required=True, metavar="ação")
    c = add(s, "add", cmd_assets_add, "registra um arquivo de assets/")
    c.add_argument("file")
    c.add_argument("--license", required=True)
    c.add_argument("--source", required=True)
    c.add_argument("--author", default="")
    add(s, "credits", cmd_assets_credits, "lista os créditos obrigatórios")

    c = add(sub, "docs", cmd_docs, "busca na referência oficial do Defold")
    c.add_argument("query", nargs="+")
    c = add(sub, "upgrade", cmd_upgrade, "atualiza vekor/ e as skills deste jogo")
    c.add_argument("--force", action="store_true")
    return p


def main(argv=None):
    a = parser().parse_args(argv)
    if not a.command:
        a.fn, a.path, a.options = cmd_chat, ".", []
    try:
        return 1 if a.fn(a) is False else 0
    except defold.VekorError as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130
