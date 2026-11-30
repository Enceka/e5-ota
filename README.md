# LineageOS 20.0 OTA · 荣悦 e5

## 简体中文

通过系统更新器检查更新，或在 [GitHub Releases](https://github.com/Enceka/e5-ota/releases) 下载完整 OTA 包。发布时运行下方命令，将原名 ZIP 和 `update.json` 上传到同一个 Release，并设为 Latest。设备 overlay 中的 `updater_server_url` 使用下方索引地址。

## English

Check for updates in the system Updater or download the full OTA ZIP from [GitHub Releases](https://github.com/Enceka/e5-ota/releases). To publish, run the command below, attach the ZIP under its original name and `update.json` to the same release, and mark it as Latest. Set `updater_server_url` in the device overlay to the index URL below.

## Русский

Проверяйте обновления в системном приложении «Обновления» или скачайте полный OTA-пакет из [GitHub Releases](https://github.com/Enceka/e5-ota/releases). Для публикации выполните команду ниже, прикрепите ZIP с исходным именем и файл `update.json` к одному релизу и отметьте его как Latest. В оверлее устройства укажите адрес индекса ниже в параметре `updater_server_url`.

```sh
python3 generate_update.py /path/to/lineage-20.0-YYYYMMDD-UNOFFICIAL-e5.zip \
  --tag e5-YYYYMMDD > update.json
```

```text
https://github.com/Enceka/e5-ota/releases/latest/download/update.json
```
