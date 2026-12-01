# Windows XP Luna Blue — XFCE Dotfiles

![Windows XP XFCE Preview](preview.png)

Полная сборка оформления **XFCE 4.20** под **Windows XP (Luna Blue)**.

## Что входит
- `themes/` — GTK2/3/4 тема `Windows XP Luna` (+ Homestead, Metallic, Royale, Zune, Embedded) и рамки окон `XP-Luna-WM`
- `icons/` — иконки `Windows-XP` и курсоры с тенью `Windows-XP-Cursors`
- `fonts/winxp/` — шрифты `Tahoma`, `Arial`, `Courier New`, `Microsoft Sans Serif` + `10-xp-tahoma.conf` (пиксельный рендеринг без сглаживания на мелких размерах)
- `wallpapers/` — оригинальные обои `bliss_xp.jpg` и коллекция классических обоев XP
- `bin/` — быстрый демон меню «Пуск» (`xp-start-menu.py`), мгновенный триггер (`xp-start-toggle`, ~25 мс), динамическая кнопка (`xp-start-btn.sh`) и панель управления (`xp-control-panel.py`)
- `config/` — `gtk.css` (панель задач, голубой трей, часы, прозрачные подписи иконок рабочего стола), `fastfetch`, `fish`, `xfce4-terminal`, автозапуск, конфиги XFCE

## Установка
```bash
git clone https://github.com/pon4ikisdonut/winxp-xfce-dotfiles.git
cd winxp-xfce-dotfiles
chmod +x install.sh
./install.sh
```
