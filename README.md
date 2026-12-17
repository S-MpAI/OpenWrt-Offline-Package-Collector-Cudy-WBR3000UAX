<div align="center">

<h1>🔧 OpenWrt Offline Package Collector</h1>

<p><strong>Автоматический сбор .apk-пакетов для USB-модема ZTE на Cudy WBR3000UAX</strong></p>

<p>
  <img src="https://img.shields.io/badge/OpenWrt-25.12.6-blue?style=flat-square" alt="OpenWrt">
  <img src="https://img.shields.io/badge/Arch-aarch64__cortex--a53-green?style=flat-square" alt="Arch">
  <img src="https://img.shields.io/badge/Target-mediatek%2Ffilogic-orange?style=flat-square" alt="Target">
  <img src="https://img.shields.io/badge/PowerShell-5.1%2B-blueviolet?style=flat-square" alt="PowerShell">
  <img src="https://img.shields.io/badge/Python-3.8%2B-yellow?style=flat-square" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square" alt="License">
</p>

</div>

<hr>

<h2 id="toc">📋 Оглавление</h2>

<ul>
  <li><a href="#about">О проекте</a></li>
  <li><a href="#req">Требования</a></li>
  <li><a href="#start">Быстрый старт</a></li>
  <li><a href="#collect">Что собирается</a></li>
  <li><a href="#manual">Ручные пакеты</a></li>
  <li><a href="#install">Установка на роутер</a></li>
  <li><a href="#verify">Проверка после установки</a></li>
  <li><a href="#notes">Важные особенности</a></li>
  <li><a href="#tree">Структура проекта</a></li>
  <li><a href="#trouble">Troubleshooting</a></li>
  <li><a href="#links">Полезные ссылки</a></li>
  <li><a href="#license">Лицензия</a></li>
</ul>

<hr>

<h2 id="about">📖 О проекте</h2>

<p>Скрипты <code>openwrt_deps.ps1</code> (PowerShell) и <code>openwrt_deps.py</code> (Python) автоматически собирают все <code>.apk</code>-пакеты OpenWrt <strong>25.12.6</strong> для архитектуры <code>aarch64_cortex-a53</code> (платформа <code>mediatek/filogic</code>), необходимые для работы USB-модема <strong>ZTE</strong> (<code>19d2:0536</code>) и <code>luci-app-5gmodem</code> на роутере <strong>Cudy WBR3000UAX v1</strong>.</p>

<p>Запускается на компьютере с интернетом. Результат — папка <code>openwrt-packages/</code>, которую нужно скопировать на роутер и установить без доступа к сети.</p>

<blockquote>
<p>💡 <strong>Зачем это нужно.</strong> На роутере нет интернета (он сам раздаёт его через USB-модем). <code>apk</code> с флагом <code>--network=no</code> не умеет разрешать зависимости между локальными файлами, поэтому все пакеты нужно скачать заранее на компьютере и установить в правильном порядке.</p>
</blockquote>

<hr>

<h2 id="req">📋 Требования</h2>

<table>
<thead>
<tr>
  <th>Компонент</th>
  <th>Минимум</th>
  <th>Примечание</th>
</tr>
</thead>
<tbody>
<tr>
  <td><strong>PowerShell</strong></td>
  <td>5.1+</td>
  <td>Встроен в Windows 10/11</td>
</tr>
<tr>
  <td><strong>Python</strong> (опционально)</td>
  <td>3.8+</td>
  <td>Если используете <code>openwrt_deps.py</code></td>
</tr>
<tr>
  <td><strong>Интернет</strong></td>
  <td>—</td>
  <td>Доступ к <code>downloads.openwrt.org</code> и <code>mirror-03.infra.openwrt.org</code></td>
</tr>
<tr>
  <td><strong>Диск</strong></td>
  <td>~5 МБ</td>
  <td>Для папки <code>openwrt-packages/</code></td>
</tr>
<tr>
  <td><strong>Опционально</strong></td>
  <td>—</td>
  <td><code>luci-app-5gmodem-4.2.12-r1.apk</code> с GitHub</td>
</tr>
</tbody>
</table>

<hr>

<h2 id="start">🚀 Быстрый старт</h2>

<h3>Вариант 1: удалённый запуск через PowerShell (рекомендуется)</h3>

<p>Выполните в PowerShell на компьютере с интернетом:</p>

<pre><code>irm https://raw.githubusercontent.com/S-MpAI/OpenWrt-Offline-Package-Collector-Cudy-WBR3000UAX/main/openwrt_deps.ps1 | iex
</code></pre>

