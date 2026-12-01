#!/bin/sh
if [ -f /tmp/xp-start-menu-open.flag ]; then
    echo "<img>/home/pon4ikisdonut/.icons/Windows-XP/xp-start-btn-active.png</img><click>/home/pon4ikisdonut/.local/bin/xp-start-toggle</click>"
else
    echo "<img>/home/pon4ikisdonut/.icons/Windows-XP/xp-start-btn.png</img><click>/home/pon4ikisdonut/.local/bin/xp-start-toggle</click>"
fi
