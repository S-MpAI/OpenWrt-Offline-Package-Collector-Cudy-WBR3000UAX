#!/usr/bin/env python3
"""
OpenWrt offline package collector для Cudy WBR3000UAX.
Собирает все .apk пакеты, необходимые для работы USB-модема ZTE
(VID:PID 19d2:0536) и luci-app-5gmodem, на компьютере с интернетом.

Использование:
    python openwrt_deps.py
Результат:
    openwrt-packages/  (скопировать на роутер в /tmp/ и установить)
"""
import json
import urllib.request
from pathlib import Path

# ---------------------------------------------------------------------------
# Конфигурация платформы
# ---------------------------------------------------------------------------

VERSION = "25.12.6"
ARCH    = "aarch64_cortex-a53"
TARGET  = "mediatek/filogic"
KERNEL  = "6.12.112-1-f0a7348f9cb959e1bf4d0447669b031e"
BASE    = f"https://downloads.openwrt.org/releases/{VERSION}"

REPOS = {
    "target_packages": f"{BASE}/targets/{TARGET}/packages",
    "kmods":           f"{BASE}/targets/{TARGET}/kmods/{KERNEL}",
    "packages":        f"{BASE}/packages/{ARCH}/packages",
    "base":            f"{BASE}/packages/{ARCH}/base",
    "luci":            f"{BASE}/packages/{ARCH}/luci",
}

# Приоритет выбора репозитория для одного и того же пакета
REPO_PRIORITY = {
    "target_packages": 0,
    "kmods":           1,
    "packages":        2,
    "base":            3,
    "luci":            4,
}

# Прямые ссылки для пакетов, которых нет в index.json
# (зеркало mirror-03.infra.openwrt.org использует другую структуру путей).
# libatomic1 НЕ включён: он уже установлен на роутере вручную.
FALLBACK_URLS = {
    "libnghttp2-14": "https://mirror-03.infra.openwrt.org/releases/packages-25.12/aarch64_cortex-a53/packages/libnghttp2-14-1.70.0-r1.apk",
    "libcurl4":      "https://mirror-03.infra.openwrt.org/releases/packages-25.12/aarch64_cortex-a53/packages/libcurl4-8.23.0-r1.apk",
    "libusb-1.0-0":  "https://mirror-03.infra.openwrt.org/releases/packages-25.12/aarch64_cortex-a53/base/libusb-1.0-0-1.0.29-r1.apk",
    "wwan":          "https://downloads.openwrt.org/releases/25.12.6/packages/aarch64_cortex-a53/base/wwan-2019.04.29-r6.apk",
}

# Полный список пакетов (уже установленные apk пропустит).
# Порядок в этом списке не важен — важно то, что все они окажутся в папке.
PACKAGES = [
    # ---- Утилиты модема ----
    "adb",
    "comgt",
    "sms-tool",
    "usb-modeswitch",
    "curl",
    "libcurl4",
    "libnghttp2-14",
    "mbim-utils",
    "qmi-utils",
    "modemmanager",
    "umbim",
    "uqmi",
    "chat",
    "wwan",

    # ---- LuCI-протоколы ----
    "luci-proto-mbim",
    "luci-proto-qmi",
    "luci-proto-modemmanager",

    # ---- Зависимости времени выполнения ----
    "coreutils",
    "coreutils-stty",
    "libattr",
    "libffi",
    "libexpat",
    "libusb-1.0-0",
    "libdbus",
    "dbus",
    "dbus-utils",
    "glib2",
    "libmbim",
    "libqmi",
    "libqrtr-glib",

    # ---- Драйверы ядра (USB / WWAN) ----
    "kmod-mii",
    "kmod-usb-wdm",
    "kmod-usb-serial",
    "kmod-usb-serial-option",
    "kmod-usb-serial-wwan",
    "kmod-usb-serial-qualcomm",
    "kmod-usb-acm",
    "kmod-usb-net",
    "kmod-usb-net-cdc-ether",
    "kmod-usb-net-cdc-ncm",
    "kmod-usb-net-cdc-mbim",
    "kmod-usb-net-qmi-wwan",
    "kmod-usb-net-huawei-cdc-ncm",
    "kmod-usb-net-rndis",
    "kmod-wwan",
]