<p>Скрипт сам скачает индексы, соберёт пакеты и создаст папку <code>openwrt-packages/</code> в текущем каталоге.</p>

<h3>Вариант 2: клонировать репозиторий и запустить локально</h3>

<pre><code>git clone https://github.com/S-MpAI/OpenWrt-Offline-Package-Collector-Cudy-WBR3000UAX.git
cd OpenWrt-Offline-Package-Collector-Cudy-WBR3000UAX
powershell -ExecutionPolicy Bypass -File .\openwrt_deps.ps1
</code></pre>

<h3>Вариант 3: запуск Python-версии</h3>

<pre><code>cd C:\Users\User\Downloads\CudyFlasher_v1.0
python openwrt_deps.py
</code></pre>

<p>Если <code>python</code> не в PATH:</p>

<pre><code>&amp; "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" openwrt_deps.py
</code></pre>

<h3>Что делает скрипт</h3>

<ol>
  <li>Скачивает <code>index.json</code> из 5 репозиториев OpenWrt: <code>base</code>, <code>packages</code>, <code>luci</code>, <code>target_packages</code>, <code>kmods</code>.</li>
  <li>Находит в индексах все пакеты из списка <code>PACKAGES</code>.</li>
  <li>Для отсутствующих в индексах использует <code>FALLBACK_URLS</code> (прямые ссылки на зеркало).</li>
  <li>Сохраняет всё в <code>openwrt-packages/</code>.</li>
  <li>Выводит итоговую инструкцию по установке.</li>
</ol>

<hr>

<h2 id="collect">📦 Что собирается</h2>

<table>
<thead>
<tr>
  <th>Категория</th>
  <th>Пакеты</th>
</tr>
</thead>
<tbody>
<tr>
  <td><strong>Утилиты модема</strong></td>
  <td><code>adb</code>, <code>comgt</code>, <code>sms-tool</code>, <code>usb-modeswitch</code>, <code>mbim-utils</code>, <code>qmi-utils</code>, <code>modemmanager</code>, <code>umbim</code>, <code>uqmi</code>, <code>chat</code>, <code>wwan</code></td>
</tr>
<tr>
  <td><strong>LuCI-протоколы</strong></td>
  <td><code>luci-proto-mbim</code>, <code>luci-proto-qmi</code>, <code>luci-proto-modemmanager</code></td>
</tr>
<tr>
  <td><strong>Библиотеки</strong></td>
  <td><code>libcurl4</code>, <code>libnghttp2-14</code>, <code>libusb-1.0-0</code>, <code>libattr</code>, <code>libffi</code>, <code>libexpat</code>, <code>libdbus</code>, <code>dbus</code>, <code>dbus-utils</code>, <code>glib2</code>, <code>libmbim</code>, <code>libqmi</code>, <code>libqrtr-glib</code></td>
</tr>
<tr>
  <td><strong>Базовые</strong></td>
  <td><code>coreutils</code>, <code>coreutils-stty</code>, <code>curl</code></td>
</tr>
<tr>
  <td><strong>Драйверы ядра</strong></td>
  <td><code>kmod-mii</code>, <code>kmod-usb-wdm</code>, <code>kmod-usb-serial*</code>, <code>kmod-usb-net*</code>, <code>kmod-wwan</code>, <code>kmod-usb-acm</code></td>
</tr>
</tbody>
</table>

<p>Всего <strong>~43 пакета</strong>. Уже установленные на роутере скрипт не перезаписывает (помечает «уже есть»).</p>

<hr>

<h2 id="manual">🔧 Ручные пакеты</h2>

<p>Эти пакеты <strong>не находятся</strong> в официальных репозиториях OpenWrt и скачиваются отдельно.</p>

<h3>luci-app-5gmodem-4.2.12-r1.apk</h3>

<p>Сторонний пакет с GitHub: <a href="https://github.com/fildunsky/luci-app-5gmodem/releases">fildunsky/luci-app-5gmodem</a>.</p>

<p>Скачайте файл и положите его в папку <code>openwrt-packages/</code> <strong>перед</strong> копированием на роутер:</p>

<pre><code>openwrt-packages/
├── luci-app-5gmodem-4.2.12-r1.apk   ← вручную
├── adb-5.0.2~...apk
├── comgt-0.32-r37.apk
└── ...
</code></pre>

<h3>libatomic1-15.3.0-r5.apk</h3>

