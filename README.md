# ROM For RongYue E5 · 荣悦 e5

RECOMMEND TO FLASH THE PATCHED UBOOT FIRST

```sh
fastboot flash uboot_a uboot.img
fastboot flash uboot_b uboot.img
```

Then use fastboot flash dtbo&boot&vendor_boot

then reboot recovery, format DATA, sideload the package

## 简体中文

通过系统更新器检查更新，或在 [GitHub Releases](https://github.com/Enceka/e5-ota/releases) 下载完整 OTA 包。发布时运行下方命令，将原名 ZIP 和 `update.json` 上传到同一个 Release，并设为 Latest。设备 overlay 中的 `updater_server_url` 使用下方索引地址。

脚本直接写入 `update.json`，并要求包内构建时间晚于现有索引，失败时保留原文件。请先同步最新索引。tag 可自定义，例如 `LineageOS-20261202`，需与 Release 一致。若提示构建时间未更新，请重新构建 OTA 包。可加 `--installed-timestamp "$(adb shell getprop ro.build.date.utc | tr -d '\r')"` 同时检查手机当前构建时间。

## English

Check for updates in the system Updater or download the full OTA ZIP from [GitHub Releases](https://github.com/Enceka/e5-ota/releases). To publish, run the command below, attach the ZIP under its original name and `update.json` to the same release, and mark it as Latest. Set `updater_server_url` in the device overlay to the index URL below.

The script writes `update.json` directly and requires a build timestamp newer than the existing index. Failures preserve the file. Sync the latest index first. Choose any tag, such as `LineageOS-20261202`, matching the release. Rebuild the OTA if its timestamp has not advanced. Optionally add `--installed-timestamp "$(adb shell getprop ro.build.date.utc | tr -d '\r')"` to check against the connected phone too.

## Русский

Проверяйте обновления в системном приложении «Обновления» или скачайте полный OTA-пакет из [GitHub Releases](https://github.com/Enceka/e5-ota/releases). Для публикации выполните команду ниже, прикрепите ZIP с исходным именем и файл `update.json` к одному релизу и отметьте его как Latest. В оверлее устройства укажите адрес индекса ниже в параметре `updater_server_url`.

Скрипт записывает `update.json` и требует более новую метку времени сборки, чем в существующем индексе. При ошибке исходный файл сохраняется. Сначала синхронизируйте индекс. Тег можно выбрать любой, например `LineageOS-20261202`, он должен совпадать с тегом релиза. Если метка времени не изменилась, пересоберите OTA. Параметр `--installed-timestamp "$(adb shell getprop ro.build.date.utc | tr -d '\r')"` также проверяет время сборки подключённого телефона.

## How to Use

```sh
python3 generate_update.py /path/to/lineage-20.0-YYYYMMDD-UNOFFICIAL-e5.zip \
  --tag e5-YYYYMMDD
```

Use link like below to fetch update package

```text
https://github.com/Enceka/e5-ota/releases/latest/download/update.json
```
