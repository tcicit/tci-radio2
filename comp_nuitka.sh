python3 -m nuitka --standalone --show-progress --show-memory \
                 --follow-imports \
                 --enable-plugin=tk-inter \
                 --include-module=schedule \
                 --include-module=ttkbootstrap \
                 --include-module=babel \
                 --include-module=markdown \
                 --include-module=tkinterhtml \
                 --include-module=webbrowser \
                 --include-data-file=/home/tci/Dokumente/Entwicklung/Python/tci-radio2/radio_icon.png=radio_icon.png \
                 --include-data-dir=/home/tci/Dokumente/Entwicklung/Python/tci-radio2/docs=docs \
                 --include-data-dir=/home/tci/Dokumente/Entwicklung/Python/tci-radio2/locale=locale \
                 --include-package-data=pytzdata \
                 --include-package-data=tkinterhtml \
                 --include-package-data=webview \
                 /home/tci/Dokumente/Entwicklung/Python/tci-radio2/tci_radio.py
