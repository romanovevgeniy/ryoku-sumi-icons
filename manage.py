import os, shutil, subprocess as sp, sys, re, json, time, hashlib
from pathlib import Path as P
name = 'Ryoku-Sumi'

def xdg(k, d):
    return P(os.environ.get('XDG_' + k + '_HOME') or P.home() / d)
dst = xdg('DATA', '.local/share') / 'icons' / name
state = xdg('STATE', '.local/state') / 'ryoku-sumi'
cfg = xdg('CONFIG', '.config')
active = state / 'active.json'

def gs(op, *args):
    return sp.check_output(['gsettings', op, 'org.gnome.desktop.interface', 'icon-theme', *args], text=True).strip()

def check():
    from xml.etree import ElementTree as ET
    for path in P(name).rglob('*.svg'):
        ET.parse(path)
    keys = [t.split('\t')[1] for t in P('coverage.tsv').read_text().splitlines()[1:]]
    for key in keys:
        if not (P(name) / 'scalable/apps' / (key + '.svg')).is_file():
            sys.exit(key)
    print(len(keys), 'ярлыка,', len(set(keys)), 'уникальное имя Icon. Все найдены.')

def snapshot(d):
    return {str(p.relative_to(d)): hashlib.sha256(p.read_bytes()).hexdigest() for p in d.rglob('*') if p.is_file()}

def undo():
    if not active.exists():
        sys.exit('Нет активной установки.')
    meta = json.loads(active.read_text())
    bak = P(meta['backup'])
    if gs('get') == repr(name):
        gs('set', meta['old'])
    for fn, original, changed in meta['gtk']:
        p = P(fn)
        if p.is_file() and (not p.is_symlink()) and (p.read_bytes() == changed.encode()):
            p.write_bytes(original.encode())
        elif not p.is_file() or p.read_bytes() != original.encode():
            print('GTK изменён после установки. Проверьте вручную:', p, 'Копия:', bak)
    if dst.is_dir() and (not dst.is_symlink()) and (dst / '.sumi-install').is_file() and ((dst / '.sumi-install').read_text() == str(bak)):
        shutil.move(dst, bak / 'removed')
    if (bak / 'previous').exists():
        if dst.exists():
            sys.exit('Путь занят. Старая тема сохранена в ' + str(bak))
        shutil.move(bak / 'previous', dst)
    active.unlink()
    print('Откат выполнен. Копия:', bak)

def install():
    check()
    if active.exists():
        sys.exit('Тема уже установлена. Для отката: bash install.sh rollback')
    if dst.is_symlink() or (dst.exists() and (not dst.is_dir())):
        sys.exit('Путь занят: ' + str(dst))
    old = gs('get')
    if gs('writable') != 'true':
        sys.exit('Настройка icon-theme заблокирована.')
    bak = state / str(time.time_ns())
    bak.mkdir(parents=True, mode=448)
    dst.parent.mkdir(parents=True, exist_ok=True)
    gtk = []
    for v in ['gtk-3.0', 'gtk-4.0']:
        p = cfg / v / 'settings.ini'
        if p.is_symlink() or not p.is_file():
            continue
        txt = p.read_bytes().decode()
        new = re.sub('(?m)^([ \\t]*gtk-icon-theme-name[ \\t]*=[ \\t]*)[^\\r\\n]*', '\\g<1>' + name, txt)
        if txt != new:
            shutil.copy2(p, bak / (v + '.ini'))
            gtk.append((str(p), txt, new))
    meta = json.dumps(dict(backup=str(bak), old=old, gtk=gtk))
    (bak / 'settings.json').write_text(meta)
    shutil.copytree(name, bak / 'new')
    (bak / 'new' / '.sumi-install').write_text(str(bak))
    active.write_text(meta)
    try:
        if dst.exists():
            shutil.move(dst, bak / 'previous')
        shutil.move(bak / 'new', dst)
        assert all(((dst / k).is_file() for k in snapshot(P(name))))
        if shutil.which('gtk-update-icon-cache'):
            sp.run(['gtk-update-icon-cache', '-f', dst], check=True)
        for fn, _, new in gtk:
            P(fn).write_bytes(new.encode())
        gs('set', name)
        if gs('get') != repr(name):
            raise RuntimeError('Не удалось применить GSettings')
    except BaseException:
        undo()
        raise
    print('Установлено:', dst, '\nРезервная копия:', bak)

def update():
    check()
    if not active.exists():
        sys.exit('Нет активной установки. Выполните bash install.sh')
    bak = P(json.loads(active.read_text())['backup'])
    marker = dst / '.sumi-install'
    if dst.is_symlink() or not marker.is_file() or marker.read_text() != str(bak):
        sys.exit('Не удалось подтвердить активную установку.')
    changes = bak / ('update-' + str(time.time_ns()))
    changes.mkdir(mode=448)
    restore = []
    try:
        for rel, digest in snapshot(P(name)).items():
            target = dst / rel
            if target.is_symlink() or dst.resolve() not in target.resolve().parents:
                raise ValueError(str(target))
            if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == digest:
                continue
            copy = changes / rel
            if target.exists():
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, copy)
            target.parent.mkdir(parents=True, exist_ok=True)
            restore.append((target, copy))
            shutil.copy2(P(name) / rel, target)
        if shutil.which('gtk-update-icon-cache'):
            sp.run(['gtk-update-icon-cache', '-f', dst], check=True)
    except BaseException:
        for target, copy in reversed(restore):
            if copy.exists():
                shutil.copy2(copy, target)
            else:
                target.unlink(missing_ok=True)
        raise
    print('Обновлено файлов:', len(restore))
cmd = sys.argv[1:] or ['install']
if cmd == ['install']:
    install()
elif cmd == ['update']:
    update()
elif cmd == ['rollback']:
    undo()
elif cmd == ['check']:
    check()
else:
    sys.exit('bash install.sh [check|install|update|rollback]')