# Пакет luci-app-5gmodem НЕ находится ни в одном официальном репозитории.
# Он скачивается отдельно с GitHub (fildunsky/luci-app-5gmodem) и кладётся
# в openwrt-packages/ вручную перед копированием на роутер.
MANUAL_PACKAGES = ["luci-app-5gmodem-4.2.12-r1.apk"]

OUT = Path("openwrt-packages")


# ---------------------------------------------------------------------------
# Утилиты
# ---------------------------------------------------------------------------

def fetch(url, timeout=30):
    """Скачать URL, вернуть bytes или None."""
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "OpenWrt-Deps/6"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except Exception as e:
        print(f"    ! {url}: {e}")
        return None


def load_index(repo_url):
    """index.json в 25.12.6 — плоский {name: version}."""
    raw = fetch(repo_url + "/index.json")
    if not raw:
        return {}
    data = json.loads(raw.decode("utf-8"))
    # на всякий случай: если внутри есть обёртка {"packages": {...}}
    if isinstance(data, dict) and isinstance(data.get("packages"), dict):
        data = data["packages"]
    return {k: v for k, v in data.items() if isinstance(v, str)}


# ---------------------------------------------------------------------------
# Основная логика
# ---------------------------------------------------------------------------

def main():
    print("=" * 62)
    print(f"OpenWrt {VERSION}, {ARCH}, target {TARGET}")
    print("=" * 62)

    # 1. Скачиваем индексы всех репозиториев
    db = {}
    for name, url in REPOS.items():
        print(f"[{name}]", end=" ", flush=True)
        idx = load_index(url)
        print(f"{len(idx)} пакетов")
        for pkg, ver in idx.items():
            db.setdefault(pkg, []).append({
                "version": ver,
                "repo":    url,
                "repo_name": name,
                "filename": f"{pkg}-{ver}.apk",
            })

    print(f"\nВсего уникальных пакетов в индексах: {len(db)}")
    OUT.mkdir(exist_ok=True)

    # 2. Обрабатываем каждый пакет из списка
    ok = fail = missing = fallback_used = already = 0
    problems = []

    for i, pkg in enumerate(PACKAGES, 1):
        tag = f"[{i:2d}/{len(PACKAGES)}] {pkg}"

        # --- 2.1. Есть в index.json ---
        if pkg in db:
            entry = sorted(
                db[pkg],
                key=lambda e: REPO_PRIORITY.get(e["repo_name"], 99)
            )[0]
            out = OUT / entry["filename"]
            if out.exists():
                print(f"{tag}: уже есть")
                already += 1
                continue
            print(f"{tag} <- {entry['repo_name']}", end=" ")
            raw = fetch(entry["repo"] + "/" + entry["filename"])
            if raw is None:
                print("ОШИБКА")
                fail += 1
                problems.append(pkg)
                continue
            out.write_bytes(raw)
            print(f"ok ({len(raw)} b)")
            ok += 1
            continue

        # --- 2.2. Есть в fallback-списке ---
        if pkg in FALLBACK_URLS:
            url = FALLBACK_URLS[pkg]
            fname = url.rsplit("/", 1)[-1]
            out = OUT / fname
            if out.exists():
                print(f"{tag}: уже есть")
                already += 1
                continue
            print(f"{tag} <- mirror", end=" ")
            raw = fetch(url)
            if raw is None:
                print("ОШИБКА")
                fail += 1
                problems.append(pkg)
                continue
            out.write_bytes(raw)
            print(f"ok ({len(raw)} b)")
            ok += 1
            fallback_used += 1
            continue

        # --- 2.3. Не найден ---
        print(f"{tag}: НЕ НАЙДЕН")
        missing += 1
        problems.append(pkg)

    # 3. Итоги
    print("\n" + "=" * 62)
    print(f"Готово: {ok} скачано (fallback: {fallback_used}), "
          f"{already} уже было, {fail} ошибок, {missing} не найдено")
    print("=" * 62)

    if problems:
        print("\nПроблемные пакеты:")
        for p in problems:
            print(f"  - {p}")

    # 4. Ручные пакеты
    print("\nПакеты, которые нужно положить в openwrt-packages/ вручную:")
    for f in MANUAL_PACKAGES:
        if (OUT / f).exists():
            print(f"  [✓] {f} — на месте")
        else:
            print(f"  [ ] {f} — скачать отдельно (fildunsky/luci-app-5gmodem)")

    # 5. Инструкция
    print("""
================================================================
ЧТО ДЕЛАТЬ ДАЛЬШЕ
================================================================
1. Убедитесь, что luci-app-5gmodem-4.2.12-r1.apk лежит в
   openwrt-packages/ (он скачивается отдельно с GitHub).

2. Скопируйте папку на роутер:
       scp -O -r openwrt-packages cudy:/tmp/

3. На роутере устанавливайте ПО ОДНОМУ, в порядке зависимостей:
       ssh cudy
       cd /tmp/openwrt-packages

       # базовые библиотеки
       apk add --network=no --allow-untrusted ./libatomic1-*.apk    # если ещё нет
       apk add --network=no --allow-untrusted ./libexpat-*.apk
       apk add --network=no --allow-untrusted ./libattr-*.apk
       apk add --network=no --allow-untrusted ./libffi-*.apk
       apk add --network=no --allow-untrusted ./libnghttp2-14-*.apk
       apk add --network=no --allow-untrusted ./libcurl4-*.apk
       apk add --network=no --allow-untrusted ./libusb-1.0-0-*.apk
       apk add --network=no --allow-untrusted ./coreutils-*.apk

       # утилиты и демоны
       apk add --network=no --allow-untrusted ./dbus-*.apk
       apk add --network=no --allow-untrusted ./glib2-*.apk
       apk add --network=no --allow-untrusted ./libmbim-*.apk
       apk add --network=no --allow-untrusted ./libqrtr-glib-*.apk
       apk add --network=no --allow-untrusted ./libqmi-*.apk
       apk add --network=no --allow-untrusted ./mbim-utils-*.apk
       apk add --network=no --allow-untrusted ./qmi-utils-*.apk
       apk add --network=no --allow-untrusted ./modemmanager-*.apk

       # модемные утилиты
       apk add --network=no --allow-untrusted ./kmod-wwan-*.apk
       apk add --network=no --allow-untrusted ./wwan-*.apk
       apk add --network=no --allow-untrusted ./chat-*.apk
       apk add --network=no --allow-untrusted ./umbim-*.apk
       apk add --network=no --allow-untrusted ./uqmi-*.apk
       apk add --network=no --allow-untrusted ./comgt-*.apk
       apk add --network=no --allow-untrusted ./curl-*.apk
       apk add --network=no --allow-untrusted ./coreutils-stty-*.apk
       apk add --network=no --allow-untrusted ./usb-modeswitch-*.apk
       apk add --network=no --allow-untrusted ./adb-*.apk
       apk add --network=no --allow-untrusted ./sms-tool-*.apk

       # драйверы ядра (если ещё не установлены)
       apk add --network=no --allow-untrusted ./kmod-*.apk

       # LuCI
       apk add --network=no --allow-untrusted ./luci-proto-mbim-*.apk
       apk add --network=no --allow-untrusted ./luci-proto-qmi-*.apk
       apk add --network=no --allow-untrusted ./luci-proto-modemmanager-*.apk
       apk add --network=no --allow-untrusted ./luci-app-5gmodem-*.apk

4. Перезагрузка:
       reboot

5. Проверка:
       service modemmanager status
       mmcli -L
       awg show                          # если настроен AmneziaWG
       nft list table inet PodkopTable   # если настроен Podkop
""")


if __name__ == "__main__":
    main()