<blockquote>
<p>⚠️ Пакет относится к toolchain. Для платформы <code>filogic</code> в официальных репозиториях OpenWrt 25.12.6 он <strong>отсутствует</strong> (проверено — 404 на зеркале). На вашем роутере он уже установлен (<code>/lib/libatomic.so.1</code> присутствует). Если пропал — скопируйте из резервной копии.</p>
</blockquote>

<hr>

<h2 id="install">📤 Установка на роутер</h2>

<h3>Шаг 1. Скопировать папку</h3>

<pre><code>scp -O -r openwrt-packages cudy:/tmp/
</code></pre>

<blockquote>
<p>⚠️ Флаг <code>-O</code> (заглавная буква O) <strong>обязателен</strong>: встроенный <code>scp</code> в Windows 10/11 по умолчанию использует SFTP, а на роутере работает только SCP.</p>
</blockquote>

<h3>Шаг 2. Подключиться и установить</h3>

<pre><code>ssh cudy
cd /tmp/openwrt-packages
</code></pre>

<p>Устанавливайте <strong>по одному</strong>, в порядке зависимостей:</p>

<pre><code># базовые библиотеки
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

# драйверы ядра
apk add --network=no --allow-untrusted ./kmod-*.apk

# LuCI
apk add --network=no --allow-untrusted ./luci-proto-mbim-*.apk
apk add --network=no --allow-untrusted ./luci-proto-qmi-*.apk
apk add --network=no --allow-untrusted ./luci-proto-modemmanager-*.apk
apk add --network=no --allow-untrusted ./luci-app-5gmodem-*.apk
</code></pre>

<h3>Шаг 3. Перезагрузка</h3>

<pre><code>reboot
</code></pre>

<hr>

<h2 id="verify">🔍 Проверка после установки</h2>

<pre><code>service modemmanager status
mmcli -L
ls -l /dev/ttyUSB* /dev/cdc-wdm* 2&gt;/dev/null
</code></pre>

<table>
<thead>
<tr>
  <th>Проверка</th>
  <th>Ожидаемый результат</th>
</tr>
</thead>
<tbody>
<tr>
  <td><code>service modemmanager status</code></td>
  <td><code>running</code></td>
</tr>
<tr>
  <td><code>mmcli -L</code></td>
  <td><code>/org/freedesktop/ModemManager1/Modem/0 [ALK] F90</code></td>
</tr>
<tr>
  <td><code>ls /dev/ttyUSB*</code></td>
  <td><code>/dev/ttyUSB0</code>, <code>ttyUSB1</code>, <code>ttyUSB2</code></td>
</tr>
</tbody>
</table>

<hr>

<h2 id="notes">⚠️ Важные особенности</h2>

<h3>Порядок установки критичен</h3>

<p><code>apk</code> с флагом <code>--network=no</code> <strong>не умеет разрешать зависимости между локальными файлами</strong>. Если установить <code>libcurl4</code> до <code>libnghttp2-14</code>, apk выдаст <code>unable to select packages: libnghttp2-14 (no such package)</code>. Поэтому устанавливайте пакеты в порядке из инструкции.</p>

<h3>Формат index.json</h3>

<p>В OpenWrt 25.12.6 <code>index.json</code> — это <strong>плоский словарь</strong> <code>{"имя_пакета": "версия"}</code>, без зависимостей и без имён файлов. Скрипт восстанавливает имя файла как <code>{имя}-{версия}.apk</code>.</p>

<h3>Fallback-ссылки</h3>

<p>Для четырёх пакетов (<code>libcurl4</code>, <code>libnghttp2-14</code>, <code>libusb-1.0-0</code>, <code>wwan</code>) в <code>index.json</code> OpenWrt 25.12.6 для <code>aarch64_cortex-a53</code> их нет (или они лежат в нестандартном пути). Скрипт использует прямые ссылки на зеркало <code>mirror-03.infra.openwrt.org</code> или <code>downloads.openwrt.org</code>.</p>

<h3>libatomic1 не скачивается</h3>

<p>Пакет <code>libatomic1</code> относится к toolchain и для платформы <code>filogic</code> в официальных репозиториях отсутствует (проверено — 404 на зеркале). На роутере он уже установлен вручную. Если скрипт запустить на чистом роутере, этот пакет придётся доустановить отдельно.</p>

<hr>

<h2 id="tree">🗂️ Структура проекта</h2>

