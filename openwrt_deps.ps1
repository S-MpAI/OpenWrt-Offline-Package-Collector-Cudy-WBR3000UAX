# openwrt_deps.ps1
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}

$Version = '25.12.6'
$Arch    = 'aarch64_cortex-a53'
$Target  = 'mediatek/filogic'
$Kernel  = '6.12.112-1-f0a7348f9cb959e1bf4d0447669b031e'
$Base    = "https://downloads.openwrt.org/releases/$Version"

$Repos = [ordered]@{
    'target_packages' = "$Base/targets/$Target/packages"
    'kmods'           = "$Base/targets/$Target/kmods/$Kernel"
    'packages'        = "$Base/packages/$Arch/packages"
    'base'            = "$Base/packages/$Arch/base"
    'luci'            = "$Base/packages/$Arch/luci"
}

$FallbackUrls = @{
    'libnghttp2-14' = 'https://mirror-03.infra.openwrt.org/releases/packages-25.12/aarch64_cortex-a53/packages/libnghttp2-14-1.70.0-r1.apk'
    'libcurl4'      = 'https://mirror-03.infra.openwrt.org/releases/packages-25.12/aarch64_cortex-a53/packages/libcurl4-8.23.0-r1.apk'
    'libusb-1.0-0'  = 'https://mirror-03.infra.openwrt.org/releases/packages-25.12/aarch64_cortex-a53/base/libusb-1.0-0-1.0.29-r1.apk'
    'wwan'          = 'https://downloads.openwrt.org/releases/25.12.6/packages/aarch64_cortex-a53/base/wwan-2019.04.29-r6.apk'
}

$Packages = @(
    'adb','comgt','sms-tool','usb-modeswitch','curl','libcurl4','libnghttp2-14',
    'mbim-utils','qmi-utils','modemmanager','umbim','uqmi','chat','wwan',
    'luci-proto-mbim','luci-proto-qmi','luci-proto-modemmanager',
    'coreutils','coreutils-stty','libattr','libffi','libexpat','libusb-1.0-0',
    'libdbus','dbus','dbus-utils','glib2','libmbim','libqmi','libqrtr-glib',
    'kmod-mii','kmod-usb-wdm','kmod-usb-serial','kmod-usb-serial-option',
    'kmod-usb-serial-wwan','kmod-usb-serial-qualcomm','kmod-usb-acm',
    'kmod-usb-net','kmod-usb-net-cdc-ether','kmod-usb-net-cdc-ncm',
    'kmod-usb-net-cdc-mbim','kmod-usb-net-qmi-wwan',
    'kmod-usb-net-huawei-cdc-ncm','kmod-usb-net-rndis','kmod-wwan'
)

$ManualPackages = @('luci-app-5gmodem-4.2.12-r1.apk')
$Out = Join-Path (Get-Location) 'openwrt-packages'

Write-Host ('=' * 62)
Write-Host "OpenWrt $Version, $Arch, target $Target"
Write-Host ('=' * 62)

# 1. Индексы
$db = @{}
foreach ($repo in $Repos.Keys) {
    $url = $Repos[$repo] + '/index.json'
    Write-Host "[$repo] " -NoNewline
    try {
        $idx = Invoke-RestMethod -Uri $url -Headers @{ 'User-Agent' = 'OpenWrt-Deps/PS' }
        if ($idx.PSObject.Properties.Name -contains 'packages' -and
            $idx.packages -is [System.Management.Automation.PSCustomObject]) {
            $idx = $idx.packages
        }
        $count = 0
        foreach ($p in $idx.PSObject.Properties) {
            $name = $p.Name
            $ver  = $p.Value
            if ($ver -is [string] -and -not $db.ContainsKey($name)) {
                $db[$name] = @{
                    version   = $ver
                    repo      = $Repos[$repo]
                    repo_name = $repo
                    filename  = "$name-$ver.apk"
                }
            }
            $count++
        }
        Write-Host "$count пакетов"
    } catch {
        Write-Host "ошибка: $($_.Exception.Message)"
    }
}

Write-Host "`nВсего уникальных пакетов: $($db.Count)"

if (-not (Test-Path $Out)) { New-Item -ItemType Directory -Path $Out | Out-Null }

# 2. Скачивание
$ok = 0; $fail = 0; $missing = 0; $already = 0; $fb = 0
$problems = @()

for ($i = 0; $i -lt $Packages.Count; $i++) {
    $pkg = $Packages[$i]
    $tag = "[{0,2}/{1}] {2}" -f ($i + 1), $Packages.Count, $pkg

    if ($db.ContainsKey($pkg)) {
        $e = $db[$pkg]
        $outFile = Join-Path $Out $e.filename
        if (Test-Path $outFile) {
            Write-Host "$tag : уже есть"
            $already++
            continue
        }
        Write-Host "$tag <- $($e.repo_name) " -NoNewline
        try {
            Invoke-WebRequest -Uri "$($e.repo)/$($e.filename)" -OutFile $outFile `
                -UseBasicParsing -Headers @{ 'User-Agent' = 'OpenWrt-Deps/PS' }
            Write-Host 'ok'
            $ok++
        } catch {
            Write-Host 'ОШИБКА'
            $fail++
            $problems += $pkg
            Remove-Item $outFile -ErrorAction SilentlyContinue
        }
        continue
    }

    if ($FallbackUrls.ContainsKey($pkg)) {
        $url = $FallbackUrls[$pkg]
        $fname = Split-Path $url -Leaf
        $outFile = Join-Path $Out $fname
        if (Test-Path $outFile) {
            Write-Host "$tag : уже есть"
            $already++
            continue
        }
        Write-Host "$tag <- mirror " -NoNewline
        try {
            Invoke-WebRequest -Uri $url -OutFile $outFile `
                -UseBasicParsing -Headers @{ 'User-Agent' = 'OpenWrt-Deps/PS' }
            Write-Host 'ok'
            $ok++
            $fb++
        } catch {
            Write-Host 'ОШИБКА'
            $fail++
            $problems += $pkg
            Remove-Item $outFile -ErrorAction SilentlyContinue
        }
        continue
    }

    Write-Host "$tag : НЕ НАЙДЕН"
    $missing++
    $problems += $pkg
}

Write-Host ''
Write-Host ('=' * 62)
Write-Host "Готово: $ok скачано (fallback: $fb), $already уже было, $fail ошибок, $missing не найдено"
Write-Host ('=' * 62)

if ($problems.Count -gt 0) {
    Write-Host "`nПроблемные пакеты:"
    $problems | ForEach-Object { Write-Host "  - $_" }
}

Write-Host "`nПакеты, которые нужно положить в openwrt-packages/ вручную:"
foreach ($f in $ManualPackages) {
    if (Test-Path (Join-Path $Out $f)) {
        Write-Host "  [✓] $f — на месте"
    } else {
        Write-Host "  [ ] $f — скачать отдельно (fildunsky/luci-app-5gmodem)"
    }
}

Write-Host @"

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

       # драйверы ядра
       apk add --network=no --allow-untrusted ./kmod-*.apk

       # LuCI
       apk add --network=no --allow-untrusted ./luci-proto-mbim-*.apk
       apk add --network=no --allow-untrusted ./luci-proto-qmi-*.apk
       apk add --network=no --allow-untrusted ./luci-proto-modemmanager-*.apk
       apk add --network=no --allow-untrusted ./luci-app-5gmodem-*.apk

4. Перезагрузка:
       reboot
"@
