pyinstaller --name TciRadio --onefile --windowed \
--icon="/home/tci/Dokumente/Entwicklung/Python/tci-radio2/radio_icon.png" \
--add-data "/home/tci/Dokumente/Entwicklung/Python/tci-radio2/radio_icon.png:." \
--add-data "/home/tci/Dokumente/Entwicklung/Python/tci-radio2/docs:docs" \
--add-data "/home/tci/Dokumente/Entwicklung/Python/tci-radio2/locale:locale" \
/home/tci/Dokumente/Entwicklung/Python/tci-radio2/tci_radio.py