<pre><code>OpenWrt-Offline-Package-Collector-Cudy-WBR3000UAX/
├── openwrt_deps.ps1         ← PowerShell-версия (рекомендуется)
├── openwrt_deps.py          ← Python-версия
├── README.md                ← этот файл
├── LICENSE                  ← MIT
├── toUSB/                   ← предыдущие ручные сборки
└── openwrt-packages/        ← результат работы (создаётся скриптом)
    ├── luci-app-5gmodem-4.2.12-r1.apk   (вручную)
    ├── adb-5.0.2~6fe92d1a-r5.apk
    ├── comgt-0.32-r37.apk
    └── ...
</code></pre>

<p>Локальная папка с <code>CudyFlasher_v1.0</code> остаётся без изменений:</p>

<pre><code>C:\Users\User\Downloads\CudyFlasher_v1.0\
├── openwrt_deps.py
├── README.md
├── openwrt-packages/
├── toUSB/
├── backups/
├── logs/
└── CudyFlasher.exe
</code></pre>

<hr>

<h2 id="trouble">🛠️ Troubleshooting</h2>

<h3>НЕ НАЙДЕН для какого-то пакета</h3>

<p>Скрипт выведет список проблемных пакетов. Возможные причины:</p>

<ol>
  <li><strong>Пакет отсутствует в индексах для вашей архитектуры</strong> — проверьте, есть ли он на <a href="https://downloads.openwrt.org/releases/25.12.6/packages/aarch64_cortex-a53/">downloads.openwrt.org</a>.</li>
  <li><strong>Опечатка в имени</strong> — сверьтесь со списком пакетов.</li>
  <li><strong>Пакет переименован</strong> — найдите актуальное имя в индексе.</li>
</ol>

<h3>ОШИБКА при загрузке</h3>

<p>Скорее всего, проблема с сетью или SSL-сертификатами. Проверьте:</p>

<pre><code>curl.exe -I https://downloads.openwrt.org/releases/25.12.6/
</code></pre>

<p>Если <code>curl</code> не работает — проверьте прокси, VPN, DNS.</p>

<h3>apk add на роутере не проходит</h3>

<p>Скопируйте <strong>точное имя</strong> недостающего пакета из ошибки (<code>missing dependency: libfoo</code>) и добавьте его в <code>PACKAGES</code> в скрипте. Затем перезапустите скрипт — он докачает только новое.</p>

<h3>PowerShell ругается на политику выполнения</h3>

<p>Используйте запуск с обходом политики:</p>

<pre><code>powershell -ExecutionPolicy Bypass -File .\openwrt_deps.ps1
</code></pre>

<hr>

<h2 id="links">📚 Полезные ссылки</h2>

<table>
<thead>
<tr>
  <th>Ресурс</th>
  <th>Ссылка</th>
</tr>
</thead>
<tbody>
<tr>
  <td>OpenWrt 25.12.6 — Packages <code>aarch64_cortex-a53</code></td>
  <td><a href="https://downloads.openwrt.org/releases/25.12.6/packages/aarch64_cortex-a53/">downloads.openwrt.org</a></td>
</tr>
<tr>
  <td>OpenWrt 25.12.6 — Targets <code>mediatek/filogic</code></td>
  <td><a href="https://downloads.openwrt.org/releases/25.12.6/targets/mediatek/filogic/">downloads.openwrt.org</a></td>
</tr>
<tr>
  <td><code>luci-app-5gmodem</code> — GitHub</td>
  <td><a href="https://github.com/fildunsky/luci-app-5gmodem/releases">fildunsky/luci-app-5gmodem</a></td>
</tr>
<tr>
  <td>Podkop — GitHub</td>
  <td><a href="https://github.com/itdoginfo/podkop/releases">itdoginfo/podkop</a></td>
</tr>
<tr>
  <td>AmneziaWG — GitHub</td>
  <td><a href="https://github.com/Slava-Shchipunov/awg-openwrt">Slava-Shchipunov/awg-openwrt</a></td>
</tr>
<tr>
  <td>OpenWrt Wiki — USB tethering / ModemManager</td>
  <td><a href="https://openwrt.org/docs/guide-user/network/wan/wwan/start">openwrt.org/docs</a></td>
</tr>
</tbody>
</table>

<hr>

<h2 id="license">📄 Лицензия</h2>

<p><strong>MIT</strong>. Делайте что хотите, но ответственность за работу роутера — на вас.</p>

<hr>

<div align="center">
  <sub>Собрано с ❤️ для Cudy WBR3000UAX + ZTE F90 + OpenWrt 25.12.6</sub>
</div>
